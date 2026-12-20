
import src.excel_manager as excel_manager


def test_workbook_creation(tmp_path, monkeypatch):
    """Test workbook creation without touching the real dataset."""

    test_data_dir = tmp_path / "data"
    test_excel_file = test_data_dir / "test_agent_network.xlsx"

    monkeypatch.setattr(excel_manager, "DATA_DIR", test_data_dir)
    monkeypatch.setattr(excel_manager, "EXCEL_FILE", test_excel_file)

    excel_manager.initialize_workbook()

    agents = excel_manager.get_records("Agents")

    assert list(agents.columns) == [
        "agent_id",
        "company_name",
        "industry",
        "capabilities",
        "registration_date",
        "status",
    ]


def test_add_agent_record(tmp_path, monkeypatch):
    """Test adding an agent to a temporary workbook."""

    test_data_dir = tmp_path / "data"
    test_excel_file = test_data_dir / "test_agent_network.xlsx"

    monkeypatch.setattr(excel_manager, "DATA_DIR", test_data_dir)
    monkeypatch.setattr(excel_manager, "EXCEL_FILE", test_excel_file)

    excel_manager.add_record(
        "Agents",
        {
            "agent_id": "TEST001",
            "company_name": "Test Company",
            "industry": "Technology",
            "capabilities": "Testing",
            "registration_date": "2026-12-18",
            "status": "Active",
        },
    )

    agents = excel_manager.get_records("Agents")

    assert len(agents) == 1
    assert agents.iloc[0]["agent_id"] == "TEST001"


def test_complete_analysis_stops_when_preprocessing_fails(monkeypatch):
    import main

    calls = []

    monkeypatch.setattr(main, "preprocess_workbook", lambda: False)
    monkeypatch.setattr(
        main, "run_analysis", lambda: calls.append("analysis")
    )
    monkeypatch.setattr(
        main, "generate_all_charts", lambda: calls.append("charts")
    )
    monkeypatch.setattr(
        main, "generate_all_reports", lambda: calls.append("reports")
    )

    main.run_complete_analysis()

    assert calls == []
