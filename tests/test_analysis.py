
import pandas as pd

from src.analysis import (
    analyze_agents,
    analyze_posts,
    analyze_routing,
    analyze_engagement,
    analyze_engagement_trend,
)


def sample_data():
    return {
        "Agents": pd.DataFrame({
            "agent_id": ["AG001", "AG002", "AG003"],
            "status": ["Active", "Active", "Inactive"],
            "industry": ["Technology", "Technology", "Finance"],
        }),
        "Posts": pd.DataFrame({
            "post_id": ["POST001", "POST002"],
            "author_agent_id": ["AG001", "AG002"],
            "category": ["Technology", "Education"],
        }),
        "Routing": pd.DataFrame({
            "routing_id": ["R001", "R002"],
            "post_id": ["POST001", "POST002"],
            "sender_agent_id": ["AG001", "AG002"],
            "recipient_agent_id": ["AG002", "AG003"],
            "relevance_score": [0.8, 0.6],
            "routing_status": ["Delivered", "Not Routed"],
        }),
        "Engagement": pd.DataFrame({
            "engagement_id": ["E001", "E002", "E003"],
            "post_id": ["POST001", "POST001", "POST002"],
            "agent_id": ["AG002", "AG003", "AG001"],
            "interaction_type": ["Like", "Comment", "Share"],
            "timestamp": [
                "2026-12-18 10:00",
                "2026-12-18 11:00",
                "2026-12-19 12:00",
            ],
        }),
    }


def test_analyze_agents():
    result = analyze_agents(sample_data())

    assert result["total_agents"] == 3
    assert result["active_agents"] == 2
    assert result["inactive_agents"] == 1
    assert result["agents_by_industry"]["Technology"] == 2


def test_analyze_posts():
    result = analyze_posts(sample_data())

    assert result["total_posts"] == 2
    assert result["posts_by_category"]["Technology"] == 1
    assert result["posts_by_author"]["AG001"] == 1


def test_analyze_routing():
    result = analyze_routing(sample_data())

    assert result["total_routing_records"] == 2
    assert result["delivered_records"] == 1
    assert result["not_routed_records"] == 1
    assert result["average_relevance_score"] == 0.7
    assert result["recipients_per_post"]["POST001"] == 1


def test_analyze_engagement():
    result = analyze_engagement(sample_data())

    assert result["total_interactions"] == 3
    assert result["interactions_by_type"]["Like"] == 1
    assert result["interactions_by_agent"]["AG002"] == 1
    assert result["interactions_by_post"]["POST001"] == 2


def test_analyze_engagement_trend():
    result = analyze_engagement_trend(sample_data())

    assert result == {
        "2026-12-18": 2,
        "2026-12-19": 1,
    }


def test_empty_engagement_trend():
    data = sample_data()
    data["Engagement"] = data["Engagement"].iloc[0:0]

    assert analyze_engagement_trend(data) == {}
