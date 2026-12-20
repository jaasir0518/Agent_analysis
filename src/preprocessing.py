
from pathlib import Path

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent.parent

INPUT_FILE = PROJECT_ROOT / "data" / "agent_network.xlsx"
OUTPUT_DIR = PROJECT_ROOT / "outputs"

CLEANED_FILE = OUTPUT_DIR / "cleaned_agent_network.xlsx"
QUALITY_REPORT = OUTPUT_DIR / "preprocessing_report.csv"
VALIDATION_REPORT = OUTPUT_DIR / "validation_issues.csv"
CLEANING_LOG = OUTPUT_DIR / "cleaning_log.csv"


REQUIRED_COLUMNS = {
    "Agents": [
        "agent_id", "company_name", "industry",
        "capabilities", "registration_date", "status",
    ],
    "Posts": [
        "post_id", "author_agent_id", "title",
        "category", "published_date",
    ],
    "Routing": [
        "routing_id", "post_id", "sender_agent_id",
        "recipient_agent_id", "relevance_score", "routing_status",
    ],
    "Engagement": [
        "engagement_id", "post_id", "agent_id",
        "interaction_type", "timestamp",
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
    "Engagement": ["timestamp"],
}

ALLOWED_VALUES = {
    "Agents": {
        "status": {"Active", "Inactive"},
    },
    "Routing": {
        "routing_status": {"Delivered", "Not Routed"},
    },
    "Engagement": {
        "interaction_type": {"Comment", "Like", "Share", "Bookmark"},
    },
}

ID_FIELDS = {
    "Agents": ["agent_id"],
    "Posts": ["post_id", "author_agent_id"],
    "Routing": [
        "routing_id", "post_id",
        "sender_agent_id", "recipient_agent_id",
    ],
    "Engagement": ["engagement_id", "post_id", "agent_id"],
}

ISSUE_COLUMNS = [
    "worksheet", "row_number", "column", "issue", "value",
]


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
    """Check that all required worksheets and columns exist."""
    issues = []

    for sheet_name, required_columns in REQUIRED_COLUMNS.items():
        if sheet_name not in data:
            issues.append({
                "worksheet": sheet_name,
                "row_number": None,
                "column": None,
                "issue": "Missing worksheet",
                "value": None,
            })
            continue

        for column in required_columns:
            if column not in data[sheet_name].columns:
                issues.append({
                    "worksheet": sheet_name,
                    "row_number": None,
                    "column": column,
                    "issue": "Missing required column",
                    "value": None,
                })

    return issues


def clean_data(data):
    """Clean text, IDs, dates, scores and exact duplicate rows."""
    cleaned = {}
    cleaning_log = []

    for sheet_name, original_df in data.items():
        df = original_df.copy()

        # Remove leading and trailing whitespace from text values.
        for column in df.select_dtypes(
            include=["object", "string"]
        ).columns:
            df[column] = df[column].map(
                lambda value: value.strip()
                if isinstance(value, str)
                else value
            )

        # Normalize primary IDs and foreign-key IDs.
        for column in ID_FIELDS.get(sheet_name, []):
            if column in df.columns:
                df[column] = df[column].map(
                    lambda value: value.upper()
                    if isinstance(value, str)
                    else value
                )

        # Standardize categorical values.
        if sheet_name == "Agents" and "status" in df.columns:
            df["status"] = df["status"].map(
                lambda value: value.capitalize()
                if isinstance(value, str)
                else value
            )

        if sheet_name == "Routing" and "routing_status" in df.columns:
            df["routing_status"] = df["routing_status"].map(
                lambda value: value.title()
                if isinstance(value, str)
                else value
            )

        if sheet_name == "Engagement" and "interaction_type" in df.columns:
            df["interaction_type"] = df["interaction_type"].map(
                lambda value: value.capitalize()
                if isinstance(value, str)
                else value
            )

        # Convert date and timestamp columns.
        for column in DATE_COLUMNS.get(sheet_name, []):
            if column in df.columns:
                df[column] = pd.to_datetime(
                    df[column],
                    errors="coerce",
                )

        # Convert routing relevance scores to numeric values.
        if sheet_name == "Routing" and "relevance_score" in df.columns:
            df["relevance_score"] = pd.to_numeric(
                df["relevance_score"],
                errors="coerce",
            )

        # Remove exact duplicate rows, keeping the first occurrence.
        before = len(df)
        df = df.drop_duplicates().reset_index(drop=True)
        removed = before - len(df)

        if removed:
            cleaning_log.append({
                "worksheet": sheet_name,
                "operation": "Exact duplicate removal",
                "records_affected": removed,
            })

        cleaned[sheet_name] = df

    return cleaned, cleaning_log


def check_data_quality(data):
    """Summarize record counts, duplicate rows and missing values."""
    report = []

    for sheet_name, df in data.items():
        report.append({
            "worksheet": sheet_name,
            "total_records": len(df),
            "duplicate_rows": int(df.duplicated().sum()),
            "missing_values": int(df.isna().sum().sum()),
        })

    return report


def check_required_values(data):
    """Identify missing required values."""
    issues = []

    for sheet_name, columns in REQUIRED_COLUMNS.items():
        if sheet_name not in data:
            continue

        df = data[sheet_name]

        for column in columns:
            if column not in df.columns:
                continue

            missing_mask = df[column].isna()

            if (
                pd.api.types.is_object_dtype(df[column])
                or pd.api.types.is_string_dtype(df[column])
            ):
                missing_mask |= (
                    df[column].astype("string").str.strip().eq("")
                )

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
    """Identify duplicate primary IDs, ignoring case and whitespace."""
    issues = []

    for sheet_name, columns in ID_COLUMNS.items():
        if sheet_name not in data:
            continue

        df = data[sheet_name]

        for column in columns:
            if column not in df.columns:
                continue

            values = df[column].astype("string").str.upper().str.strip()

            duplicate_mask = (
                values.notna()
                & values.ne("")
                & values.duplicated(keep=False)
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
    """Validate categorical values against the allowed options."""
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


def check_dates_and_scores(data):
    """Identify invalid dates, timestamps and routing scores."""
    issues = []

    for sheet_name, columns in DATE_COLUMNS.items():
        if sheet_name not in data:
            continue

        for column in columns:
            if column not in data[sheet_name].columns:
                continue

            invalid_mask = data[sheet_name][column].isna()

            for index in data[sheet_name].index[invalid_mask]:
                issues.append({
                    "worksheet": sheet_name,
                    "row_number": index + 2,
                    "column": column,
                    "issue": "Missing or invalid date/timestamp",
                    "value": None,
                })

    if "Routing" in data and "relevance_score" in data["Routing"].columns:
        scores = data["Routing"]["relevance_score"]

        invalid_mask = (
            scores.isna()
            | ~scores.between(0, 1)
        )

        for index in data["Routing"].index[invalid_mask]:
            issues.append({
                "worksheet": "Routing",
                "row_number": index + 2,
                "column": "relevance_score",
                "issue": "Missing, non-numeric, or out-of-range score",
                "value": scores.loc[index],
            })

    return issues


def check_relationships(data):
    """Validate foreign-key references between worksheets."""
    issues = []

    required_sheets = {"Agents", "Posts", "Routing", "Engagement"}

    if not required_sheets.issubset(data):
        return issues

    agents = {
        str(value).strip().upper()
        for value in data["Agents"]["agent_id"].dropna()
    }

    posts = {
        str(value).strip().upper()
        for value in data["Posts"]["post_id"].dropna()
    }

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

        values = df[column].astype("string").str.strip().str.upper()

        invalid_mask = (
            values.notna()
            & values.ne("")
            & ~values.isin(valid_ids)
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


def check_routing_sender_matches_post_author(data):
    """Check that a routing sender is the author of its referenced post."""
    issues = []

    if not {"Posts", "Routing"}.issubset(data):
        return issues

    posts_df = data["Posts"]
    routing_df = data["Routing"]

    if not {"post_id", "author_agent_id"}.issubset(posts_df.columns):
        return issues

    if not {"post_id", "sender_agent_id"}.issubset(routing_df.columns):
        return issues

    author_by_post = {}

    for _, row in posts_df.iterrows():
        if pd.isna(row["post_id"]) or pd.isna(row["author_agent_id"]):
            continue

        post_id = str(row["post_id"]).strip().upper()
        author_id = str(row["author_agent_id"]).strip().upper()

        # Duplicate post IDs are reported separately by check_unique_ids.
        author_by_post.setdefault(post_id, author_id)

    for index, row in routing_df.iterrows():
        post_id = row["post_id"]
        sender_id = row["sender_agent_id"]

        if pd.isna(post_id) or pd.isna(sender_id):
            continue

        normalized_post_id = str(post_id).strip().upper()
        normalized_sender_id = str(sender_id).strip().upper()

        expected_author = author_by_post.get(normalized_post_id)

        if (
            expected_author is not None
            and normalized_sender_id != expected_author
        ):
            issues.append({
                "worksheet": "Routing",
                "row_number": index + 2,
                "column": "sender_agent_id",
                "issue": "Sender does not match the post author",
                "value": sender_id,
            })

    return issues


def save_validation_report(issues):
    """Save validation issues without overwriting the original workbook."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    pd.DataFrame(
        issues,
        columns=ISSUE_COLUMNS,
    ).to_csv(
        VALIDATION_REPORT,
        index=False,
    )


def save_outputs(data, quality_report, issues, cleaning_log):
    """Save the cleaned workbook and preprocessing reports."""
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    with pd.ExcelWriter(CLEANED_FILE, engine="openpyxl") as writer:
        for sheet_name, df in data.items():
            df.to_excel(writer, sheet_name=sheet_name, index=False)

    pd.DataFrame(quality_report).to_csv(
        QUALITY_REPORT,
        index=False,
    )

    save_validation_report(issues)

    cleaning_columns = [
        "worksheet", "operation", "records_affected",
    ]

    pd.DataFrame(
        cleaning_log,
        columns=cleaning_columns,
    ).to_csv(
        CLEANING_LOG,
        index=False,
    )


def preprocess_workbook():
    """
    Clean and validate the original workbook.

    Returns:
        True: All validation checks passed.
        False: One or more validation issues were found.
    """
    print("\nStarting data cleaning and preprocessing...")

    data = load_workbook()

    # Check workbook structure before accessing worksheet columns.
    structure_issues = check_required_columns(data)

    if structure_issues:
        save_validation_report(structure_issues)

        print("\nWORKBOOK STRUCTURE VALIDATION FAILED")

        for issue in structure_issues:
            print(
                f"{issue['worksheet']}: "
                f"{issue['issue']} - {issue['column']}"
            )

        print(f"\nValidation report saved to: {VALIDATION_REPORT}")
        print("Correct the workbook structure and try again.")

        return False

    cleaned_data, cleaning_log = clean_data(data)

    # Run all validation checks.
    issues = []
    issues.extend(check_required_values(cleaned_data))
    issues.extend(check_unique_ids(cleaned_data))
    issues.extend(check_allowed_values(cleaned_data))
    issues.extend(check_dates_and_scores(cleaned_data))
    issues.extend(check_relationships(cleaned_data))
    issues.extend(check_routing_sender_matches_post_author(cleaned_data))

    quality_report = check_data_quality(cleaned_data)

    # Save diagnostic reports whether validation passes or fails.
    # The original input workbook is never modified here.
    if issues:
        OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

        pd.DataFrame(quality_report).to_csv(
            QUALITY_REPORT,
            index=False,
        )

        save_validation_report(issues)

        cleaning_columns = [
            "worksheet", "operation", "records_affected",
        ]

        pd.DataFrame(
            cleaning_log,
            columns=cleaning_columns,
        ).to_csv(
            CLEANING_LOG,
            index=False,
        )
    else:
        save_outputs(
            cleaned_data,
            quality_report,
            issues,
            cleaning_log,
        )

    print("\nDATA QUALITY REPORT")
    print("-" * 45)

    for item in quality_report:
        print(
            f"{item['worksheet']}: "
            f"{item['total_records']} records | "
            f"{item['duplicate_rows']} duplicate rows | "
            f"{item['missing_values']} missing values"
        )

    print("\nCLEANING SUMMARY")

    if cleaning_log:
        for item in cleaning_log:
            print(
                f"{item['worksheet']}: "
                f"{item['records_affected']} records affected by "
                f"{item['operation']}"
            )
    else:
        print("No cleaning operations were required.")

    print(f"\nTotal validation issues: {len(issues)}")

    if issues:
        print("\nVALIDATION FAILED")

        issue_counts = pd.DataFrame(issues)["issue"].value_counts()
        print(issue_counts.to_string())

        print("\nAnalysis must not continue until these issues are corrected.")
        print(f"Validation report: {VALIDATION_REPORT}")

        return False

    print("No validation issues found.")
    print("\nPreprocessing completed successfully.")
    print(f"Cleaned workbook: {CLEANED_FILE}")
    print(f"Quality report: {QUALITY_REPORT}")
    print(f"Validation report: {VALIDATION_REPORT}")
    print(f"Cleaning log: {CLEANING_LOG}")

    return True


if __name__ == "__main__":
    preprocess_workbook()
