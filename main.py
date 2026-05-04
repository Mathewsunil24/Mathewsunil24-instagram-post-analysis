from __future__ import annotations

from pathlib import Path

from analysis import InstagramAnalyzer
from data_loader import InstagramDataLoader
from model import LikesRegressionModel
from utils import generate_dummy_dataset, save_insights
from visualization import InstagramVisualizer


def main() -> None:
    project_root = Path(__file__).resolve().parent
    data_path = project_root / "data" / "instagram_posts_sample.csv"
    output_dir = project_root / "output"
    plots_dir = output_dir / "plots"
    insights_path = output_dir / "insights.txt"

    if not data_path.exists():
        print("Sample dataset not found. Generating dummy data...")
        generate_dummy_dataset(data_path, n_posts=300, seed=42)

    loader = InstagramDataLoader(data_path)
    df = loader.load_and_preprocess()

    analyzer = InstagramAnalyzer(df)
    hashtag_stats = analyzer.hashtag_frequency(top_n=15)
    time_stats = analyzer.best_posting_times()
    caption_stats = analyzer.caption_length_engagement_relationship()
    insights = analyzer.generate_insights(top_n_hashtags=5)

    print("\n=== Instagram Post Analysis Insights ===")
    for insight in insights:
        print(f"- {insight}")

    visualizer = InstagramVisualizer(output_directory=plots_dir)
    likes_comments_plot = visualizer.plot_likes_vs_comments(df)
    hashtag_plot = visualizer.plot_hashtag_frequency(hashtag_stats)
    engagement_time_plot = visualizer.plot_engagement_over_time(df)

    model = LikesRegressionModel()
    metrics = model.train_and_evaluate(df)

    print("\n=== Likes Prediction Model Metrics ===")
    for metric_name, metric_value in metrics.items():
        print(f"{metric_name}: {metric_value:.4f}")

    save_insights(insights_path, insights, metrics, time_stats, caption_stats)

    print("\n=== Output Files ===")
    print(f"Insights report: {insights_path}")
    print(f"Likes vs Comments plot: {likes_comments_plot}")
    print(f"Hashtag frequency plot: {hashtag_plot}")
    print(f"Engagement over time plot: {engagement_time_plot}")


if __name__ == "__main__":
    main()