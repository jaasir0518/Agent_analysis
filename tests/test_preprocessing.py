
import pandas as pd
import src.preprocessing as preprocessing

from src.preprocessing import (
    clean_data,
    check_unique_ids,
    check_relationships,
    check_data_quality,
)


def test_clean_data_trims_whitespace_and_normalizes_ids():
    data = {
        "Agents": pd.DataFrame({
            "agent_id": [" ag001 "],
            "company_name": [" Test Company "],
            "industry": [" Technology "],
            "capabilities": [" Testing "],
            "registration_date": ["2026-12-18"],
            "status": ["ACTIVE"],
        })
    }

    cleaned, log = clean_data(data)
    agent = cleaned["Agents"].iloc[0]

    assert agent["agent_id"] == "AG001"
    assert agent["company_name"] == "Test Company"
    assert agent["status"] == "Active"
    assert pd.Timestamp(agent["registration_date"]) == pd.Timestamp("2026-12-18")


def test_clean_data_removes_exact_duplicate_rows():
    data = {
        "Agents": pd.DataFrame({
            "agent_id": ["AG001", "AG001"],
            "company_name": ["Test Company", "Test Company"],
        })
    }

    cleaned, log = clean_data(data)

    assert len(cleaned["Agents"]) == 1
    assert log[0]["records_affected"] == 1


def test_clean_data_preserves_records_with_duplicate_ids():
    data = {
        "Agents": pd.DataFrame({
            "agent_id": ["AG001", "AG001"],
            "company_name": ["Company A", "Company B"],
        })
    }

    cleaned, _ = clean_data(data)

    assert len(cleaned["Agents"]) == 2


def test_check_unique_ids_detects_case_insensitive_duplicates():
    data = {
        "Agents": pd.DataFrame({
            "agent_id": ["AG001", "ag001"],
        })
    }

    issues = check_unique_ids(data)

    assert len(issues) == 2
    assert all(issue["issue"] == "Duplicate ID" for issue in issues)


def test_check_relationships_detects_invalid_agent_reference():
    data = {
        "Agents": pd.DataFrame({
            "agent_id": ["AG001"],
        }),
        "Posts": pd.DataFrame({
            "post_id": ["POST001"],
            "author_agent_id": ["UNKNOWN"],
        }),
        "Routing": pd.DataFrame({
            "post_id": ["POST001"],
            "sender_agent_id": ["AG001"],
            "recipient_agent_id": ["AG001"],
        }),
        "Engagement": pd.DataFrame({
            "post_id": ["POST001"],
            "agent_id": ["AG001"],
        }),
    }

    issues = check_relationships(data)

    assert len(issues) == 1
    assert issues[0]["column"] == "author_agent_id"


def test_check_data_quality_counts_missing_values():
    data = {
        "Agents": pd.DataFrame({
            "agent_id": ["AG001", None],
        })
    }

    report = check_data_quality(data)

    assert report[0]["total_records"] == 2
    assert report[0]["missing_values"] == 1


def test_routing_sender_must_match_post_author():
    data = {
        "Posts": pd.DataFrame({
            "post_id": ["POST001"],
            "author_agent_id": ["AG001"],
        }),
        "Routing": pd.DataFrame({
            "post_id": ["POST001"],
            "sender_agent_id": ["AG002"],
        }),
    }

    issues = preprocessing.check_routing_sender_matches_post_author(data)

    assert len(issues) == 1
    assert issues[0]["issue"] == "Sender does not match the post author"
    assert issues[0]["value"] == "AG002"


def test_preprocessing_blocks_duplicate_agent_ids(tmp_path, monkeypatch):
    data = {
        "Agents": pd.DataFrame({
            "agent_id": ["AG001", "AG001"],
            "company_name": ["Company A", "Company B"],
            "industry": ["Technology", "Technology"],
            "capabilities": ["Testing", "Testing"],
            "registration_date": ["2026-12-18", "2026-12-18"],
            "status": ["Active", "Active"],
        }),
        "Posts": pd.DataFrame({
            "post_id": ["POST001"],
            "author_agent_id": ["AG001"],
            "title": ["Test post"],
            "category": ["Technology"],
            "published_date": ["2026-12-18"],
        }),
        "Routing": pd.DataFrame({
            "routing_id": ["ROUTE001"],
            "post_id": ["POST001"],
            "sender_agent_id": ["AG001"],
            "recipient_agent_id": ["AG001"],
            "relevance_score": [0.9],
            "routing_status": ["Delivered"],
        }),
        "Engagement": pd.DataFrame({
            "engagement_id": ["ENG001"],
            "post_id": ["POST001"],
            "agent_id": ["AG001"],
            "interaction_type": ["Like"],
            "timestamp": ["2026-12-18 10:00:00"],
        }),
    }

    monkeypatch.setattr(preprocessing, "load_workbook", lambda: data)
    monkeypatch.setattr(preprocessing, "OUTPUT_DIR", tmp_path)
    monkeypatch.setattr(
        preprocessing,
        "VALIDATION_REPORT",
        tmp_path / "validation_issues.csv",
    )
    monkeypatch.setattr(
        preprocessing,
        "QUALITY_REPORT",
        tmp_path / "preprocessing_report.csv",
    )
    monkeypatch.setattr(
        preprocessing,
        "CLEANING_LOG",
        tmp_path / "cleaning_log.csv",
    )

    result = preprocessing.preprocess_workbook()

    assert result is False

    issues = pd.read_csv(tmp_path / "validation_issues.csv")
    assert "Duplicate ID" in issues["issue"].values
