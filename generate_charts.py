from __future__ import annotations

import argparse
import ast
import json
from dataclasses import dataclass
from pathlib import Path
from typing import List, Optional, Tuple

import numpy as np
import pandas as pd

from chart_utils import (
    coerce_numeric,
    ensure_dir,
    mean_ignore_na,
    pie_chart,
    radar_chart,
    render_table_png,
    save_table_csv,
    safe_rate,
    value_counts_frame,
)

SOURCE_ORDER = ["solo", "friend", "cloud"]
SOURCE_PRIORITY = ["cloud", "friend", "solo"]
TAG_COLUMNS = [
    "tag_attractive",
    "tag_surprising",
    "tag_novel",
    "tag_harmonious",
    "tag_creative",
    "tag_abnormal",
]

SHORT_MUSIC_BACKGROUND = {
    "僅有一般聆聽經驗，未受過正式訓練": "Listening Only",
    "曾接受基礎音樂課程或短期學習": "Basic Training",
    "接受過 1 年以上系統性音樂訓練": "1+ Year Training",
    "長期接受音樂訓練，且有穩定演奏或創作經驗": "Advanced Training",
}


@dataclass
class DatasetBundle:
    pretest: Optional[pd.DataFrame]
    posttest: Optional[pd.DataFrame]
    diary: Optional[pd.DataFrame]
    participant_summary: Optional[pd.DataFrame]


def _load_csv(path: Optional[Path]) -> Optional[pd.DataFrame]:
    return pd.read_csv(path) if path is not None and path.exists() else None


def resolve_input_path(root: Path, candidates: List[str]) -> Optional[Path]:
    for candidate in candidates:
        path = root / candidate
        if path.exists():
            return path
    return None


def load_bundle(root: Path) -> DatasetBundle:
    pretest = _load_csv(resolve_input_path(root, ["pre_test_processed.csv", "pretest_processed.csv", "pretest.csv"]))
    posttest = _load_csv(resolve_input_path(root, ["post_test_processed.csv", "posttest_processed.csv", "posttest.csv"]))
    diary = _load_csv(resolve_input_path(root, ["diary_processed.csv", "diary.csv"]))
    participant_summary = _load_csv(resolve_input_path(root, ["participant_summary.csv", "main.csv"]))
    return DatasetBundle(pretest=pretest, posttest=posttest, diary=diary, participant_summary=participant_summary)


def standardize_email_column(df: Optional[pd.DataFrame]) -> Optional[pd.DataFrame]:
    if df is None:
        return None
    df = df.copy()
    if "email" not in df.columns:
        for candidate in df.columns:
            if "email" in str(candidate).lower():
                df = df.rename(columns={candidate: "email"})
                break
        else:
            for candidate in df.columns:
                sample = df[candidate].dropna().astype(str).head(10)
                if not sample.empty and sample.str.contains("@", regex=False).any():
                    df = df.rename(columns={candidate: "email"})
                    break
    if "email" in df.columns:
        df["email"] = df["email"].astype(str).str.strip().str.lower()
    return df


def build_user_metadata(root: Path) -> pd.DataFrame:
    rows = []
    for path in sorted((root / "media").glob("*/*.csv")):
        if path.name in {"survey_table.csv", "cough_table.csv", "music_table.csv"}:
            continue
        try:
            df = pd.read_csv(path, encoding="utf-8-sig")
        except Exception:
            continue
        if df.empty:
            continue
        row = df.iloc[0].copy()
        email = path.parent.name.strip().lower()
        age = pd.to_numeric(row.get("age"), errors="coerce")
        if pd.isna(age):
            age_group = pd.NA
        elif age <= 20:
            age_group = "20-"
        elif age <= 40:
            age_group = "21-40"
        elif age <= 60:
            age_group = "41-60"
        else:
            age_group = "60+"
        rows.append(
            {
                "email": email,
                "gender": row.get("gender", pd.NA),
                "age": age,
                "age_group": age_group,
                "education": row.get("education", pd.NA),
                "is_smoker": row.get("isSmoker", pd.NA),
            }
        )
    if not rows:
        return pd.DataFrame(columns=["email"])
    metadata = pd.DataFrame(rows)
    metadata["gender"] = metadata["gender"].astype(str).str.strip().str.title()
    metadata["is_smoker"] = metadata["is_smoker"].astype(str).str.strip().str.lower()
    metadata["is_smoker"] = metadata["is_smoker"].replace({"yes": "yes", "no": "no"})
    return metadata


def coerce_bool(series: pd.Series) -> pd.Series:
    if series.dtype == bool:
        return series
    normalized = series.astype(str).str.strip().str.lower()
    return normalized.isin({"true", "1", "yes", "y", "t"})


def normalize_source_type(series: pd.Series) -> pd.Series:
    normalized = series.astype(str).str.strip().str.lower()
    mapped = normalized.replace({"self": "solo", "alone": "solo", "peer": "friend"})
    return mapped.where(mapped.isin(SOURCE_ORDER), other="unknown")


def parse_json(value: object) -> dict:
    if pd.isna(value) or value == "":
        return {}
    if isinstance(value, dict):
        return value
    text = str(value).strip()
    if not text:
        return {}
    try:
        return json.loads(text)
    except Exception:
        try:
            return ast.literal_eval(text)
        except Exception:
            return {}


def load_diary_processed(df: Optional[pd.DataFrame]) -> Optional[pd.DataFrame]:
    if df is None:
        return None
    df = standardize_email_column(df)
    if df is None:
        return None
    df = df.copy()
    if "timestamp" in df.columns:
        df["timestamp"] = pd.to_datetime(df["timestamp"], errors="coerce")
    if "source_type" in df.columns:
        df["source_type"] = normalize_source_type(df["source_type"])
    if "has_shared" in df.columns:
        df["has_shared"] = coerce_bool(df["has_shared"]).astype(int)
    for col in ["satisfaction", "perception_of_others"]:
        if col in df.columns:
            df[col] = coerce_numeric(df[col])
    if "thoughts" in df.columns and not set(TAG_COLUMNS).issubset(df.columns):
        thoughts = df["thoughts"].fillna("").astype(str).str.lower()
        df["tag_attractive"] = thoughts.str.contains("attractive", regex=False).astype(int)
        df["tag_surprising"] = thoughts.str.contains("surprising", regex=False).astype(int)
        df["tag_novel"] = thoughts.str.contains("novel", regex=False).astype(int)
        df["tag_harmonious"] = thoughts.str.contains("harmonious", regex=False).astype(int)
        df["tag_creative"] = thoughts.str.contains("creative", regex=False).astype(int)
        df["tag_abnormal"] = thoughts.str.contains("abnormal", regex=False).astype(int)
    if "source_detail" in df.columns:
        parsed = df["source_detail"].map(parse_json)
        if "curious_about_stranger" not in df.columns:
            df["curious_about_stranger"] = parsed.map(lambda x: x.get("curious_about_stranger"))
        if "want_to_meet" not in df.columns:
            df["want_to_meet"] = parsed.map(lambda x: x.get("want_to_meet"))
        if "curious_reasons" not in df.columns:
            df["curious_reasons"] = parsed.map(lambda x: x.get("curious_reasons", []))
        if "friend_relation" not in df.columns:
            df["friend_relation"] = parsed.map(lambda x: x.get("friend_relation"))
    return df


def build_pretest_summary(pretest: Optional[pd.DataFrame]) -> pd.DataFrame:
    if pretest is None or pretest.empty:
        return pd.DataFrame(columns=["email"])
    df = standardize_email_column(pretest).copy()
    for col in df.columns:
        if col.startswith("distress_") or col in {"music_bg_score"}:
            df[col] = coerce_numeric(df[col])
    if {"distress_sleep", "distress_work"}.issubset(df.columns):
        df["baseline_physical_distress"] = df[["distress_sleep", "distress_work"]].mean(axis=1)
    if {"distress_noise_repulsion", "distress_noise_perception"}.issubset(df.columns):
        df["baseline_noise_perception"] = df[["distress_noise_repulsion", "distress_noise_perception"]].mean(axis=1)
    if {"distress_social_anxiety_hold", "distress_social_anxiety_avoid"}.issubset(df.columns):
        df["baseline_social_anxiety"] = df[["distress_social_anxiety_hold", "distress_social_anxiety_avoid"]].mean(axis=1)
    return df


def build_posttest_summary(posttest: Optional[pd.DataFrame]) -> pd.DataFrame:
    if posttest is None or posttest.empty:
        return pd.DataFrame(columns=["email"])
    df = standardize_email_column(posttest).copy()
    for col in df.columns:
        if col.startswith(("post_", "ux_", "ctrl_")):
            df[col] = coerce_numeric(df[col])
    if {"post_distress_sleep", "post_distress_work"}.issubset(df.columns):
        df["post_total_distress"] = df[["post_distress_sleep", "post_distress_work"]].mean(axis=1)
    if {"post_anxiety_hold", "post_anxiety_avoid"}.issubset(df.columns):
        df["post_total_social_anxiety"] = df[["post_anxiety_hold", "post_anxiety_avoid"]].mean(axis=1)
    if {"post_noise_repulsion", "post_noise_perception"}.issubset(df.columns):
        df["post_noise_perception_composite"] = df[["post_noise_repulsion", "post_noise_perception"]].mean(axis=1)
    return df


def _dominant_source(counts: pd.Series) -> str:
    if counts.sum() <= 0:
        return "none"
    max_count = counts.max()
    winners = [src for src in SOURCE_PRIORITY if counts.get(src, 0) == max_count]
    return winners[0] if winners else "none"


def _first_source(series: pd.Series) -> str:
    values = series.dropna().astype(str).str.strip().str.lower()
    values = values[values.isin(SOURCE_ORDER)]
    return values.iloc[0] if not values.empty else "none"


def build_diary_summary(diary: Optional[pd.DataFrame]) -> pd.DataFrame:
    diary = load_diary_processed(diary)
    if diary is None or diary.empty or not {"email", "timestamp", "source_type"}.issubset(diary.columns):
        return pd.DataFrame(columns=["email"])

    diary = diary.dropna(subset=["email", "timestamp"]).copy()
    if diary.empty:
        return pd.DataFrame(columns=["email"])

    rows = []
    for email, part in diary.groupby("email", sort=False):
        part = part.sort_values("timestamp").copy()
        first_date = part["timestamp"].dt.normalize().min()
        part["study_day_index"] = (part["timestamp"].dt.normalize() - first_date).dt.days + 1
        part = part[part["study_day_index"].between(1, 7)]
        if part.empty:
            continue

        day_counts = []
        day_props = []
        day_dominants = []
        day_first_sources = []
        for day in range(1, 8):
            day_part = part.loc[part["study_day_index"] == day]
            counts = day_part["source_type"].value_counts().reindex(SOURCE_ORDER, fill_value=0)
            total = int(counts.sum())
            day_counts.append([int(counts.get(src, 0)) for src in SOURCE_ORDER])
            day_props.append([safe_rate(counts.get(src, 0), total) if total > 0 else 0.0 for src in SOURCE_ORDER])
            day_dominants.append(_dominant_source(counts))
            day_first_sources.append(_first_source(day_part["source_type"]))

        active_dominants = [x for x in day_dominants if x != "none"]
        switch_count = sum(1 for a, b in zip(active_dominants, active_dominants[1:]) if a != b)

        counts_7d = part["source_type"].value_counts().reindex(SOURCE_ORDER, fill_value=0)
        total_7d = int(counts_7d.sum())
        row = {
            "email": email,
            "total_entries": int(len(part)),
            "unique_dates": int(part["timestamp"].dt.normalize().nunique()),
            "first_entry_time": part["timestamp"].min(),
            "last_entry_time": part["timestamp"].max(),
            "overall_source_count_7d": [int(counts_7d.get(src, 0)) for src in SOURCE_ORDER],
            "overall_source_prop_7d": [safe_rate(counts_7d.get(src, 0), total_7d) if total_7d > 0 else 0.0 for src in SOURCE_ORDER],
            "active_days_with_entries": int(sum(sum(v) > 0 for v in day_counts)),
            "dominant_source_7d": _dominant_source(counts_7d),
            "source_switch_count_within_7_days": int(switch_count),
        }
        for day in range(1, 8):
            row[f"day_{day}_source_count"] = day_counts[day - 1]
            row[f"day_{day}_source_prop"] = day_props[day - 1]
            row[f"day_{day}_dominant_source"] = day_dominants[day - 1]
            row[f"day_{day}_first_source"] = day_first_sources[day - 1]
        for idx in range(2, 8):
            row[f"delta_day_{idx}_source_prop"] = (
                np.array(day_props[idx - 1], dtype=float) - np.array(day_props[idx - 2], dtype=float)
            ).tolist()
        rows.append(row)

    return pd.DataFrame(rows)


def build_participant_summary(bundle: DatasetBundle) -> pd.DataFrame:
    if bundle.participant_summary is not None and not bundle.participant_summary.empty:
        return standardize_email_column(bundle.participant_summary).sort_values("email")

    pretest = build_pretest_summary(bundle.pretest)
    posttest = build_posttest_summary(bundle.posttest)
    diary = build_diary_summary(bundle.diary)
    metadata = build_user_metadata(Path("."))

    if pretest.empty and posttest.empty and diary.empty and metadata.empty:
        return pd.DataFrame()

    merged = pretest.merge(posttest, on="email", how="outer")
    merged = merged.merge(diary, on="email", how="outer")
    merged = merged.merge(metadata, on="email", how="outer")
    if {"post_total_distress", "baseline_physical_distress"}.issubset(merged.columns):
        merged["delta_physical_distress"] = merged["post_total_distress"] - merged["baseline_physical_distress"]
    if {"post_total_social_anxiety", "baseline_social_anxiety"}.issubset(merged.columns):
        merged["delta_social_anxiety"] = merged["post_total_social_anxiety"] - merged["baseline_social_anxiety"]
    if {"post_noise_perception_composite", "baseline_noise_perception"}.issubset(merged.columns):
        merged["delta_noise_perception"] = merged["post_noise_perception_composite"] - merged["baseline_noise_perception"]

    for col in merged.columns:
        if merged[col].map(lambda x: isinstance(x, (list, tuple, dict))).any():
            merged[col] = merged[col].map(lambda x: json.dumps(x, ensure_ascii=False) if isinstance(x, (list, tuple, dict)) else x)

    return merged.sort_values("email")


def compute_delta_table(bundle: DatasetBundle, triples: List[Tuple[str, str, str]], label_col: str) -> pd.DataFrame:
    pretest = build_pretest_summary(bundle.pretest)
    posttest = build_posttest_summary(bundle.posttest)
    if pretest.empty or posttest.empty:
        return pd.DataFrame()
    merged = pretest.merge(posttest, on="email", how="inner")
    rows = []
    for label, base_col, post_col in triples:
        if base_col not in merged.columns or post_col not in merged.columns:
            continue
        base = merged[base_col]
        post = merged[post_col]
        delta = post - base
        rows.append(
            {
                label_col: label,
                "baseline_mean": base.mean(),
                "post_mean": post.mean(),
                "mean_delta": delta.mean(),
                "sd_delta": delta.std(ddof=1),
                "improved_proportion": (delta < 0).mean(),
                "worsened_proportion": (delta > 0).mean(),
                "unchanged_proportion": (delta == 0).mean(),
                "n": int(delta.dropna().shape[0]),
            }
        )
    return pd.DataFrame(rows)


def build_gender_chart(bundle: DatasetBundle, out_dir: Path) -> None:
    df = bundle.participant_summary if bundle.participant_summary is not None else bundle.pretest
    if df is None or "gender" not in df.columns:
        return
    counts = value_counts_frame(df["gender"].fillna("Missing"))
    save_table_csv(counts, out_dir / "01_demographic_gender_table.csv")
    pie_chart(counts, out_dir / "01_demographic_gender_pie.png", "Gender Distribution")


def build_age_chart(bundle: DatasetBundle, out_dir: Path) -> None:
    df = bundle.participant_summary if bundle.participant_summary is not None else bundle.pretest
    if df is None or "age_group" not in df.columns:
        return
    counts = value_counts_frame(df["age_group"].fillna("Missing"))
    save_table_csv(counts, out_dir / "02_demographic_age_table.csv")
    pie_chart(counts, out_dir / "02_demographic_age_pie.png", "Age Group Distribution")


def build_chronic_chart(bundle: DatasetBundle, out_dir: Path) -> None:
    df = bundle.participant_summary if bundle.participant_summary is not None else bundle.pretest
    if df is None or "is_chronic" not in df.columns:
        return
    counts = value_counts_frame(df["is_chronic"].fillna("Missing"))
    save_table_csv(counts, out_dir / "03_demographic_chronic_cough_table.csv")
    pie_chart(counts, out_dir / "03_demographic_chronic_cough_pie.png", "Chronic Cough Status")


def build_music_background_outputs(bundle: DatasetBundle, out_dir: Path) -> None:
    df = bundle.participant_summary if bundle.participant_summary is not None else bundle.pretest
    if df is None or "music_background" not in df.columns:
        return
    display_series = df["music_background"].fillna("Missing").map(lambda x: SHORT_MUSIC_BACKGROUND.get(str(x), str(x)))
    music_bg_score = pd.to_numeric(df["music_bg_score"], errors="coerce") if "music_bg_score" in df.columns else pd.Series(dtype=float)
    table = pd.DataFrame(
        [
            {"metric": "Background Mix", "value": json.dumps(display_series.value_counts().to_dict(), ensure_ascii=False)},
            {"metric": "Score mean", "value": music_bg_score.mean()},
            {"metric": "Score SD", "value": music_bg_score.std(ddof=1)},
        ]
    )
    save_table_csv(table, out_dir / "07_demographic_music_background_table.csv")
    render_table_png(table, out_dir / "07_demographic_music_background_table.png", "Music Background")
    counts = value_counts_frame(display_series)
    save_table_csv(counts, out_dir / "07_demographic_music_background_pie_table.csv")
    pie_chart(counts, out_dir / "07_demographic_music_background_pie.png", "Music Background")


def build_smoker_chart(bundle: DatasetBundle, out_dir: Path) -> None:
    df = bundle.participant_summary
    if df is None or df.empty or "is_smoker" not in df.columns:
        return
    counts = value_counts_frame(df["is_smoker"].fillna("Missing"))
    save_table_csv(counts, out_dir / "08_demographic_smoker_table.csv")
    pie_chart(counts, out_dir / "08_demographic_smoker_pie.png", "Smoking Status")


def build_radar_outputs(bundle: DatasetBundle, out_dir: Path) -> None:
    pretest = build_pretest_summary(bundle.pretest)
    posttest = build_posttest_summary(bundle.posttest)
    if pretest.empty or posttest.empty:
        return
    merged = pretest.merge(posttest, on="email", how="inner")

    composite_specs = [
        ("Physical", "baseline_physical_distress", "post_total_distress"),
        ("Perception", "baseline_noise_perception", "post_noise_perception_composite"),
        ("Social Anxiety", "baseline_social_anxiety", "post_total_social_anxiety"),
    ]
    if all(base in merged.columns and post in merged.columns for _, base, post in composite_specs):
        labels = [item[0] for item in composite_specs]
        baseline = [mean_ignore_na(merged[item[1]]) for item in composite_specs]
        post = [mean_ignore_na(merged[item[2]]) for item in composite_specs]
        radar_chart(labels, baseline, post, out_dir / "03_perception_shift_radar_3dim.png", "Perception Shift", "Baseline vs. Post-Test (3 Dimensions)")
        save_table_csv(
            pd.DataFrame({"dimension": labels, "baseline_mean": baseline, "post_mean": post, "delta": np.array(post) - np.array(baseline)}),
            out_dir / "03_perception_shift_radar_3dim_table.csv",
        )
        delta_table = compute_delta_table(
            bundle,
            composite_specs,
            "dimension",
        )
        save_table_csv(delta_table, out_dir / "04_perception_shift_delta_table_3dim.csv")
        render_table_png(delta_table, out_dir / "04_perception_shift_delta_table_3dim.png", "Change in Perception Dimensions")

    item_specs = [
        ("Sleep", "distress_sleep", "post_distress_sleep"),
        ("Work/Study", "distress_work", "post_distress_work"),
        ("Repulsion", "distress_noise_repulsion", "post_noise_repulsion"),
        ("Noise", "distress_noise_perception", "post_noise_perception"),
        ("Public Hold", "distress_social_anxiety_hold", "post_anxiety_hold"),
        ("Social Avoid", "distress_social_anxiety_avoid", "post_anxiety_avoid"),
    ]
    if all(base in merged.columns and post in merged.columns for _, base, post in item_specs):
        labels = [item[0] for item in item_specs]
        baseline = [mean_ignore_na(merged[item[1]]) for item in item_specs]
        post = [mean_ignore_na(merged[item[2]]) for item in item_specs]
        radar_chart(labels, baseline, post, out_dir / "04_perception_shift_radar_6item.png", "Perception Shift by Original Items", "Baseline vs. Post-Test (6 Original Items)")
        save_table_csv(
            pd.DataFrame({"item": labels, "baseline_mean": baseline, "post_mean": post, "delta": np.array(post) - np.array(baseline)}),
            out_dir / "04_perception_shift_radar_6item_table.csv",
        )
        delta_table = compute_delta_table(bundle, item_specs, "item")
        save_table_csv(delta_table, out_dir / "05_perception_shift_delta_table_6item.csv")
        render_table_png(delta_table, out_dir / "05_perception_shift_delta_table_6item.png", "Change in Original Perception Items")


def build_experience_outputs(bundle: DatasetBundle, out_dir: Path) -> None:
    df = bundle.participant_summary
    if df is not None and not df.empty:
        rows = []
        for topic, col in [
            ("Social Presence", "ux_social_presence"),
            ("Agency", "ux_agency"),
            ("Curiosity", "ux_curiosity"),
            ("Contribution ID", "avg_perception_of_others"),
            ("Satisfaction", "avg_satisfaction"),
        ]:
            if col in df.columns:
                values = pd.to_numeric(df[col], errors="coerce")
                rows.append(
                    {
                        "Topic": topic,
                        "Metric": col.replace("ux_", "UX ").replace("_", " ").title(),
                        "Value": values.mean(),
                        "SD": values.std(ddof=1),
                        "N": int(values.dropna().shape[0]),
                        "Notes": "",
                    }
                )
        if rows:
            table = pd.DataFrame(rows)
            save_table_csv(table, out_dir / "06_user_cocreate_experience_table.csv")
            render_table_png(table, out_dir / "06_user_cocreate_experience_table.png", "User Co-Create Experience")

    diary = load_diary_processed(bundle.diary)
    if diary is None or diary.empty:
        return
    tag_cols = [col for col in TAG_COLUMNS if col in diary.columns]
    if not tag_cols:
        return
    total_entries = len(diary)
    rows = []
    for col in tag_cols:
        values = pd.to_numeric(diary[col], errors="coerce").fillna(0)
        rows.append(
            {
                "Tag": col.replace("tag_", "").title(),
                "Count": int(values.sum()),
                "Rate": safe_rate(values.sum(), total_entries),
            }
        )
    tag_table = pd.DataFrame(rows).sort_values("Count", ascending=False).reset_index(drop=True)
    tag_table["Rank"] = np.arange(1, len(tag_table) + 1)
    save_table_csv(tag_table, out_dir / "08_user_music_impressions_table.csv")
    render_table_png(tag_table, out_dir / "08_user_music_impressions_table.png", "Immediate Music Impressions")


def build_diary_summary_outputs(bundle: DatasetBundle, out_dir: Path) -> None:
    summary = build_diary_summary(bundle.diary)
    if summary.empty:
        return
    save_table_csv(summary, out_dir / "diary_participant_summary.csv")
    preview_cols = [
        "email",
        "total_entries",
        "cloud_usage_rate",
        "friend_usage_rate",
        "solo_usage_rate",
        "avg_satisfaction",
        "avg_perception_of_others",
        "dominant_source_7d",
        "source_switch_count_within_7_days",
    ]
    preview = summary.loc[:, [col for col in preview_cols if col in summary.columns]].copy()
    preview = preview.rename(
        columns={
            "email": "Email",
            "total_entries": "Entries",
            "cloud_usage_rate": "Cloud rate",
            "friend_usage_rate": "Friend rate",
            "solo_usage_rate": "Solo rate",
            "avg_satisfaction": "Satisfaction",
            "avg_perception_of_others": "Others score",
            "dominant_source_7d": "7d dominant",
            "source_switch_count_within_7_days": "Switches",
        }
    )
    render_table_png(preview.head(15), out_dir / "diary_participant_summary_preview.png", "Diary Participant Summary Preview")


def generate_all(bundle: DatasetBundle, output_dir: Path) -> None:
    ensure_dir(output_dir)
    build_diary_summary_outputs(bundle, output_dir)
    build_gender_chart(bundle, output_dir)
    build_age_chart(bundle, output_dir)
    build_chronic_chart(bundle, output_dir)
    build_music_background_outputs(bundle, output_dir)
    build_smoker_chart(bundle, output_dir)
    build_radar_outputs(bundle, output_dir)
    build_experience_outputs(bundle, output_dir)

    participant_summary = build_participant_summary(bundle)
    if not participant_summary.empty:
        save_table_csv(participant_summary, output_dir / "participant_summary.csv")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Generate charts and tables from processed study datasets.")
    parser.add_argument("--root", type=Path, default=Path("."), help="Project root containing processed CSVs.")
    parser.add_argument("--output", type=Path, default=Path("outputs"), help="Output directory for charts and tables.")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    bundle = load_bundle(args.root)
    generate_all(bundle, args.output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
