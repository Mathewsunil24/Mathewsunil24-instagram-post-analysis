from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from utils import calculate_engagement_rate, extract_hashtags


REQUIRED_COLUMNS = {
    "post_id",
    "caption",
    "hashtags",
    "likes",
    "comments",
    "shares",
    "saves",
    "timestamp",
}


@dataclass
class InstagramDataLoader:
    file_path: Path | str

    def load_and_preprocess(self) -> pd.DataFrame:
        data_frame = pd.read_csv(self.file_path)
        self._validate_columns(data_frame)
        return self._preprocess(data_frame)

    @staticmethod
    def _validate_columns(data_frame: pd.DataFrame) -> None:
        missing_columns = REQUIRED_COLUMNS.difference(data_frame.columns)
        if missing_columns:
            sorted_missing = sorted(missing_columns)
            raise ValueError(f"Missing required columns: {sorted_missing}")

    @staticmethod
    def _preprocess(data_frame: pd.DataFrame) -> pd.DataFrame:
        data_frame = data_frame.copy()

        data_frame["post_id"] = data_frame["post_id"].astype(str)
        data_frame = data_frame.drop_duplicates(subset=["post_id"])

        for text_col in ["caption", "hashtags"]:
            data_frame[text_col] = data_frame[text_col].fillna("").astype(str)

        for numeric_col in ["likes", "comments", "shares", "saves"]:
            data_frame[numeric_col] = pd.to_numeric(data_frame[numeric_col], errors="coerce")
            data_frame[numeric_col] = data_frame[numeric_col].fillna(0).clip(lower=0)

        data_frame["timestamp"] = pd.to_datetime(data_frame["timestamp"], errors="coerce")
        data_frame = data_frame.dropna(subset=["timestamp"])
        data_frame = data_frame.sort_values("timestamp").reset_index(drop=True)

        data_frame["caption_length"] = data_frame["caption"].str.split().str.len().fillna(0)
        data_frame["hour"] = data_frame["timestamp"].dt.hour
        data_frame["day_of_week"] = data_frame["timestamp"].dt.dayofweek
        data_frame["day_name"] = data_frame["timestamp"].dt.day_name()
        data_frame["date"] = data_frame["timestamp"].dt.date

        combined_text = data_frame["hashtags"] + " " + data_frame["caption"]
        data_frame["hashtags_list"] = combined_text.apply(extract_hashtags)
        data_frame["hashtag_count"] = data_frame["hashtags_list"].str.len()

        data_frame["total_interactions"] = (
            data_frame["likes"]
            + data_frame["comments"]
            + data_frame["shares"]
            + data_frame["saves"]
        )
        data_frame["engagement_rate"] = calculate_engagement_rate(data_frame)

        return data_frame