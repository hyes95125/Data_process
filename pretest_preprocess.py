from __future__ import annotations

import argparse
import re
from pathlib import Path

import pandas as pd

from preprocess_common import (
    clean_text,
    coerce_likert,
    coerce_other_distress_score,
    ensure_columns,
    read_csv_flexible,
    parse_timestamp,
    score_music_background,
)


def _rename_pretest_columns(df: pd.DataFrame) -> pd.DataFrame:
    rename_map = {}
    for col in df.columns:
        text = str(col)
        if "電子郵件地址" in text:
            rename_map[col] = "email"
        elif "您的音樂相關背景程度" in text:
            rename_map[col] = "music_background"
        elif "是否具有慢性或持續性咳嗽症狀" in text:
            rename_map[col] = "is_chronic"
        elif "持續了多久" in text:
            rename_map[col] = "duration_label"
        elif "平均每天會經歷幾次明顯的咳嗽發作" in text:
            rename_map[col] = "frequency_label"
        elif "咳嗽使我睡眠品質下降" in text:
            rename_map[col] = "distress_sleep"
        elif "咳嗽使我工作或學習專注度降低" in text:
            rename_map[col] = "distress_work"
        elif "當聽到咳嗽聲時，我會感到排斥" in text:
            rename_map[col] = "distress_noise_repulsion"
        elif "我認為咳嗽聲純粹是一種干擾性的噪音" in text:
            rename_map[col] = "distress_noise_perception"
        elif "當我在公共場合咳嗽時，我會刻意忍住咳嗽" in text:
            rename_map[col] = "distress_social_anxiety_hold"
        elif "我擔心別人會因為我的咳嗽而刻意迴避我" in text:
            rename_map[col] = "distress_social_anxiety_avoid"
        elif "若有其他困擾" in text:
            rename_map[col] = "other_distress_raw"
        elif text.strip() == "時間戳記":
            rename_map[col] = "timestamp"
    return df.rename(columns=rename_map)


def preprocess_pre_test(file_path: str | Path) -> pd.DataFrame:
    df = read_csv_flexible(file_path)
    df = _rename_pretest_columns(df)
    df = ensure_columns(
        df,
        [
            "timestamp",
            "email",
            "music_background",
            "is_chronic",
            "duration_label",
            "frequency_label",
            "distress_sleep",
            "distress_work",
            "distress_noise_repulsion",
            "distress_noise_perception",
            "distress_social_anxiety_hold",
            "distress_social_anxiety_avoid",
            "other_distress_raw",
        ],
    )

    df["timestamp"] = df["timestamp"].map(parse_timestamp)
    df["email"] = df["email"].map(clean_text)
    df["music_background"] = df["music_background"].map(clean_text)
    df["music_bg_score"] = score_music_background(df["music_background"])
    df["is_chronic"] = df["is_chronic"].map(
        lambda value: "yes" if clean_text(value) in {"是", "yes", "true", "1"} else ("no" if clean_text(value) in {"否", "no", "false", "0"} else pd.NA)
    )
    df["duration_label"] = df["duration_label"].map(clean_text)
    df["frequency_label"] = df["frequency_label"].map(clean_text)

    for column in [
        "distress_sleep",
        "distress_work",
        "distress_noise_repulsion",
        "distress_noise_perception",
        "distress_social_anxiety_hold",
        "distress_social_anxiety_avoid",
    ]:
        df[column] = coerce_likert(df[column])

    df["other_distress_text"] = df["other_distress_raw"].map(lambda value: re.sub(r"[,，]\s*[1-5]\s*$", "", clean_text(value)).strip() or pd.NA)
    df["other_distress_score"] = coerce_other_distress_score(df["other_distress_raw"])

    df["baseline_physical_distress"] = df[["distress_sleep", "distress_work"]].mean(axis=1)
    df["baseline_noise_perception"] = df[["distress_noise_repulsion", "distress_noise_perception"]].mean(axis=1)
    df["baseline_social_anxiety"] = df[["distress_social_anxiety_hold", "distress_social_anxiety_avoid"]].mean(axis=1)

    df = df.sort_values(["email", "timestamp"], na_position="last")
    df = df.drop_duplicates(subset=["email"], keep="last")

    columns = [
        "email",
        "timestamp",
        "music_background",
        "music_bg_score",
        "is_chronic",
        "duration_label",
        "frequency_label",
        "distress_sleep",
        "distress_work",
        "distress_noise_repulsion",
        "distress_noise_perception",
        "distress_social_anxiety_hold",
        "distress_social_anxiety_avoid",
        "other_distress_text",
        "other_distress_score",
        "baseline_physical_distress",
        "baseline_noise_perception",
        "baseline_social_anxiety",
    ]
    return df.loc[:, [col for col in columns if col in df.columns]].reset_index(drop=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Preprocess pre-test responses.")
    parser.add_argument("--input", default="pretest.csv", help="Path to raw pretest CSV.")
    parser.add_argument("--output", default="pre_test_processed.csv", help="Path to processed output CSV.")
    args = parser.parse_args()

    processed = preprocess_pre_test(args.input)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    processed.to_csv(args.output, index=False, encoding="utf-8-sig")
    print(f"Wrote {len(processed)} rows to {args.output}")


if __name__ == "__main__":
    main()
