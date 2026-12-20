
import pandas as pd
import pytest

import src.visualization as visualization


def create_sample_workbook(path):
    """Create a temporary workbook for visualization tests."""
    data = {
        "Agents": pd.DataFrame({
            "agent_id": ["AG001", "AG002"],
            "industry": ["Technology", "Finance"],
            "status": ["Active", "Inactive"],
        }),
        "Posts": pd.DataFrame({
            "post_id": ["POST001", "POST002"],
            "category": ["Technology", "Education"],
        }),
        "Routing": pd.DataFrame({
            "routing_id": ["R001", "R002"],
            "routing_status": ["Delivered", "Not Routed"],
            "relevance_score": [0.8, 0.6],
        }),
        "Engagement": pd.DataFrame({
            "engagement_id": ["E001", "E002"],
            "interaction_type": ["Like", "Comment"],
            "timestamp": [
                "2026-12-18 10:00",
                "2026-12-19 11:00",
            ],
        }),
    }

    with pd.ExcelWriter(path, engine="openpyxl") as writer:
        for sheet, dataframe in data.items():
            dataframe.to_excel(
                writer,
                sheet_name=sheet,
                index=False,
            )


def test_generate_all_charts(tmp_path, monkeypatch):
    """Verify that all seven charts are generated."""
    workbook = tmp_path / "test_workbook.xlsx"
    chart_dir = tmp_path / "charts"

    create_sample_workbook(workbook)

    monkeypatch.setattr(
        visualization,
        "INPUT_FILE",
        workbook,
    )

    monkeypatch.setattr(
        visualization,
        "CHART_DIR",
        chart_dir,
    )

    visualization.generate_all_charts()

    expected_files = [
        "agent_industry_distribution.png",
        "agent_status_distribution.png",
        "post_category_distribution.png",
        "routing_status_distribution.png",
        "relevance_score_distribution.png",
        "engagement_type_distribution.png",
        "daily_engagement_trend.png",
    ]

    for filename in expected_files:
        assert (chart_dir / filename).exists()
        assert (chart_dir / filename).stat().st_size > 0


def test_missing_workbook_raises_error(tmp_path, monkeypatch):
    """Verify missing input workbook is handled."""
    missing_file = tmp_path / "missing.xlsx"

    monkeypatch.setattr(
        visualization,
        "INPUT_FILE",
        missing_file,
    )

    with pytest.raises(FileNotFoundError):
        visualization.load_cleaned_data()