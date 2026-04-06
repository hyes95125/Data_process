from __future__ import annotations

import textwrap
from pathlib import Path
from typing import Optional, Sequence

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd


def wrap_text(value: object, width: int = 18, max_lines: int = 3) -> str:
    text = "" if value is None or pd.isna(value) else str(value)
    text = " ".join(text.split())
    if not text:
        return ""
    wrapped = textwrap.wrap(text, width=width, break_long_words=False, break_on_hyphens=False)
    if not wrapped:
        return text
    if len(wrapped) > max_lines:
        wrapped = wrapped[:max_lines]
        wrapped[-1] = wrapped[-1].rstrip(". ") + "..."
    return "\n".join(wrapped)

# Configure font to support Chinese characters
plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'DejaVu Sans', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False  # Ensure minus sign displays correctly


def ensure_dir(path) -> Path:
    path = Path(path)
    path.mkdir(parents=True, exist_ok=True)
    return path


def sanitize_filename(name: str) -> str:
    safe = []
    for ch in name:
        if ch.isalnum() or ch in {"-", "_", "."}:
            safe.append(ch)
        else:
            safe.append("_")
    return "".join(safe).strip("._") or "output"


def coerce_numeric(series: pd.Series) -> pd.Series:
    return pd.to_numeric(series, errors="coerce")


def mean_ignore_na(series: pd.Series) -> float:
    values = pd.to_numeric(series, errors="coerce")
    if values.dropna().empty:
        return float("nan")
    return float(values.mean())


def safe_rate(numerator: float, denominator: float) -> float:
    if denominator in (0, 0.0) or pd.isna(denominator):
        return float("nan")
    return float(numerator) / float(denominator)


def value_counts_frame(series: pd.Series, categories: Optional[Sequence[str]] = None) -> pd.DataFrame:
    counts = series.value_counts(dropna=False)
    if categories is not None:
        counts = counts.reindex(categories, fill_value=0)
    frame = counts.rename_axis("category").reset_index(name="count")
    total = frame["count"].sum()
    frame["rate"] = frame["count"].map(lambda x: safe_rate(x, total))
    return frame


def save_table_csv(df: pd.DataFrame, path: Path) -> Path:
    path = Path(path)
    ensure_dir(path.parent)
    df.to_csv(path, index=False)
    return path


def render_table_png(df: pd.DataFrame, path: Path, title: Optional[str] = None) -> Path:
    path = Path(path)
    ensure_dir(path.parent)

    if df.empty:
        fig, ax = plt.subplots(figsize=(8, 2.5))
        ax.axis("off")
        ax.text(0.5, 0.5, "No data available", ha="center", va="center", fontsize=12)
        if title:
            fig.suptitle(title)
        fig.tight_layout()
        fig.savefig(path, dpi=200, bbox_inches="tight")
        plt.close(fig)
        return path

    display = df.copy()
    for col in display.columns:
        if pd.api.types.is_float_dtype(display[col]):
            display[col] = display[col].map(lambda x: "" if pd.isna(x) else f"{x:.3f}")
        else:
            display[col] = display[col].map(lambda x: wrap_text(x, width=24, max_lines=3))
    display.columns = [wrap_text(col, width=18, max_lines=2) for col in display.columns]

    fig_height = max(2.0, 0.45 * (len(display) + 1))
    fig_width = max(6.0, 1.1 * len(display.columns))
    fig, ax = plt.subplots(figsize=(fig_width, fig_height))
    ax.axis("off")
    table = ax.table(
        cellText=display.values,
        colLabels=list(display.columns),
        cellLoc="center",
        loc="center",
    )
    table.auto_set_font_size(False)
    table.set_fontsize(8 if len(display.columns) > 8 else 9)
    table.scale(1, 1.35)
    if title:
        fig.suptitle(title, y=0.98)
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return path


def pie_chart(
    counts: pd.DataFrame,
    path: Path,
    title: str,
    labels: Optional[Sequence[str]] = None,
) -> Path:
    path = Path(path)
    ensure_dir(path.parent)
    values = counts["count"].to_numpy()
    labels = labels or counts["category"].astype(str).tolist()
    labels = [wrap_text(label, width=16, max_lines=3) for label in labels]

    fig, ax = plt.subplots(figsize=(6.5, 6.5))
    if values.sum() <= 0:
        ax.axis("off")
        ax.text(0.5, 0.5, "No data available", ha="center", va="center", fontsize=12)
    else:
        ax.pie(
            values,
            labels=labels,
            autopct=lambda p: f"{p:.1f}%" if p > 0 else "",
            textprops={"fontsize": 9},
        )
        ax.set_aspect("equal")
    ax.set_title(title)
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return path


def bar_chart(df: pd.DataFrame, path: Path, title: str, xlabel: str, ylabel: str) -> Path:
    path = Path(path)
    ensure_dir(path.parent)
    fig, ax = plt.subplots(figsize=(7.5, 4.5))
    if df.empty:
        ax.axis("off")
        ax.text(0.5, 0.5, "No data available", ha="center", va="center", fontsize=12)
    else:
        labels = [wrap_text(label, width=14, max_lines=2) for label in df.iloc[:, 0].astype(str)]
        ax.bar(labels, pd.to_numeric(df.iloc[:, 1], errors="coerce").fillna(0))
        ax.set_xlabel(xlabel)
        ax.set_ylabel(ylabel)
        ax.tick_params(axis="x", rotation=15, labelsize=9)
    ax.set_title(title)
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return path


def radar_chart(
    labels: Sequence[str],
    baseline: Sequence[float],
    post: Sequence[float],
    path: Path,
    title: str,
    subtitle: Optional[str] = None,
) -> Path:
    path = Path(path)
    ensure_dir(path.parent)
    labels = [wrap_text(label, width=16, max_lines=2) for label in list(labels)]
    baseline = np.array([np.nan_to_num(v, nan=0.0) for v in baseline], dtype=float)
    post = np.array([np.nan_to_num(v, nan=0.0) for v in post], dtype=float)

    n = len(labels)
    if n == 0:
        fig, ax = plt.subplots(figsize=(6, 4))
        ax.axis("off")
        ax.text(0.5, 0.5, "No data available", ha="center", va="center", fontsize=12)
        fig.savefig(path, dpi=200, bbox_inches="tight")
        plt.close(fig)
        return path

    angles = np.linspace(0, 2 * np.pi, n, endpoint=False).tolist()
    angles += angles[:1]
    baseline_plot = baseline.tolist() + baseline[:1].tolist()
    post_plot = post.tolist() + post[:1].tolist()
    max_val = max(np.nanmax(baseline), np.nanmax(post), 1.0)

    fig, ax = plt.subplots(figsize=(7.5, 7.5), subplot_kw={"polar": True})
    ax.plot(angles, baseline_plot, label="Baseline")
    ax.fill(angles, baseline_plot, alpha=0.15)
    ax.plot(angles, post_plot, label="Post-Test")
    ax.fill(angles, post_plot, alpha=0.15)
    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(labels, fontsize=9)
    ax.set_ylim(0, max_val * 1.1)
    ax.set_title(title, pad=20)
    if subtitle:
        ax.text(0.5, 1.08, subtitle, transform=ax.transAxes, ha="center", va="center")
    ax.legend(loc="upper right", bbox_to_anchor=(1.2, 1.1))
    fig.tight_layout()
    fig.savefig(path, dpi=200, bbox_inches="tight")
    plt.close(fig)
    return path
