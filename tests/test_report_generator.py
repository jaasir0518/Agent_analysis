
import pandas as pd

import src.report_generator as reports


def test_generate_all_reports(tmp_path, monkeypatch):
    """Verify all six CSV reports are generated."""

    sample_data = {
        "Agents": pd.DataFrame({
            "agent_id": ["AG001", "AG002"],
            "status": ["Active", "Inactive"],
            "industry": ["Technology", "Finance"],
        }),
        "Posts": pd.DataFrame({
            "post_id": ["POST001"],
            "author_agent_id": ["AG001"],
            "category": ["Technology"],
        }),
        "Routing": pd.DataFrame({
            "routing_id": ["R001"],
            "post_id": ["POST001"],
            "sender_agent_id": ["AG001"],
            "recipient_agent_id": ["AG002"],
            "relevance_score": [0.8],
            "routing_status": ["Delivered"],
        }),
        "Engagement": pd.DataFrame({
            "engagement_id": ["E001"],
            "post_id": ["POST001"],
            "agent_id": ["AG002"],
            "interaction_type": ["Like"],
            "timestamp": ["2026-12-18 10:00"],
        }),
    }

    monkeypatch.setattr(
        reports,
        "load_cleaned_data",
        lambda: sample_data,
    )

    monkeypatch.setattr(
        reports,
        "REPORT_DIR",
        tmp_path,
    )

    reports.generate_all_reports()

    expected_files = [
        "overall_summary.csv",
        "agent_report.csv",
        "post_report.csv",
        "routing_report.csv",
        "engagement_report.csv",
        "engagement_trend.csv",
    ]

    for filename in expected_files:
        path = tmp_path / filename

        assert path.exists()
        assert path.stat().st_size > 0

        report_data = pd.read_csv(path)
        assert not report_data.empty


def test_overall_report_contains_expected_totals(tmp_path, monkeypatch):
    """Verify overall summary values."""

    monkeypatch.setattr(
        reports,
        "REPORT_DIR",
        tmp_path,
    )

    results = {
        "Agents": {
            "total_agents": 31,
            "active_agents": 28,
            "inactive_agents": 3,
        },
        "Posts": {"total_posts": 26},
        "Routing": {
            "total_routing_records": 25,
            "delivered_records": 18,
            "not_routed_records": 7,
            "average_relevance_score": 0.802,
        },
        "Engagement": {"total_interactions": 20},
    }

    reports.generate_overall_report(results)

    summary = pd.read_csv(tmp_path / "overall_summary.csv")

    total_agents = summary.loc[
        summary["metric"] == "Total Agents", "value"
    ].iloc[0]

    assert total_agents == 31
