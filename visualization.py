from __future__ import annotations

from pathlib import Path

import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

from utils import ensure_directory


class InstagramVisualizer:
    def __init__(self, output_directory: Path | str) -> None:
        self.output_directory = Path(output_directory)
        ensure_directory(self.output_directory)
        sns.set_theme(style="whitegrid")

    def plot_likes_vs_comments(self, data_frame: pd.DataFrame) -> Path:
        figure_path = self.output_directory / "likes_vs_comments.png"
        plt.figure(figsize=(10, 6))
        sns.scatterplot(
            data=data_frame,
            x="likes",
            y="comments",
            hue="engagement_rate",
            palette="viridis",
            alpha=0.75,
        )
        sns.regplot(
            data=data_frame,
            x="likes",
            y="comments",
            scatter=False,
            color="red",
            line_kws={"linewidth": 1.5},
        )
        plt.title("Likes vs Comments")
        plt.xlabel("Likes")
        plt.ylabel("Comments")
        plt.tight_layout()
        plt.savefig(figure_path, dpi=300)
        plt.close()
        return figure_path

    def plot_hashtag_frequency(self, hashtag_counts: pd.Series) -> Path:
        figure_path = self.output_directory / "hashtag_frequency.png"
        plot_data = hashtag_counts.reset_index()
        plot_data.columns = ["hashtag", "count"]

        plt.figure(figsize=(10, 6))
        sns.barplot(
            data=plot_data,
            x="count",
            y="hashtag",
            hue="hashtag",
            palette="mako",
            legend=False,
        )
        plt.title("Top Hashtag Frequency")
        plt.xlabel("Frequency")
        plt.ylabel("Hashtag")
        plt.tight_layout()
        plt.savefig(figure_path, dpi=300)
        plt.close()
        return figure_path

    def plot_engagement_over_time(self, data_frame: pd.DataFrame) -> Path:
        figure_path = self.output_directory / "engagement_over_time.png"
        daily_engagement = (
            data_frame.groupby("date", as_index=False)["engagement_rate"].mean().sort_values("date")
        )

        plt.figure(figsize=(12, 6))
        sns.lineplot(data=daily_engagement, x="date", y="engagement_rate", marker="o")
        plt.title("Average Engagement Rate Over Time")
        plt.xlabel("Date")
        plt.ylabel("Engagement Rate (%)")
        plt.xticks(rotation=45)
        plt.tight_layout()
        plt.savefig(figure_path, dpi=300)
        plt.close()
        return figure_path