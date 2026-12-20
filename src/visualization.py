
from pathlib import Path

import matplotlib
matplotlib.use("Agg")

import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = PROJECT_ROOT / "outputs" / "cleaned_agent_network.xlsx"
CHART_DIR = PROJECT_ROOT / "outputs" / "charts"


def load_cleaned_data():
    """Load all worksheets from the cleaned workbook."""
    if not INPUT_FILE.exists():
        raise FileNotFoundError(
            f"Cleaned workbook not found: {INPUT_FILE}. "
            "Run preprocessing.py first."
        )

    return pd.read_excel(
        INPUT_FILE,
        sheet_name=None,
        engine="openpyxl",
    )


def save_chart(filename):
    """Save the current chart and close its figure."""
    CHART_DIR.mkdir(parents=True, exist_ok=True)

    output_path = CHART_DIR / filename

    plt.tight_layout()
    plt.savefig(output_path, dpi=300, bbox_inches="tight")
    plt.close()

    print(f"Chart saved: {output_path}")


def plot_agent_industries(data):
    """Create a bar chart of agents by industry."""
    counts = data["Agents"]["industry"].value_counts()

    plt.figure(figsize=(12, 6))
    sns.barplot(
        x=counts.values,
        y=counts.index,
    )

    plt.title("AI Agents by Industry")
    plt.xlabel("Number of Agents")
    plt.ylabel("Industry")

    save_chart("agent_industry_distribution.png")


def plot_agent_status(data):
    """Create a pie chart of agent statuses."""
    counts = data["Agents"]["status"].value_counts()

    if counts.empty:
        print("Skipping agent status chart: no data.")
        return

    plt.figure(figsize=(7, 7))
    plt.pie(
        counts.values,
        labels=counts.index,
        autopct="%1.1f%%",
        startangle=90,
    )

    plt.title("Agent Status Distribution")

    save_chart("agent_status_distribution.png")


def plot_post_categories(data):
    """Create a bar chart of posts by category."""
    counts = data["Posts"]["category"].value_counts()

    plt.figure(figsize=(11, 6))
    sns.barplot(
        x=counts.values,
        y=counts.index,
    )

    plt.title("Posts by Category")
    plt.xlabel("Number of Posts")
    plt.ylabel("Category")

    save_chart("post_category_distribution.png")


def plot_routing_status(data):
    """Create a bar chart of routing statuses."""
    counts = data["Routing"]["routing_status"].value_counts()

    plt.figure(figsize=(8, 5))
    sns.barplot(
        x=counts.index,
        y=counts.values,
    )

    plt.title("Routing Status Distribution")
    plt.xlabel("Routing Status")
    plt.ylabel("Number of Records")

    save_chart("routing_status_distribution.png")


def plot_relevance_scores(data):
    """Create a histogram of routing relevance scores."""
    scores = pd.to_numeric(
        data["Routing"]["relevance_score"],
        errors="coerce",
    ).dropna()

    if scores.empty:
        print("Skipping relevance score chart: no valid scores.")
        return

    plt.figure(figsize=(9, 5))
    sns.histplot(
        scores,
        bins=10,
        kde=len(scores) > 1,
    )

    plt.title("Routing Relevance Score Distribution")
    plt.xlabel("Relevance Score")
    plt.ylabel("Frequency")

    plt.xlim(0, 1)

    save_chart("relevance_score_distribution.png")


def plot_engagement_types(data):
    """Create a bar chart of engagement types."""
    counts = data["Engagement"]["interaction_type"].value_counts()

    plt.figure(figsize=(9, 5))
    sns.barplot(
        x=counts.index,
        y=counts.values,
    )

    plt.title("Engagement by Interaction Type")
    plt.xlabel("Interaction Type")
    plt.ylabel("Number of Interactions")

    save_chart("engagement_type_distribution.png")


def plot_engagement_trend(data):
    """Create a line chart of daily engagement."""
    engagement = data["Engagement"].copy()

    if engagement.empty:
        print("Skipping engagement trend chart: no data.")
        return

    engagement["timestamp"] = pd.to_datetime(
        engagement["timestamp"],
        errors="coerce",
    )

    engagement = engagement.dropna(subset=["timestamp"])

    if engagement.empty:
        print("Skipping engagement trend chart: no valid timestamps.")
        return

    daily_counts = (
        engagement
        .set_index("timestamp")
        .resample("D")
        .size()
    )

    plt.figure(figsize=(11, 5))
    sns.lineplot(
        x=daily_counts.index,
        y=daily_counts.values,
        marker="o",
    )

    plt.title("Daily Engagement Trend")
    plt.xlabel("Date")
    plt.ylabel("Number of Interactions")
    plt.xticks(rotation=45)

    save_chart("daily_engagement_trend.png")


def generate_all_charts():
    """Generate all visualization charts."""
    print("\nStarting data visualization...")

    sns.set_theme(style="whitegrid")

    data = load_cleaned_data()

    plot_agent_industries(data)
    plot_agent_status(data)
    plot_post_categories(data)
    plot_routing_status(data)
    plot_relevance_scores(data)
    plot_engagement_types(data)
    plot_engagement_trend(data)

    print("\nVisualization completed successfully!")
    print(f"Charts directory: {CHART_DIR}")


if __name__ == "__main__":
    generate_all_charts()
