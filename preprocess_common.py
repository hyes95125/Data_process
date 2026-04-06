from __future__ import annotations

import json
import math
import re
from collections import Counter
from pathlib import Path
from typing import Iterable, Sequence

import numpy as np
import pandas as pd


DEFAULT_ENCODINGS = ("utf-8-sig", "utf-8", "cp950", "big5", "latin1")

LIKERT_TEXT_MAP = {
    "非常不同意": 1,
    "不同意": 2,
    "普通": 3,
    "同意": 4,
    "非常同意": 5,
    "中立": 3,
    "沒意見": 3,
    "無意見": 3,
}

MUSIC_BACKGROUND_SCORE_MAP = {
    "完全沒有音樂背景": 1,
    "沒音樂背景": 1,
    "無音樂背景": 1,
    "僅有一般聆聽經驗，未受過正式訓練": 2,
    "未受過正式訓練": 2,
    "一般聆聽經驗": 2,
    "有基礎音樂知識": 3,
    "短期學習": 3,
    "< 1年": 3,
    "1 年內": 3,
    "有持續的學習或演奏、製作音樂經驗": 4,
    "3 年以上": 4,
    "專業音樂背景": 5,
    "音樂科系": 5,
    "現職音樂工作者": 5,
}

SOURCE_ORDER = ("solo", "friend", "cloud")
TAG_ORDER = ("Attractive", "Surprising", "Novel", "Harmonious", "Creative", "Abnormal")


def read_csv_flexible(path: str | Path) -> pd.DataFrame:
    path = Path(path)
    last_error: Exception | None = None
    for encoding in DEFAULT_ENCODINGS:
        try:
            return pd.read_csv(path, encoding=encoding)
        except Exception as exc:  # pragma: no cover - fallback path
            last_error = exc
    raise ValueError(f"Unable to read CSV: {path}") from last_error


def ensure_columns(df: pd.DataFrame, columns: Sequence[str]) -> pd.DataFrame:
    out = df.copy()
    for col in columns:
        if col not in out.columns:
            out[col] = pd.NA
    return out


def clean_text(value) -> str:
    if value is None or (isinstance(value, float) and math.isnan(value)) or pd.isna(value):
        return ""
    return str(value).strip()


def parse_timestamp(value):
    if value is None or pd.isna(value):
        return pd.NaT
    if isinstance(value, pd.Timestamp):
        return value
    text = clean_text(value)
    if not text:
        return pd.NaT
    match = re.match(
        r"^(?P<year>\d{4})/(?P<month>\d{1,2})/(?P<day>\d{1,2})\s+(?P<period>上午|下午)\s+(?P<hour>\d{1,2}):(?P<minute>\d{2}):(?P<second>\d{2})$",
        text,
    )
    if match:
        hour = int(match.group("hour"))
        if match.group("period") == "下午" and hour < 12:
            hour += 12
        if match.group("period") == "上午" and hour == 12:
            hour = 0
        return pd.Timestamp(
            int(match.group("year")),
            int(match.group("month")),
            int(match.group("day")),
            hour,
            int(match.group("minute")),
            int(match.group("second")),
        )
    return pd.to_datetime(text, errors="coerce")


def normalize_yes_no(value):
    text = clean_text(value).lower()
    if text in {"yes", "y", "true", "1", "是", "有"}:
        return "yes"
    if text in {"no", "n", "false", "0", "否", "沒有", "无"}:
        return "no"
    return pd.NA


def normalize_source_type(value):
    text = clean_text(value).lower()
    if "cloud" in text or "雲" in text:
        return "cloud"
    if "friend" in text or "親友" in text or "朋友" in text:
        return "friend"
    if "solo" in text or "單" in text or "獨" in text:
        return "solo"
    return pd.NA


def normalize_process_mode(value):
    text = clean_text(value).lower()
    if "trio" in text:
        return "trio"
    if "drum" in text:
        return "drum"
    return pd.NA


def coerce_numeric(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series, errors="coerce")


def coerce_likert(series: pd.Series) -> pd.Series:
    def convert(value):
        if value is None or pd.isna(value):
            return pd.NA
        if isinstance(value, (int, float)) and not pd.isna(value):
            return float(value)
        text = clean_text(value)
        if not text:
            return pd.NA
        match = re.search(r"([1-5])", text)
        if match and text.isdigit():
            return float(match.group(1))
        if text in LIKERT_TEXT_MAP:
            return float(LIKERT_TEXT_MAP[text])
        for label, score in LIKERT_TEXT_MAP.items():
            if label in text:
                return float(score)
        return pd.to_numeric(text, errors="coerce")

    return series.apply(convert).astype("Float64")


def coerce_other_distress_score(series: pd.Series) -> pd.Series:
    def convert(value):
        if value is None or pd.isna(value):
            return pd.NA
        if isinstance(value, (int, float)) and not pd.isna(value):
            return float(value)
        text = clean_text(value)
        if not text:
            return pd.NA
        match = re.search(r"([1-5])\s*$", text)
        if match:
            return float(match.group(1))
        match = re.search(r"([1-5])", text)
        if match:
            return float(match.group(1))
        return pd.to_numeric(text, errors="coerce")

    return series.apply(convert).astype("Float64")


def score_music_background(series: pd.Series) -> pd.Series:
    def convert(value):
        text = clean_text(value)
        if not text:
            return pd.NA
        for label, score in MUSIC_BACKGROUND_SCORE_MAP.items():
            if label in text:
                return float(score)

        # Try to parse an explicit numeric rating in 1-5 range.
        match = re.search(r"([1-5])", text)
        if match:
            return float(match.group(1))

        # Fallback for generic yes/no or presence indicators.
        if any(k in text for k in ["無", "沒有", "沒有音樂背景", "完全沒有"]):
            return 1.0
        if any(k in text for k in ["一般", "未受過正式", "沒有正式", "僅有聆聽"]):
            return 2.0
        if any(k in text for k in ["基礎", "短期", "1 年", "1年內", "< 1年", "<1年"]):
            return 3.0
        if any(k in text for k in ["持續", "3 年", "3年以上", "3年以上"]):
            return 4.0
        if any(k in text for k in ["專業", "音樂科系", "現職音樂"]):
            return 5.0

        return pd.NA

    return series.apply(convert).astype("Float64")


def compact_json(value) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"), sort_keys=True)


def safe_json_loads(value):
    text = clean_text(value)
    if not text:
        return {}
    try:
        return json.loads(text)
    except Exception:
        return {}


def count_rate(count: float | int, total: float | int) -> float:
    total = float(total)
    if total <= 0:
        return 0.0
    return float(count) / total


def choose_with_order(counts: Counter, order: Sequence[str], tie_default: str | None = None):
    if not counts:
        return tie_default
    max_count = max(counts.values())
    winners = [item for item, count in counts.items() if count == max_count]
    for candidate in order:
        if candidate in winners:
            return candidate
    return winners[0] if winners else tie_default


def dominant_source_from_counts(counts: dict[str, int]) -> str:
    counter = Counter({k: int(v) for k, v in counts.items() if int(v) > 0})
    result = choose_with_order(counter, ("cloud", "friend", "solo"), "none")
    return result if result is not None else "none"


def most_common_value(series: pd.Series, order: Sequence[str] | None = None, default: str = "none") -> str:
    values = [clean_text(v) for v in series.dropna().tolist() if clean_text(v)]
    if not values:
        return default
    counts = Counter(values)
    if order:
        return choose_with_order(counts, order, default)
    return counts.most_common(1)[0][0]


def join_tags(tags: Iterable[str]) -> str:
    selected = [tag for tag in TAG_ORDER if tag in set(tags)]
    return "+".join(selected) if selected else "none"


def vector_to_json(values: Sequence[float | int]) -> str:
    normalized = []
    for value in values:
        if value is None or (isinstance(value, float) and math.isnan(value)):
            normalized.append(None)
        elif isinstance(value, (np.integer, int)):
            normalized.append(int(value))
        else:
            normalized.append(float(value))
    return compact_json(normalized)


def slope_from_values(values: Sequence[float | int]) -> float:
    arr = pd.to_numeric(pd.Series(values), errors="coerce").to_numpy(dtype=float)
    valid = ~np.isnan(arr)
    if valid.sum() < 2:
        return float("nan")
    x = np.arange(1, len(arr) + 1, dtype=float)[valid]
    y = arr[valid]
    if len(np.unique(x)) < 2:
        return float("nan")
    return float(np.polyfit(x, y, 1)[0])
