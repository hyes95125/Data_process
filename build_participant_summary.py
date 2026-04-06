from __future__ import annotations

import argparse
from collections import Counter
from pathlib import Path

import numpy as np
import pandas as pd

from diary_preprocess import preprocess_all_diaries
from posttest_preprocess import preprocess_post_test
from pretest_preprocess import preprocess_pre_test
from preprocess_common import (
    SOURCE_ORDER,
    TAG_ORDER,
    clean_text,
    compact_json,
    count_rate,
    dominant_source_from_counts,
    most_common_value,
    slope_from_values,
    vector_to_json,
)


DAY_LABELS = {
    1: "one",
    2: "two",
    3: "three",
    4: "four",
    5: "five",
    6: "six",
    7: "seven",
}


def _age_to_group(value) -> str | pd.NA:
    numeric = pd.to_numeric(pd.Series([value]), errors="coerce").iloc[0]
    if pd.isna(numeric):
        return pd.NA
    age = int(numeric)
    if age <= 20:
        return "20-"
    if age <= 40:
        return "21-40"
    if age <= 60:
        return "41-60"
    return "60+"


def _normalize_gender(value) -> str | pd.NA:
    text = clean_text(value).lower()
    if text in {"male", "m", "man"}:
        return "Male"
    if text in {"female", "f", "woman"}:
        return "Female"
    if text in {"other", "non-binary", "nonbinary"}:
        return "Other"
    if text in {"prefer not to say", "unknown"}:
        return "Prefer not to say"
    return pd.NA


def _normalize_smoker(value) -> str | pd.NA:
    text = clean_text(value).lower()
    if text in {"yes", "y", "true", "1"}:
        return "yes"
    if text in {"no", "n", "false", "0"}:
        return "no"
    return pd.NA


def _load_user_metadata(media_root: str | Path) -> pd.DataFrame:
    media_root = Path(media_root)
    rows: list[dict[str, object]] = []
    for user_dir in sorted(path for path in media_root.iterdir() if path.is_dir()):
        candidate = user_dir / f"{user_dir.name}.csv"
        if not candidate.exists():
            continue
        user_df = pd.read_csv(candidate)
        if user_df.empty:
            continue
        latest = user_df.iloc[-1]
        email = clean_text(latest.get("userEmail")) or clean_text(user_dir.name)
        rows.append(
            {
                "email": email,
                "gender": _normalize_gender(latest.get("gender")),
                "is_smoker": _normalize_smoker(latest.get("isSmoker")),
                "age": pd.to_numeric(pd.Series([latest.get("age")]), errors="coerce").iloc[0],
                "age_group": _age_to_group(latest.get("age")),
                "education": clean_text(latest.get("education")) or pd.NA,
                "music_proficiency": pd.to_numeric(pd.Series([latest.get("musicProficiency")]), errors="coerce").iloc[0],
            }
        )
    if not rows:
        return pd.DataFrame(columns=["email"])
    return pd.DataFrame(rows).drop_duplicates(subset=["email"], keep="last")


def _normalize_mode(value) -> str | pd.NA:
    text = clean_text(value).lower()
    if "trio" in text:
        return "trio"
    if "drum" in text:
        return "drum"
    return pd.NA


def _count_vector(series: pd.Series) -> list[int]:
    counts = series.value_counts(dropna=True).to_dict()
    return [int(counts.get(source, 0)) for source in SOURCE_ORDER]


def _proportion_vector(counts: list[int]) -> list[float]:
    total = sum(counts)
    if total <= 0:
        return [0.0 for _ in counts]
    return [float(count) / total for count in counts]


def _first_source(series: pd.Series) -> str:
    values = [clean_text(value) for value in series.tolist() if clean_text(value) in SOURCE_ORDER]
    return values[0] if values else "none"


def _summarize_diary_group(group: pd.DataFrame) -> dict:
    ordered = group.sort_values("timestamp").reset_index(drop=True)
    total_entries = len(ordered)
    source_counts = ordered["source_type"].value_counts(dropna=True).to_dict()
    source_count_vector = [int(source_counts.get(source, 0)) for source in SOURCE_ORDER]

    summary: dict[str, object] = {
        "total_entries": int(total_entries),
        "unique_dates": int(ordered["entry_date"].nunique(dropna=True)),
        "unique_filenames": int(ordered["filename"].nunique(dropna=True)),
        "first_entry_time": ordered["timestamp"].min().strftime("%Y-%m-%d %H:%M:%S") if not ordered["timestamp"].dropna().empty else pd.NA,
        "last_entry_time": ordered["timestamp"].max().strftime("%Y-%m-%d %H:%M:%S") if not ordered["timestamp"].dropna().empty else pd.NA,
        "cloud_usage_count": int(source_counts.get("cloud", 0)),
        "friend_usage_count": int(source_counts.get("friend", 0)),
        "solo_usage_count": int(source_counts.get("solo", 0)),
        "cloud_usage_rate": count_rate(source_counts.get("cloud", 0), total_entries),
        "friend_usage_rate": count_rate(source_counts.get("friend", 0), total_entries),
        "solo_usage_rate": count_rate(source_counts.get("solo", 0), total_entries),
        "trio_mode_count": int((ordered["selected_mode"].map(_normalize_mode).eq("trio") | ordered["mode_group"].eq("trio")).sum()),
        "drum_mode_count": int((ordered["selected_mode"].map(_normalize_mode).eq("drum") | ordered["mode_group"].eq("drum")).sum()),
    }

    summary["trio_mode_rate"] = count_rate(summary["trio_mode_count"], total_entries)
    summary["drum_mode_rate"] = count_rate(summary["drum_mode_count"], total_entries)

    for column, prefix in [("satisfaction", "satisfaction"), ("perception_of_others", "perception_of_others")]:
        numeric = pd.to_numeric(ordered[column], errors="coerce")
        summary[f"avg_{prefix}"] = float(numeric.mean()) if numeric.notna().any() else pd.NA
        summary[f"sd_{prefix}"] = float(numeric.std(ddof=1)) if numeric.notna().sum() > 1 else pd.NA

    shared = ordered["has_shared"].fillna(False).astype(bool)
    summary["shared_count"] = int(shared.sum())
    summary["share_rate"] = count_rate(summary["shared_count"], total_entries)

    tag_columns = [f"tag_{tag.lower()}" for tag in TAG_ORDER]
    tag_counts = {tag: int(pd.to_numeric(ordered[f"tag_{tag.lower()}"], errors="coerce").fillna(0).sum()) for tag in TAG_ORDER}
    for tag in TAG_ORDER:
        key = tag.lower()
        summary[f"tag_{key}_count"] = tag_counts[tag]
        summary[f"tag_{key}_rate"] = count_rate(tag_counts[tag], total_entries)

    summary["most_common_tag"] = next((tag for tag in TAG_ORDER if tag_counts[tag] == max(tag_counts.values(), default=0) and max(tag_counts.values(), default=0) > 0), "none")
    combinations = ordered["tag_combination"].fillna("none").tolist()
    summary["most_common_tag_combination"] = Counter(combinations).most_common(1)[0][0] if combinations else "none"
    summary["avg_tags_per_entry"] = float(pd.to_numeric(ordered["tag_count"], errors="coerce").mean()) if ordered["tag_count"].notna().any() else pd.NA

    cloud_rows = ordered[ordered["source_type"] == "cloud"]
    cloud_total = len(cloud_rows)
    curiosity_count = int(pd.Series(cloud_rows["curious_about_stranger"]).fillna(False).astype(bool).sum())
    connection_count = int(pd.Series(cloud_rows["want_to_meet"]).fillna(False).astype(bool).sum())
    summary["curiosity_rate"] = count_rate(curiosity_count, cloud_total)
    summary["connection_rate"] = count_rate(connection_count, cloud_total)

    reasons: list[str] = []
    for item in cloud_rows["curious_reasons"].dropna().tolist():
        reasons.extend([clean_text(part) for part in str(item).split("|") if clean_text(part)])
    summary["most_common_curious_reason"] = Counter(reasons).most_common(1)[0][0] if reasons else "none"

    day_counts: list[list[int]] = []
    day_props: list[list[float]] = []
    day_dominant: list[str] = []
    day_first: list[str] = []
    active_dominants: list[str] = []
    source_days = {source: 0 for source in SOURCE_ORDER}
    none_days = 0

    for day in range(1, 8):
        day_group = ordered[pd.to_numeric(ordered["study_day_index"], errors="coerce").eq(day)].copy()
        counts = _count_vector(day_group["source_type"])
        props = _proportion_vector(counts)
        dominant = dominant_source_from_counts({source: count for source, count in zip(SOURCE_ORDER, counts)})
        first_source = _first_source(day_group.sort_values("timestamp")["source_type"]) if not day_group.empty else "none"

        day_counts.append(counts)
        day_props.append(props)
        day_dominant.append(dominant)
        day_first.append(first_source)

        if sum(counts) > 0:
            active_dominants.append(dominant)
        else:
            none_days += 1

        for source, count in zip(SOURCE_ORDER, counts):
            if count > 0:
                source_days[source] += 1

        label = DAY_LABELS[day]
        summary[f"day_{label}_source_count"] = vector_to_json(counts)
        summary[f"day_{label}_source_prop"] = vector_to_json(props)
        summary[f"day_{label}_dominant_source"] = dominant
        summary[f"day_{label}_first_source"] = first_source

    for day in range(2, 8):
        label = DAY_LABELS[day]
        summary[f"delta_day_{label}_source_prop"] = vector_to_json(
            [day_props[day - 1][idx] - day_props[day - 2][idx] for idx in range(len(SOURCE_ORDER))]
        )

    overall_counts = [sum(day_counts[day][idx] for day in range(7)) for idx in range(len(SOURCE_ORDER))]
    overall_total = sum(overall_counts)
    summary["overall_source_count_7d"] = vector_to_json(overall_counts)
    summary["overall_source_prop_7d"] = vector_to_json(_proportion_vector(overall_counts))
    summary["solo_days_count_7d"] = int(source_days["solo"])
    summary["friend_days_count_7d"] = int(source_days["friend"])
    summary["cloud_days_count_7d"] = int(source_days["cloud"])
    summary["none_days_count_7d"] = int(none_days)
    summary["active_days_with_entries"] = int(7 - none_days)
    summary["first_active_source"] = next((value for value in day_first if value != "none"), "none")
    summary["last_active_source"] = next((value for value in reversed(day_first) if value != "none"), "none")
    summary["dominant_source_7d"] = dominant_source_from_counts({source: count for source, count in zip(SOURCE_ORDER, overall_counts)})
    summary["source_switch_count_within_7_days"] = int(sum(1 for idx in range(1, len(active_dominants)) if active_dominants[idx] != active_dominants[idx - 1]))
    summary["cloud_trend_slope_7d"] = slope_from_values([props[2] for props in day_props])
    summary["friend_trend_slope_7d"] = slope_from_values([props[1] for props in day_props])
    summary["solo_trend_slope_7d"] = slope_from_values([props[0] for props in day_props])
    summary["overall_source_total_entries_7d"] = int(overall_total)

    return summary


def _build_summary_frame(df: pd.DataFrame) -> pd.DataFrame:
    if df.empty:
        return pd.DataFrame(columns=["email"])
    rows = []
    for email, group in df.groupby("email", sort=True):
        row = {"email": email}
        row.update(_summarize_diary_group(group))
        rows.append(row)
    return pd.DataFrame(rows)


def build_participant_summary(
    pretest_path: str | Path = "pretest.csv",
    posttest_path: str | Path = "posttest.csv",
    diary_root: str | Path = "media",
    output_dir: str | Path = ".",
) -> pd.DataFrame:
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    pre = preprocess_pre_test(pretest_path)
    post = preprocess_post_test(posttest_path)
    diary = preprocess_all_diaries(diary_root)
    user_meta = _load_user_metadata(diary_root)

    pre.to_csv(output_dir / "pre_test_processed.csv", index=False, encoding="utf-8-sig")
    post.to_csv(output_dir / "post_test_processed.csv", index=False, encoding="utf-8-sig")
    diary.to_csv(output_dir / "diary_processed.csv", index=False, encoding="utf-8-sig")

    pre_columns = [column for column in pre.columns if column != "timestamp"]
    post_columns = [column for column in post.columns if column != "timestamp"]
    pre_summary = pre[pre_columns].copy()
    post_summary = post[post_columns].copy()

    merged = pd.merge(pre_summary, post_summary, on="email", how="outer", suffixes=("_pre", "_post"))
    merged = pd.merge(user_meta, merged, on="email", how="outer")
    diary_summary = _build_summary_frame(diary)

    summary = pd.merge(merged, diary_summary, on="email", how="outer")

    if {"baseline_physical_distress", "post_total_distress"}.issubset(summary.columns):
        summary["delta_physical_distress"] = summary["post_total_distress"] - summary["baseline_physical_distress"]
    if {"baseline_social_anxiety", "post_total_social_anxiety"}.issubset(summary.columns):
        summary["delta_social_anxiety"] = summary["post_total_social_anxiety"] - summary["baseline_social_anxiety"]
    if {"baseline_noise_perception", "post_noise_perception_composite"}.issubset(summary.columns):
        summary["delta_noise_perception"] = summary["post_noise_perception_composite"] - summary["baseline_noise_perception"]

    summary = summary.sort_values("email", na_position="last").reset_index(drop=True)
    summary.to_csv(output_dir / "participant_summary.csv", index=False, encoding="utf-8-sig")
    summary.to_csv(output_dir / "main.csv", index=False, encoding="utf-8-sig")
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Build processed survey outputs and participant summary.")
    parser.add_argument("--pretest", default="pretest.csv", help="Path to raw pretest CSV.")
    parser.add_argument("--posttest", default="posttest.csv", help="Path to raw posttest CSV.")
    parser.add_argument("--diary-root", default="media", help="Root directory containing survey_table.csv files.")
    parser.add_argument("--output-dir", default=".", help="Directory for processed outputs.")
    args = parser.parse_args()

    summary = build_participant_summary(args.pretest, args.posttest, args.diary_root, args.output_dir)
    print(f"Wrote {len(summary)} participant rows to {Path(args.output_dir) / 'participant_summary.csv'}")


if __name__ == "__main__":
    main()
