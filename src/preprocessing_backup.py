
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = PROJECT_ROOT / "data" / "agent_network.xlsx"
OUTPUT_DIR = PROJECT_ROOT / "outputs"

CLEANED_FILE = OUTPUT_DIR / "cleaned_agent_network.xlsx"
QUALITY_REPORT = OUTPUT_DIR / "preprocessing_report.csv"
VALIDATION_REPORT = OUTPUT_DIR / "validation_issues.csv"

REQUIRED_COLUMNS = {
    "Agents": [
        "agent_id", "company_name", "industry",
        "capabilities", "registration_date", "status"
    ],
    "Posts": [
        "post_id", "author_agent_id", "title",
        "category", "published_date"
    ],
    "Routing": [
        "routing_id", "post_id", "sender_agent_id",
        "recipient_agent_id", "relevance_score", "routing_status"
    ],
    "Engagement": [
        "engagement_id", "post_id", "agent_id",
        "interaction_type", "timestamp"
    ],
}

ID_COLUMNS = {
    "Agents": ["agent_id"],
    "Posts": ["post_id"],
    "Routing": ["routing_id"],
    "Engagement": ["engagement_id"],
}

DATE_COLUMNS = {
    "Agents": ["registration_date"],
    "Posts": ["published_date"],
    "Routing": [],
    "Engagement": ["timestamp"],
}

ALLOWED_VALUES = {
    "Agents": {
        "status": {"Active", "Inactive"}
    },
    "Routing": {
        "routing_status": {"Delivered", "Not Routed"}
    },
    "Engagement": {
        "interaction_type": {"Comment", "Like", "Share", "Bookmark"}
    },
}


def load_workbook():
    """Load all worksheets from the original workbook."""
    if not INPUT_FILE.exists():
        raise FileNotFoundError(f"Workbook not found: {INPUT_FILE}")

    return pd.read_excel(
        INPUT_FILE,
        sheet_name=None,
        engine="openpyxl",
    )


def check_required_columns(data):
    """Check that every worksheet has its expected columns."""
    issues = []

    for sheet_name, required in REQUIRED_COLUMNS.items():
        if sheet_name not in data:
            issues.append({
                "worksheet": sheet_name,
                "row_number": None,
                "column": None,
                "issue": "Missing worksheet",
                "value": None,
            })
            continue

        for column in required:
            if column not in data[sheet_name].columns:
                issues.append({
                    "worksheet": sheet_name,
                    "row_number": None,
                    "column": column,
                    "issue": "Missing required column",
                    "value": None,
                })

    return issues


def check_data_quality(data):
    """Summarize missing values and exact duplicate rows."""
    report = []

    for sheet_name, df in data.items():
        report.append({
            "worksheet": sheet_name,
            "total_records": len(df),
            "duplicate_rows": int(df.duplicated().sum()),
            "missing_values": int(df.isna().sum().sum()),
        })

    return report


def standardize_data(data):
    """Convert date and numeric columns to suitable data types."""
    issues = []

    for sheet_name, columns in DATE_COLUMNS.items():
        if sheet_name not in data:
            continue

        df = data[sheet_name]

        for column in columns:
            if column not in df.columns:
                continue

            original = df[column].copy()
            converted = pd.to_datetime(original, errors="coerce")

            invalid_mask = original.notna() & converted.isna()

            for index in df.index[invalid_mask]:
                issues.append({
                    "worksheet": sheet_name,
                    "row_number": index + 2,
                    "column": column,
                    "issue": "Invalid date or timestamp",
                    "value": original.loc[index],
                })

            df[column] = converted

        data[sheet_name] = df

    if "Routing" in data:
        df = data["Routing"]

        if "relevance_score" in df.columns:
            original = df["relevance_score"].copy()
            converted = pd.to_numeric(original, errors="coerce")

            invalid_mask = original.notna() & converted.isna()

            for index in df.index[invalid_mask]:
                issues.append({
                    "worksheet": "Routing",
                    "row_number": index + 2,
                    "column": "relevance_score",
                    "issue": "Non-numeric relevance score",
                    "value": original.loc[index],
                })

            df["relevance_score"] = converted
            data["Routing"] = df

    return data, issues


def check_required_values(data):
    """Identify missing values in required fields."""
    issues = []

    for sheet_name, columns in REQUIRED_COLUMNS.items():
        if sheet_name not in data:
            continue

        df = data[sheet_name]

        for column in columns:
            if column not in df.columns:
                continue

            missing_mask = df[column].isna()

            if df[column].dtype == "object":
                missing_mask = missing_mask | df[column].astype("string").str.strip().eq("")

            for index in df.index[missing_mask]:
                issues.append({
                    "worksheet": sheet_name,
                    "row_number": index + 2,
                    "column": column,
                    "issue": "Missing required value",
                    "value": None,
                })

    return issues


def check_unique_ids(data):
    """Check for missing and duplicate primary IDs."""
    issues = []

    for sheet_name, columns in ID_COLUMNS.items():
        if sheet_name not in data:
            continue

        df = data[sheet_name]

        for column in columns:
            if column not in df.columns:
                continue

            duplicate_mask = (
                df[column].notna()
                & df[column].duplicated(keep=False)
            )

            for index in df.index[duplicate_mask]:
                issues.append({
                    "worksheet": sheet_name,
                    "row_number": index + 2,
                    "column": column,
                    "issue": "Duplicate ID",
                    "value": df.loc[index, column],
                })

    return issues


def check_allowed_values(data):
    """Validate status and interaction-type values."""
    issues = []

    for sheet_name, rules in ALLOWED_VALUES.items():
        if sheet_name not in data:
            continue

        df = data[sheet_name]

        for column, allowed in rules.items():
            if column not in df.columns:
                continue

            invalid_mask = (
                df[column].notna()
                & ~df[column].isin(allowed)
            )

            for index in df.index[invalid_mask]:
                issues.append({
                    "worksheet": sheet_name,
                    "row_number": index + 2,
                    "column": column,
                    "issue": "Invalid value",
                    "value": df.loc[index, column],
                })

    return issues


def check_relevance_scores(data):
    """Ensure routing relevance scores are between 0 and 1."""
    issues = []

    if "Routing" not in data:
        return issues

    df = data["Routing"]

    if "relevance_score" not in df.columns:
        return issues

    invalid_mask = (
        df["relevance_score"].notna()
        & ~df["relevance_score"].between(0, 1)
    )

    for index in df.index[invalid_mask]:
        issues.append({
            "worksheet": "Routing",
            "row_number": index + 2,
            "column": "relevance_score",
            "issue": "Score outside allowed range (0 to 1)",
            "value": df.loc[index, "relevance_score"],
        })

    return issues


def check_relationships(data):
    """Validate foreign-key references between worksheets."""
    issues = []

    if not {"Agents", "Posts", "Routing", "Engagement"}.issubset(data):
        return issues

    agents = set(data["Agents"]["agent_id"].dropna())
    posts = set(data["Posts"]["post_id"].dropna())

    checks = [
        ("Posts", "author_agent_id", agents),
        ("Routing", "post_id", posts),
        ("Routing", "sender_agent_id", agents),
        ("Routing", "recipient_agent_id", agents),
        ("Engagement", "post_id", posts),
        ("Engagement", "agent_id", agents),
    ]

    for sheet_name, column, valid_ids in checks:
        df = data[sheet_name]

        if column not in df.columns:
            continue

        invalid_mask = (
            df[column].notna()
            & ~df[column].isin(valid_ids)
        )

        for index in df.index[invalid_mask]:
            issues.append({
                "worksheet": sheet_name,
                "row_number": index + 2,
                "column": column,
                "issue": "Invalid reference",
                "value": df.loc[index, column],
            })

    return issues


def save_outputs(data, quality_report, issues):
    """Save cleaned workbook and validation reports."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with pd.ExcelWriter(CLEANED_FILE, engine="openpyxl") as writer:
        for sheet_name, df in data.items():
            df.to_excel(writer, sheet_name=sheet_name, index=False)

    pd.DataFrame(quality_report).to_csv(
        QUALITY_REPORT,
        index=False,
    )

    issue_columns = [
        "worksheet", "row_number", "column", "issue", "value"
    ]

    pd.DataFrame(issues, columns=issue_columns).to_csv(
        VALIDATION_REPORT,
        index=False,
    )


def preprocess_workbook():
    """Execute the complete preprocessing workflow."""
    print("\nStarting advanced data preprocessing...")

    data = load_workbook()

    issues = check_required_columns(data)

    if issues:
        print("\nRequired worksheet structure is invalid.")
        for issue in issues:
            print(issue)
        raise ValueError("Fix the workbook structure before preprocessing.")

    quality_report = check_data_quality(data)

    data, date_and_numeric_issues = standardize_data(data)
    issues.extend(date_and_numeric_issues)

    issues.extend(check_required_values(data))
    issues.extend(check_unique_ids(data))
    issues.extend(check_allowed_values(data))
    issues.extend(check_relevance_scores(data))
    issues.extend(check_relationships(data))

    save_outputs(data, quality_report, issues)

    print("\nDATA QUALITY REPORT")
    print("-" * 45)

    for item in quality_report:
        print(
            f"{item['worksheet']}: "
            f"{item['total_records']} records | "
            f"{item['duplicate_rows']} duplicate rows | "
            f"{item['missing_values']} missing values"
        )

    print("\nVALIDATION SUMMARY")
    print(f"Total validation issues: {len(issues)}")

    if issues:
        print("\nIssues by type:")
        print(pd.DataFrame(issues)["issue"].value_counts().to_string())
    else:
        print("No validation issues found.")

    print("\nPreprocessing completed.")
    print(f"Cleaned workbook: {CLEANED_FILE}")
    print(f"Quality report: {QUALITY_REPORT}")
    print(f"Validation report: {VALIDATION_REPORT}")


if __name__ == "__main__":
    preprocess_workbook()
