
from pathlib import Path

import pandas as pd
from openpyxl import Workbook, load_workbook


PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"
EXCEL_FILE = DATA_DIR / "agent_network.xlsx"


SHEETS = {
    "Agents": [
        "agent_id",
        "company_name",
        "industry",
        "capabilities",
        "registration_date",
        "status",
    ],
    "Posts": [
        "post_id",
        "author_agent_id",
        "title",
        "category",
        "published_date",
    ],
    "Routing": [
        "routing_id",
        "post_id",
        "sender_agent_id",
        "recipient_agent_id",
        "relevance_score",
        "routing_status",
    ],
    "Engagement": [
        "engagement_id",
        "post_id",
        "agent_id",
        "interaction_type",
        "timestamp",
    ],
}


def save_workbook(workbook):
    """Save workbook and provide a clear message if Excel locks the file."""
    try:
        workbook.save(EXCEL_FILE)

    except PermissionError as error:
        raise PermissionError(
            f"Cannot access '{EXCEL_FILE}'. "
            "Close the workbook in Microsoft Excel and try again."
        ) from error


def initialize_workbook():
    """
    Create the workbook if missing.

    For existing workbooks, add only missing worksheets or columns.
    Do not rewrite the workbook when no changes are required.
    """
    DATA_DIR.mkdir(parents=True, exist_ok=True)

    # Create a new workbook only when the file does not exist.
    if not EXCEL_FILE.exists():
        workbook = Workbook()

        # Remove the default worksheet.
        default_sheet = workbook.active
        workbook.remove(default_sheet)

        for sheet_name, columns in SHEETS.items():
            worksheet = workbook.create_sheet(title=sheet_name)
            worksheet.append(columns)

        save_workbook(workbook)
        workbook.close()

        print(f"New workbook created: {EXCEL_FILE}")
        return

    # Load the existing workbook without modifying its records.
    try:
        workbook = load_workbook(EXCEL_FILE)

    except PermissionError as error:
        raise PermissionError(
            "Cannot open the Excel workbook. "
            "Close it in Microsoft Excel and try again."
        ) from error

    changed = False

    try:
        for sheet_name, required_columns in SHEETS.items():

            # Create missing worksheets.
            if sheet_name not in workbook.sheetnames:
                worksheet = workbook.create_sheet(title=sheet_name)
                worksheet.append(required_columns)
                changed = True
                continue

            worksheet = workbook[sheet_name]

            # Read existing column headers.
            existing_columns = [
                worksheet.cell(row=1, column=column).value
                for column in range(1, worksheet.max_column + 1)
            ]

            # Handle an empty worksheet.
            if not any(
                value is not None
                for value in existing_columns
            ):
                for column_index, column_name in enumerate(
                    required_columns, start=1
                ):
                    worksheet.cell(
                        row=1,
                        column=column_index,
                        value=column_name,
                    )

                changed = True
                continue

            # Add only missing required columns.
            for column_name in required_columns:
                if column_name not in existing_columns:
                    new_column = worksheet.max_column + 1

                    worksheet.cell(
                        row=1,
                        column=new_column,
                        value=column_name,
                    )

                    existing_columns.append(column_name)
                    changed = True

        # Save only if a worksheet or column was added.
        if changed:
            save_workbook(workbook)
            print("Workbook structure updated successfully.")

        else:
            print("Workbook already initialized. No changes required.")

    finally:
        workbook.close()


def add_record(sheet_name, record):
    """Append a new record without replacing existing worksheet data."""

    if sheet_name not in SHEETS:
        raise ValueError(f"Unknown worksheet: {sheet_name}")

    if not isinstance(record, dict):
        raise TypeError("Record must be provided as a dictionary.")

    initialize_workbook()

    try:
        workbook = load_workbook(EXCEL_FILE)

        try:
            worksheet = workbook[sheet_name]

            headers = [
                worksheet.cell(row=1, column=column).value
                for column in range(1, worksheet.max_column + 1)
            ]

            # Keep only the expected fields for this worksheet.
            expected_columns = SHEETS[sheet_name]

            values = []

            for column in expected_columns:
                value = record.get(column)

                # Convert pandas missing values to Excel-compatible None.
                if pd.isna(value):
                    value = None

                values.append(value)

            # Find the correct position for each required field.
            row_values = []

            for column in headers:
                if column in expected_columns:
                    position = expected_columns.index(column)
                    row_values.append(values[position])
                else:
                    row_values.append(None)

            worksheet.append(row_values)

            save_workbook(workbook)

            print(
                f"Record successfully added to {sheet_name} worksheet."
            )

        finally:
            workbook.close()

    except PermissionError:
        raise


def get_records(sheet_name):
    """Return all records from the selected worksheet."""

    if sheet_name not in SHEETS:
        raise ValueError(f"Unknown worksheet: {sheet_name}")

    initialize_workbook()

    try:
        return pd.read_excel(
            EXCEL_FILE,
            sheet_name=sheet_name,
            engine="openpyxl",
        )

    except PermissionError as error:
        raise PermissionError(
            "Cannot read the Excel workbook. "
            "Close it in Microsoft Excel and try again."
        ) from error


if __name__ == "__main__":
    initialize_workbook()
