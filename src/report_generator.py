
from pathlib import Path

import pandas as pd

from src.analysis import (
    load_cleaned_data,
    analyze_agents,
    analyze_posts,
    analyze_routing,
    analyze_engagement,
    analyze_engagement_trend,
)


PROJECT_ROOT = Path(__file__).resolve().parent.parent
REPORT_DIR = PROJECT_ROOT / "outputs" / "reports"


def save_report(dataframe, filename):
    """Save a DataFrame as a CSV report."""
    REPORT_DIR.mkdir(parents=True, exist_ok=True)

    output_path = REPORT_DIR / filename

    dataframe.to_csv(output_path, index=False)

    print(f"Report saved: {output_path}")


def generate_overall_report(results):
    """Generate an overall project summary."""
    summary = pd.DataFrame([
        {
            "metric": "Total Agents",
            "value": results["Agents"]["total_agents"],
        },
        {
            "metric": "Active Agents",
            "value": results["Agents"]["active_agents"],
        },
        {
            "metric": "Inactive Agents",
            "value": results["Agents"]["inactive_agents"],
        },
        {
            "metric": "Total Posts",
            "value": results["Posts"]["total_posts"],
        },
        {
            "metric": "Total Routing Records",
            "value": results["Routing"]["total_routing_records"],
        },
        {
            "metric": "Delivered Records",
            "value": results["Routing"]["delivered_records"],
        },
        {
            "metric": "Not Routed Records",
            "value": results["Routing"]["not_routed_records"],
        },
        {
            "metric": "Average Relevance Score",
            "value": results["Routing"]["average_relevance_score"],
        },
        {
            "metric": "Total Engagements",
            "value": results["Engagement"]["total_interactions"],
        },
    ])

    save_report(summary, "overall_summary.csv")


def generate_agent_report(results):
    """Generate agent statistics."""
    rows = []

    for industry, count in results["Agents"]["agents_by_industry"].items():
        rows.append({
            "report_type": "Industry",
            "category": industry,
            "count": count,
        })

    for status, count in [
        ("Active", results["Agents"]["active_agents"]),
        ("Inactive", results["Agents"]["inactive_agents"]),
    ]:
        rows.append({
            "report_type": "Status",
            "category": status,
            "count": count,
        })

    save_report(pd.DataFrame(rows), "agent_report.csv")


def generate_post_report(results):
    """Generate post statistics."""
    rows = []

    for category, count in results["Posts"]["posts_by_category"].items():
        rows.append({
            "report_type": "Category",
            "category": category,
            "count": count,
        })

    for author, count in results["Posts"]["posts_by_author"].items():
        rows.append({
            "report_type": "Author",
            "category": author,
            "count": count,
        })

    save_report(pd.DataFrame(rows), "post_report.csv")


def generate_routing_report(results):
    """Generate routing statistics."""
    routing = results["Routing"]

    rows = [
        {
            "report_type": "Status",
            "category": "Delivered",
            "count": routing["delivered_records"],
        },
        {
            "report_type": "Status",
            "category": "Not Routed",
            "count": routing["not_routed_records"],
        },
        {
            "report_type": "Average Relevance Score",
            "category": "All Records",
            "count": routing["average_relevance_score"],
        },
    ]

    for post_id, count in routing["recipients_per_post"].items():
        rows.append({
            "report_type": "Recipients Per Post",
            "category": post_id,
            "count": count,
        })

    save_report(pd.DataFrame(rows), "routing_report.csv")


def generate_engagement_report(results):
    """Generate engagement statistics."""
    engagement = results["Engagement"]

    rows = []

    for interaction, count in engagement["interactions_by_type"].items():
        rows.append({
            "report_type": "Interaction Type",
            "category": interaction,
            "count": count,
        })

    for agent, count in engagement["interactions_by_agent"].items():
        rows.append({
            "report_type": "Agent",
            "category": agent,
            "count": count,
        })

    for post, count in engagement["interactions_by_post"].items():
        rows.append({
            "report_type": "Post",
            "category": post,
            "count": count,
        })

    save_report(pd.DataFrame(rows), "engagement_report.csv")


def generate_engagement_trend_report(results):
    """Generate daily engagement statistics."""
    trend = results["Engagement Trend"]

    dataframe = pd.DataFrame(
        list(trend.items()),
        columns=["date", "interaction_count"],
    )

    save_report(dataframe, "engagement_trend.csv")


def generate_all_reports():
    """Generate all CSV reports."""
    print("\nStarting CSV report generation...")

    data = load_cleaned_data()

    results = {
        "Agents": analyze_agents(data),
        "Posts": analyze_posts(data),
        "Routing": analyze_routing(data),
        "Engagement": analyze_engagement(data),
        "Engagement Trend": analyze_engagement_trend(data),
    }

    generate_overall_report(results)
    generate_agent_report(results)
    generate_post_report(results)
    generate_routing_report(results)
    generate_engagement_report(results)
    generate_engagement_trend_report(results)

    print("\nAll CSV reports generated successfully!")
    print(f"Report directory: {REPORT_DIR}")


if __name__ == "__main__":
    generate_all_reports()
