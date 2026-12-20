
from pathlib import Path

import numpy as np
import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent
INPUT_FILE = PROJECT_ROOT / "outputs" / "cleaned_agent_network.xlsx"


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


def analyze_agents(data):
    """Calculate agent statistics."""
    agents = data["Agents"]

    return {
        "total_agents": len(agents),
        "active_agents": int(
            agents["status"].eq("Active").sum()
        ),
        "inactive_agents": int(
            agents["status"].eq("Inactive").sum()
        ),
        "agents_by_industry": (
            agents["industry"]
            .value_counts()
            .to_dict()
        ),
    }


def analyze_posts(data):
    """Calculate post statistics."""
    posts = data["Posts"]

    return {
        "total_posts": len(posts),
        "posts_by_category": (
            posts["category"]
            .value_counts()
            .to_dict()
        ),
        "posts_by_author": (
            posts["author_agent_id"]
            .value_counts()
            .to_dict()
        ),
    }


def analyze_routing(data):
    """Calculate routing statistics."""
    routing = data["Routing"]

    average_score = routing["relevance_score"].mean()

    return {
        "total_routing_records": len(routing),
        "delivered_records": int(
            routing["routing_status"].eq("Delivered").sum()
        ),
        "not_routed_records": int(
            routing["routing_status"].eq("Not Routed").sum()
        ),
        "average_relevance_score": (
            float(average_score)
            if pd.notna(average_score)
            else None
        ),
        "recipients_per_post": (
            routing.groupby("post_id")["recipient_agent_id"]
            .nunique()
            .to_dict()
        ),
    }


def analyze_engagement(data):
    """Calculate engagement statistics."""
    engagement = data["Engagement"]

    return {
        "total_interactions": len(engagement),
        "interactions_by_type": (
            engagement["interaction_type"]
            .value_counts()
            .to_dict()
        ),
        "interactions_by_agent": (
            engagement["agent_id"]
            .value_counts()
            .to_dict()
        ),
        "interactions_by_post": (
            engagement["post_id"]
            .value_counts()
            .to_dict()
        ),
    }


def analyze_engagement_trend(data):
    """Calculate daily engagement totals."""
    engagement = data["Engagement"].copy()

    if engagement.empty:
        return {}

    engagement["timestamp"] = pd.to_datetime(
        engagement["timestamp"],
        errors="coerce",
    )

    valid_dates = engagement.dropna(subset=["timestamp"])

    if valid_dates.empty:
        return {}

    daily_counts = (
        valid_dates.assign(
            date=valid_dates["timestamp"].dt.date
        )
        .groupby("date")
        .size()
        .sort_index()
    )

    return {
        str(date): int(count)
        for date, count in daily_counts.items()
    }


def run_analysis():
    """Run and display all analysis sections."""
    data = load_cleaned_data()

    required_sheets = {
        "Agents", "Posts", "Routing", "Engagement"
    }

    if not required_sheets.issubset(data):
        raise ValueError("The cleaned workbook is missing required worksheets.")

    print("\n" + "=" * 55)
    print("          AI AGENT NETWORK DATA ANALYSIS")
    print("=" * 55)

    results = {
        "Agents": analyze_agents(data),
        "Posts": analyze_posts(data),
        "Routing": analyze_routing(data),
        "Engagement": analyze_engagement(data),
        "Engagement Trend": analyze_engagement_trend(data),
    }

    for section, metrics in results.items():
        print(f"\n{section.upper()} ANALYSIS")
        print("-" * 45)

        if not metrics:
            print("No data available.")
            continue

        for metric, value in metrics.items():
            print(f"{metric.replace('_', ' ').title()}: {value}")

    print("\n" + "=" * 55)
    print("              ANALYSIS COMPLETED")
    print("=" * 55)

    return results


if __name__ == "__main__":
    run_analysis()
