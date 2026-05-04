from __future__ import annotations

import re
from datetime import datetime, timedelta
from pathlib import Path
from typing import Mapping, Sequence

import numpy as np
import pandas as pd


HASHTAG_PATTERN = re.compile(r"#(\w+)")


def ensure_directory(path: Path | str) -> Path:
    directory_path = Path(path)
    directory_path.mkdir(parents=True, exist_ok=True)
    return directory_path


def extract_hashtags(text: str) -> list[str]:
    if not isinstance(text, str):
        return []
    tags = HASHTAG_PATTERN.findall(text.lower())
    return [f"#{tag}" for tag in tags]


def calculate_engagement_rate(data_frame: pd.DataFrame) -> pd.Series:
    denominator = np.maximum(data_frame["likes"].to_numpy(dtype=float), 1.0)
    numerator = (
        data_frame["comments"].to_numpy(dtype=float)
        + data_frame["shares"].to_numpy(dtype=float)
        + data_frame["saves"].to_numpy(dtype=float)
    )
    engagement = (numerator / denominator) * 100.0
    return pd.Series(engagement, index=data_frame.index)


def generate_dummy_dataset(file_path: Path | str, n_posts: int = 300, seed: int = 42) -> Path:
    rng = np.random.default_rng(seed)
    output_path = Path(file_path)
    ensure_directory(output_path.parent)

    subjects = [
        "sunrise view",
        "city skyline",
        "weekend workout",
        "travel moment",
        "food story",
        "product highlight",
        "behind the scenes",
        "community event",
        "team update",
        "nature walk",
    ]
    intros = [
        "New post:",
        "Today we shared",
        "Fresh content:",
        "Highlights from",
        "Quick update:",
    ]
    actions = [
        "Tell us what you think!",
        "Save this for later.",
        "Share with a friend.",
        "Drop your favorite emoji.",
        "Comment your opinion.",
    ]
    hashtag_pool = [
        "#instagram",
        "#marketing",
        "#creator",
        "#content",
        "#trending",
        "#insights",
        "#socialmedia",
        "#photography",
        "#growth",
        "#engagement",
        "#community",
        "#business",
        "#lifestyle",
        "#analytics",
        "#brand",
        "#tips",
        "#storytelling",
        "#reels",
        "#design",
        "#startup",
    ]

    start_datetime = datetime(2025, 1, 1, 0, 0, 0)
    rows: list[dict[str, object]] = []

    for post_number in range(1, n_posts + 1):
        day_offset = int(rng.integers(0, 180))
        minute_offset = int(rng.integers(0, 24 * 60))
        timestamp = start_datetime + timedelta(days=day_offset, minutes=minute_offset)

        hour = timestamp.hour
        time_multiplier = 1.2 if hour in {9, 12, 18, 19, 20} else 0.85

        likes = max(int(rng.normal(4500 * time_multiplier, 900)), 100)
        comments = max(int(rng.normal(likes * 0.06, 35)), 5)
        shares = max(int(rng.normal(likes * 0.035, 20)), 2)
        saves = max(int(rng.normal(likes * 0.04, 25)), 3)

        hashtag_count = int(rng.integers(3, 8))
        selected_hashtags = rng.choice(hashtag_pool, size=hashtag_count, replace=False)
        hashtags = " ".join(selected_hashtags.tolist())

        intro = str(rng.choice(intros))
        subject = str(rng.choice(subjects))
        action = str(rng.choice(actions))
        caption = f"{intro} {subject}. {action}"

        rows.append(
            {
                "post_id": f"POST_{post_number:04d}",
                "caption": caption,
                "hashtags": hashtags,
                "likes": likes,
                "comments": comments,
                "shares": shares,
                "saves": saves,
                "timestamp": timestamp.isoformat(sep=" "),
            }
        )

    data_frame = pd.DataFrame(rows)
    data_frame.to_csv(output_path, index=False)
    return output_path


def save_insights(
    file_path: Path | str,
    insights: Sequence[str],
    metrics: Mapping[str, float],
    time_stats: Mapping[str, object],
    caption_stats: Mapping[str, object],
) -> Path:
    output_path = Path(file_path)
    ensure_directory(output_path.parent)

    with output_path.open("w", encoding="utf-8") as file:
        file.write("Instagram Post Analysis Report\n")
        file.write("=" * 34 + "\n\n")

        file.write("Insights\n")
        file.write("-" * 8 + "\n")
        for insight in insights:
            file.write(f"- {insight}\n")

        file.write("\nModel Metrics\n")
        file.write("-" * 13 + "\n")
        for key, value in metrics.items():
            file.write(f"{key}: {value:.4f}\n")

        best_hour = time_stats.get("best_hour", "N/A")
        best_day = time_stats.get("best_day", "N/A")
        file.write("\nBest Posting Window\n")
        file.write("-" * 19 + "\n")
        file.write(f"Best hour: {best_hour}:00\n")
        file.write(f"Best day: {best_day}\n")

        corr_value = float(caption_stats.get("correlation", 0.0))
        file.write("\nCaption Length Correlation\n")
        file.write("-" * 26 + "\n")
        file.write(f"Correlation with engagement rate: {corr_value:.4f}\n")

    return output_path