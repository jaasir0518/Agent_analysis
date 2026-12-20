
import pandas as pd
import pytest

import src.data_collection as collection


def test_normalize_id():
    assert collection.normalize_id(" ag001 ") == "AG001"


def test_get_date_retries_invalid_input(monkeypatch):
    answers = iter(["18-12-2026", "2026-12-18"])
    monkeypatch.setattr("builtins.input", lambda _: next(answers))

    assert collection.get_date("Date: ") == "2026-12-18"


def test_get_timestamp_retries_invalid_input(monkeypatch):
    answers = iter(["wrong-date", "2026-12-18 21:30"])
    monkeypatch.setattr("builtins.input", lambda _: next(answers))

    assert collection.get_timestamp("Timestamp: ") == "2026-12-18 21:30"


def test_confirm_save_yes(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "yes")

    assert collection.confirm_save() is True


def test_confirm_save_no(monkeypatch):
    monkeypatch.setattr("builtins.input", lambda _: "no")

    assert collection.confirm_save() is False


def test_get_unique_id_rejects_duplicate_case_insensitively(monkeypatch):
    existing = pd.DataFrame({"agent_id": ["AG001"]})
    monkeypatch.setattr(collection, "get_records", lambda _: existing)

    answers = iter(["ag001", "AG002"])
    monkeypatch.setattr("builtins.input", lambda _: next(answers))

    assert collection.get_unique_id(
        "Agent ID: ", "Agents", "agent_id"
    ) == "AG002"


def test_get_existing_id_rejects_unknown_id(monkeypatch):
    answers = iter(["UNKNOWN", "AG001"])
    monkeypatch.setattr("builtins.input", lambda _: next(answers))

    result = collection.get_existing_id(
        "Agent ID: ",
        {"AG001"},
        "Agent does not exist.",
    )

    assert result == "AG001"
