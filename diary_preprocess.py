from __future__ import annotations

import argparse
import json
from collections import Counter
from pathlib import Path

import pandas as pd

from preprocess_common import (
    TAG_ORDER,
    SOURCE_ORDER,
    clean_text,
    coerce_likert,
    compact_json,
    dominant_source_from_counts,
    ensure_columns,
    join_tags,
    normalize_process_mode,
    normalize_source_type,
    read_csv_flexible,
    safe_json_loads,
)


TAG_PATTERNS = {
    "Attractive": ["Attractive", "具吸引力"],
    "Surprising": ["Surprising", "新奇", "驚奇"],
    "Novel": ["Novel", "新穎", "新奇"],
    "Harmonious": ["Harmonious", "和諧", "和谐", "協調"],
    "Creative": ["Creative", "富創造力", "創造力"],
    "Abnormal": ["Abnormal", "異常", "怪異", "不正常"],
}


def _column_series(df: pd.DataFrame, column_name: str) -> pd.Series:
    matches = df.columns.get_indexer_for([column_name])
    if len(matches) == 0 or matches[0] == -1:
        raise KeyError(column_name)
    return df.iloc[:, matches[0]]


def _parse_source_detail(source_type, source_detail) -> pd.Series:
    detail = safe_json_loads(source_detail)
    source_type = clean_text(source_type)
    result = {
        "curious_about_stranger": pd.NA,
        "want_to_meet": pd.NA,
        "curious_reasons": pd.NA,
        "curious_other_text": pd.NA,
        "friend_relation": pd.NA,
        "friend_other_text": pd.NA,
    }

    if not detail:
        return pd.Series(result)

    if source_type == "cloud":
        result["curious_about_stranger"] = bool(detail.get("curious_about_stranger")) if detail.get("curious_about_stranger") is not None else pd.NA
        result["want_to_meet"] = bool(detail.get("want_to_meet")) if detail.get("want_to_meet") is not None else pd.NA
        reasons = detail.get("curious_reasons", [])
        if isinstance(reasons, list):
            result["curious_reasons"] = "|".join(clean_text(item) for item in reasons if clean_text(item)) or pd.NA
        result["curious_other_text"] = clean_text(detail.get("curious_other_text")) or pd.NA
    elif source_type == "friend":
        choices = detail.get("choices", [])
        if isinstance(choices, list):
            result["friend_relation"] = "|".join(clean_text(item) for item in choices if clean_text(item)) or pd.NA
        result["friend_other_text"] = clean_text(detail.get("other_text")) or pd.NA

    return pd.Series(result)


def _normalize_thought_tags(thoughts: str) -> list[str]:
    text = clean_text(thoughts)
    if not text:
        return []
    tags = []
    for tag, patterns in TAG_PATTERNS.items():
        if any(pattern in text for pattern in patterns):
            tags.append(tag)
    return tags


def _rename_diary_columns(df: pd.DataFrame) -> pd.DataFrame:
    rename_map = {}
    for col in df.columns:
        text = str(col)
        if text.strip() == "timestamp":
            rename_map[col] = "timestamp"
        elif text.strip() == "filename":
            rename_map[col] = "filename"
        elif text.strip() == "source_type":
            rename_map[col] = "source_type"
        elif text.strip() == "source_detail":
            rename_map[col] = "source_detail"
        elif text.strip() == "selected_mode":
            rename_map[col] = "selected_mode"
        elif text.strip() == "satisfaction":
            rename_map[col] = "satisfaction"
        elif text.strip() == "perception_of_others":
            rename_map[col] = "perception_of_others"
        elif text.strip() == "thoughts":
            rename_map[col] = "thoughts"
        elif text.strip() == "has_shared":
            rename_map[col] = "has_shared"
        elif text.strip() == "share_details":
            rename_map[col] = "share_details"
        elif text.strip() == "original_process_mode":
            rename_map[col] = "original_process_mode"
    return df.rename(columns=rename_map)


def process_single_diary(file_path: str | Path, user_email: str) -> pd.DataFrame | None:
    file_path = Path(file_path)
    if not file_path.exists():
        return None

    raw = read_csv_flexible(file_path)
    raw = _rename_diary_columns(raw)
    raw = raw.loc[:, ~raw.columns.duplicated()].copy()

    def col(name: str) -> pd.Series:
        if name not in raw.columns:
            return pd.Series([pd.NA] * len(raw), index=raw.index)
        return raw.iloc[:, raw.columns.get_loc(name)]

    df = pd.DataFrame(index=raw.index)
    df["timestamp"] = pd.to_datetime(col("timestamp"), errors="coerce")
    df = df.dropna(subset=["timestamp"]).copy()
    raw = raw.loc[df.index].copy()
    df = df.loc[raw.index].copy()
    df["email"] = user_email
    df["filename"] = col("filename").map(clean_text)
    df["source_type"] = col("source_type").map(normalize_source_type)
    df["selected_mode"] = col("selected_mode").map(clean_text)
    df["original_process_mode"] = col("original_process_mode").map(clean_text)
    df["mode_group"] = df["original_process_mode"].map(normalize_process_mode)
    df["satisfaction"] = coerce_likert(col("satisfaction"))
    df["perception_of_others"] = coerce_likert(col("perception_of_others"))
    df["thoughts"] = col("thoughts").map(clean_text)
    df["has_shared"] = col("has_shared").map(
        lambda value: True
        if clean_text(value).lower() in {"true", "1", "yes", "是"}
        else False
        if clean_text(value).lower() in {"false", "0", "no", "否"}
        else pd.NA
    )
    df["share_details"] = col("share_details").map(clean_text)
    df["source_detail"] = col("source_detail").map(clean_text)

    detail_rows = [
        _parse_source_detail(source_type, source_detail)
        for source_type, source_detail in zip(df["source_type"].tolist(), df["source_detail"].tolist())
    ]
    detail_cols = pd.DataFrame(detail_rows, index=df.index)
    df = pd.concat([df, detail_cols], axis=1)

    thoughts_series = df["thoughts"]
    normalized_tags = thoughts_series.map(_normalize_thought_tags)
    for tag in TAG_ORDER:
        df[f"tag_{tag.lower()}"] = normalized_tags.map(lambda tags, current_tag=tag: int(current_tag in tags))

    df["tag_combination"] = normalized_tags.map(join_tags)
    df["tag_count"] = df[[f"tag_{tag.lower()}" for tag in TAG_ORDER]].sum(axis=1)

    df["entry_date"] = pd.to_datetime(df["timestamp"], errors="coerce").dt.strftime("%Y-%m-%d")
    df = df.sort_values(["email", "timestamp", "filename"], na_position="last")
    df = df.drop_duplicates(
        subset=["email", "timestamp", "filename", "source_type", "selected_mode", "satisfaction", "perception_of_others"],
        keep="last",
    )

    first_dates = df.groupby("email")["timestamp"].transform("min").dt.normalize()
    df["study_day_index"] = ((df["timestamp"].dt.normalize() - first_dates).dt.days + 1).astype("Int64")

    columns = [
        "email",
        "timestamp",
        "entry_date",
        "study_day_index",
        "filename",
        "source_type",
        "source_detail",
        "selected_mode",
        "original_process_mode",
        "mode_group",
        "satisfaction",
        "perception_of_others",
        "thoughts",
        "has_shared",
        "share_details",
        "curious_about_stranger",
        "want_to_meet",
        "curious_reasons",
        "curious_other_text",
        "friend_relation",
        "friend_other_text",
        "tag_attractive",
        "tag_surprising",
        "tag_novel",
        "tag_harmonious",
        "tag_creative",
        "tag_abnormal",
        "tag_combination",
        "tag_count",
    ]
    return df.loc[:, [col for col in columns if col in df.columns]].reset_index(drop=True)


def preprocess_all_diaries(root_dir: str | Path = "media") -> pd.DataFrame:
    root_dir = Path(root_dir)
    all_frames = []
    for survey_path in sorted(root_dir.glob("*/survey_table.csv")):
        user_email = survey_path.parent.name
        processed = process_single_diary(survey_path, user_email)
        if processed is not None and not processed.empty:
            all_frames.append(processed)

    if not all_frames:
        return pd.DataFrame()

    master = pd.concat(all_frames, ignore_index=True)
    master = master.sort_values(["email", "timestamp", "filename"], na_position="last").reset_index(drop=True)
    return master


def main() -> None:
    parser = argparse.ArgumentParser(description="Preprocess diary survey tables.")
    parser.add_argument("--root", default="media", help="Root directory containing per-user folders.")
    parser.add_argument("--output", default="diary_processed.csv", help="Path to processed output CSV.")
    args = parser.parse_args()

    processed = preprocess_all_diaries(args.root)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    processed.to_csv(args.output, index=False, encoding="utf-8-sig")
    print(f"Wrote {len(processed)} rows to {args.output}")


if __name__ == "__main__":
    main()
