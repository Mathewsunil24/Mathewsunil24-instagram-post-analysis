from __future__ import annotations

from dataclasses import dataclass

import pandas as pd


@dataclass
class InstagramAnalyzer:
    data_frame: pd.DataFrame

    def hashtag_frequency(self, top_n: int = 15) -> pd.Series:
        hashtags = self.data_frame["hashtags_list"].explode().dropna()
        if hashtags.empty:
            return pd.Series(dtype="int64")
        return hashtags.value_counts().head(top_n)

    def best_posting_times(self) -> dict[str, pd.Series | int | str]:
        hourly_engagement = (
            self.data_frame.groupby("hour", as_index=True)["engagement_rate"]
            .mean()
            .sort_values(ascending=False)
        )
        daily_engagement = (
            self.data_frame.groupby("day_name", as_index=True)["engagement_rate"]
            .mean()
            .sort_values(ascending=False)
        )

        return {
            "hourly_engagement": hourly_engagement,
            "daily_engagement": daily_engagement,
            "best_hour": int(hourly_engagement.index[0]),
            "best_day": str(daily_engagement.index[0]),
        }

    def caption_length_engagement_relationship(self) -> dict[str, float | pd.Series]:
        correlation = self.data_frame["caption_length"].corr(self.data_frame["engagement_rate"])

        bins = [0, 20, 40, 60, 80, 500]
        labels = ["0-19", "20-39", "40-59", "60-79", "80+"]
        caption_bins = pd.cut(
            self.data_frame["caption_length"],
            bins=bins,
            labels=labels,
            include_lowest=True,
            right=False,
        )
        engagement_by_caption_bucket = (
            self.data_frame.groupby(caption_bins, observed=True)["engagement_rate"]
            .mean()
            .sort_index()
        )

        return {
            "correlation": float(correlation),
            "engagement_by_caption_bucket": engagement_by_caption_bucket,
        }

    def generate_insights(self, top_n_hashtags: int = 5) -> list[str]:
        avg_likes = float(self.data_frame["likes"].mean())
        avg_engagement = float(self.data_frame["engagement_rate"].mean())

        hashtag_counts = self.hashtag_frequency(top_n=top_n_hashtags)
        time_stats = self.best_posting_times()
        caption_stats = self.caption_length_engagement_relationship()

        top_hashtags = ", ".join(hashtag_counts.index.tolist()) if not hashtag_counts.empty else "None"
        caption_corr = float(caption_stats["correlation"])
        corr_text = "positive" if caption_corr >= 0 else "negative"

        insights = [
            f"Average likes per post: {avg_likes:.1f}",
            f"Average engagement rate: {avg_engagement:.2f}%",
            f"Top hashtags: {top_hashtags}",
            f"Best posting hour: {time_stats['best_hour']}:00",
            f"Best posting day: {time_stats['best_day']}",
            f"Caption length vs engagement correlation: {caption_corr:.3f} ({corr_text})",
        ]
        return insights