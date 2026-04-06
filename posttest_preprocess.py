from __future__ import annotations

import argparse
from pathlib import Path

import pandas as pd

from preprocess_common import (
    clean_text,
    coerce_likert,
    coerce_numeric,
    ensure_columns,
    read_csv_flexible,
    parse_timestamp,
)


def _rename_posttest_columns(df: pd.DataFrame) -> pd.DataFrame:
    rename_map = {}
    for col in df.columns:
        text = str(col)
        if "電子郵件地址" in text:
            rename_map[col] = "email"
        elif "咳嗽使我睡眠品質下降" in text:
            rename_map[col] = "post_distress_sleep"
        elif "咳嗽使我工作或學習專注度降低" in text:
            rename_map[col] = "post_distress_work"
        elif "當聽到咳嗽聲時，我會感到排斥" in text:
            rename_map[col] = "post_noise_repulsion"
        elif "我認為咳嗽聲純粹是一種干擾性的噪音" in text:
            rename_map[col] = "post_noise_perception"
        elif "當我在公共場合咳嗽時，我會刻意忍住咳嗽" in text:
            rename_map[col] = "post_anxiety_hold"
        elif "我擔心別人會因為我的咳嗽而刻意迴避我" in text:
            rename_map[col] = "post_anxiety_avoid"
        elif "若當初有填寫其他困擾" in text:
            rename_map[col] = "post_other_distress_raw"
        elif "參與研究後，當您在公共場合想咳嗽時" in text:
            rename_map[col] = "qual_psych_change"
        elif "在查看 CoughIt 記錄的客觀數據後" in text:
            rename_map[col] = "qual_freq_gap_analysis"
        elif "在使用 CoughIt 時，我能感覺到自己正與其他使用者" in text:
            rename_map[col] = "ux_social_presence"
        elif "我覺得選擇咳嗽的過程可以讓我覺得對共創音樂成果有影響力" in text:
            rename_map[col] = "ux_agency"
        elif "我會期待聽到匿名咳嗽來源的咳嗽成果表現" in text:
            rename_map[col] = "ux_curiosity"
        elif "我能輕易地嘗試各種不同的共創組合來產生新旋律/節奏" in text:
            rename_map[col] = "ux_exploration"
        elif "我希望未來能有更多手動調整參數的選項來更深層地介入創作" in text:
            rename_map[col] = "ctrl_desire_score"
        elif "承上題，希望可以增加哪些自定義的調控功能" in text:
            rename_map[col] = "qual_wanted_features"
        elif text.strip() == "時間戳記":
            rename_map[col] = "timestamp"
    return df.rename(columns=rename_map)


def preprocess_post_test(file_path: str | Path) -> pd.DataFrame:
    df = read_csv_flexible(file_path)
    df = _rename_posttest_columns(df)
    df = ensure_columns(
        df,
        [
            "timestamp",
            "email",
            "post_distress_sleep",
            "post_distress_work",
            "post_noise_repulsion",
            "post_noise_perception",
            "post_anxiety_hold",
            "post_anxiety_avoid",
            "post_other_distress_raw",
            "qual_psych_change",
            "qual_freq_gap_analysis",
            "ux_social_presence",
            "ux_agency",
            "ux_curiosity",
            "ux_exploration",
            "ctrl_desire_score",
            "qual_wanted_features",
        ],
    )

    df["timestamp"] = df["timestamp"].map(parse_timestamp)
    df["email"] = df["email"].map(clean_text)

    for column in [
        "post_distress_sleep",
        "post_distress_work",
        "post_noise_repulsion",
        "post_noise_perception",
        "post_anxiety_hold",
        "post_anxiety_avoid",
        "ux_social_presence",
        "ux_agency",
        "ux_curiosity",
        "ux_exploration",
        "ctrl_desire_score",
    ]:
        df[column] = coerce_likert(df[column])

    df["post_other_distress_score"] = coerce_numeric(df["post_other_distress_raw"].astype(str).str.extract(r"([1-5](?:\.\d+)?)")[0])
    df["qual_psych_change"] = df["qual_psych_change"].map(clean_text)
    df["qual_freq_gap_analysis"] = df["qual_freq_gap_analysis"].map(clean_text)
    df["qual_wanted_features"] = df["qual_wanted_features"].map(clean_text)

    df["post_total_distress"] = df[["post_distress_sleep", "post_distress_work"]].mean(axis=1)
    df["post_noise_perception_composite"] = df[["post_noise_repulsion", "post_noise_perception"]].mean(axis=1)
    df["post_total_social_anxiety"] = df[["post_anxiety_hold", "post_anxiety_avoid"]].mean(axis=1)

    df = df.sort_values(["email", "timestamp"], na_position="last")
    df = df.drop_duplicates(subset=["email"], keep="last")

    columns = [
        "email",
        "timestamp",
        "post_distress_sleep",
        "post_distress_work",
        "post_noise_repulsion",
        "post_noise_perception",
        "post_anxiety_hold",
        "post_anxiety_avoid",
        "post_other_distress_score",
        "qual_psych_change",
        "qual_freq_gap_analysis",
        "ux_social_presence",
        "ux_agency",
        "ux_curiosity",
        "ux_exploration",
        "ctrl_desire_score",
        "qual_wanted_features",
        "post_total_distress",
        "post_noise_perception_composite",
        "post_total_social_anxiety",
    ]
    return df.loc[:, [col for col in columns if col in df.columns]].reset_index(drop=True)


def main() -> None:
    parser = argparse.ArgumentParser(description="Preprocess post-test responses.")
    parser.add_argument("--input", default="posttest.csv", help="Path to raw posttest CSV.")
    parser.add_argument("--output", default="post_test_processed.csv", help="Path to processed output CSV.")
    args = parser.parse_args()

    processed = preprocess_post_test(args.input)
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    processed.to_csv(args.output, index=False, encoding="utf-8-sig")
    print(f"Wrote {len(processed)} rows to {args.output}")


if __name__ == "__main__":
    main()
