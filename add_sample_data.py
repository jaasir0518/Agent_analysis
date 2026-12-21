
"""
Expand data/agent_network.xlsx to exactly 500 records.

Safe to rerun:
- Existing records are preserved.
- Only missing records are generated.
- Duplicate IDs are avoided.
- A timestamped backup is created before workbook changes.
- Foreign-key and routing-author relationships are validated.
"""

from datetime import datetime, timedelta
from pathlib import Path
import shutil

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent
WORKBOOK = PROJECT_ROOT / "data" / "agent_network.xlsx"

# Target: exactly 500 records overall.
TARGETS = {
    "Agents": 75,
    "Posts": 100,
    "Routing": 200,
    "Engagement": 125,
}

INDUSTRIES = [
    ("Food Delivery", "Order tracking; delivery support; customer assistance"),
    ("FinTech", "Payment processing; transaction support; fraud monitoring"),
    ("Automotive", "Vehicle diagnostics; service scheduling; customer support"),
    ("E-commerce", "Order management; inventory tracking; delivery support"),
    ("Healthcare Technology", "Appointment coordination; patient support; records assistance"),
    ("Education Technology", "Course support; learner engagement; assessment assistance"),
    ("Travel", "Booking support; itinerary management; customer assistance"),
    ("Telecommunications", "Network support; plan management; billing assistance"),
    ("Software", "Workflow automation; technical support; product assistance"),
    ("Logistics", "Shipment tracking; fleet coordination; delivery management"),
]

COMPANY_NAMES = [
    "Northstar Digital", "BrightPath Systems", "CloudHarbor",
    "NexaWorks", "BluePeak Technologies", "Vertex Mobility",
    "UrbanBasket", "FinBridge", "CareSpring Digital",
    "LearnLoop", "RoutePilot", "ConnectSphere", "NovaCart",
    "PulseGrid", "EverTrail", "SwiftDesk", "DataCrest",
    "OrbitAssist", "GreenLane Tech", "SilverOak Systems",
    "MetroLink AI", "CoreWave", "Skyward Solutions",
    "PrimeNest", "Aster Technologies", "Redwood Digital",
    "Zenith Support",
]

POST_CATEGORIES = [
    "Operations", "Security", "Service Update",
    "Customer Support", "Product Update", "Technology",
    "Delivery", "Payments", "Automation", "Business Update",
]

POST_TOPICS = [
    "service reliability improvement",
    "customer support process update",
    "platform performance enhancement",
    "secure transaction awareness",
    "workflow automation initiative",
    "delivery experience improvement",
    "new customer assistance capability",
    "operational efficiency update",
    "system availability and monitoring",
    "product experience enhancement",
]

INTERACTION_TYPES = ["Comment", "Like", "Share", "Bookmark"]


def next_number(values, prefix):
    """Return the next unused numeric ID suffix."""
    numbers = []

    for value in values:
        text = str(value).strip().upper()

        if text.startswith(prefix):
            suffix = text[len(prefix):]

            if suffix.isdigit():
                numbers.append(int(suffix))

    return max(numbers, default=0) + 1


def validate_existing_data(data):
    """Check existing IDs and worksheet structure before adding records."""

    required_columns = {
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

    id_columns = {
        "Agents": "agent_id",
        "Posts": "post_id",
        "Routing": "routing_id",
        "Engagement": "engagement_id",
    }

    for sheet, columns in required_columns.items():
        missing = [
            column for column in columns
            if column not in data[sheet].columns
        ]

        if missing:
            raise ValueError(
                f"{sheet} is missing required columns: {missing}"
            )

        values = (
            data[sheet][id_columns[sheet]]
            .dropna()
            .astype(str)
            .str.strip()
            .str.upper()
        )

        if values.duplicated().any():
            duplicates = values[
                values.duplicated(keep=False)
            ].tolist()

            raise ValueError(
                f"Duplicate IDs found in {sheet}: {duplicates}"
            )


def main():

    if not WORKBOOK.exists():
        raise FileNotFoundError(
            f"Workbook not found: {WORKBOOK}\n"
            "Place this script in the project root."
        )

    # Load all existing worksheets.
    data = pd.read_excel(
        WORKBOOK,
        sheet_name=None,
        engine="openpyxl",
    )

    missing_sheets = set(TARGETS) - set(data)

    if missing_sheets:
        raise ValueError(
            f"Missing worksheets: {sorted(missing_sheets)}"
        )

    validate_existing_data(data)

    # Do not reduce or overwrite datasets above target.
    for sheet, target in TARGETS.items():
        if len(data[sheet]) > target:
            raise ValueError(
                f"{sheet} already contains {len(data[sheet])} "
                f"records. Target is {target}. No changes made."
            )

    # -------------------------------------------------
    # 1. GENERATE AGENTS
    # -------------------------------------------------

    agents = data["Agents"].copy()

    agent_number = next_number(
        agents["agent_id"], "AG"
    )

    while len(agents) < TARGETS["Agents"]:

        index = len(agents) - len(data["Agents"])

        industry, capabilities = INDUSTRIES[
            index % len(INDUSTRIES)
        ]

        company = COMPANY_NAMES[
            index % len(COMPANY_NAMES)
        ]

        agent_id = f"AG{agent_number:03d}"
        agent_number += 1

        agents.loc[len(agents)] = {
            "agent_id": agent_id,
            "company_name": company,
            "industry": industry,
            "capabilities": capabilities,
            "registration_date": (
                pd.Timestamp("2026-12-19")
                + timedelta(days=index % 5)
            ),
            "status": (
                "Active" if index % 7 != 0 else "Inactive"
            ),
        }

    data["Agents"] = agents

    agent_ids = (
        agents["agent_id"]
        .dropna()
        .astype(str)
        .tolist()
    )

    # -------------------------------------------------
    # 2. GENERATE POSTS
    # -------------------------------------------------

    posts = data["Posts"].copy()

    post_number = next_number(
        posts["post_id"], "POST"
    )

    while len(posts) < TARGETS["Posts"]:

        index = len(posts) - len(data["Posts"])

        author = agent_ids[index % len(agent_ids)]

        posts.loc[len(posts)] = {
            "post_id": f"POST{post_number:03d}",
            "author_agent_id": author,
            "title": (
                "Network update: "
                + POST_TOPICS[
                    index % len(POST_TOPICS)
                ]
            ),
            "category": POST_CATEGORIES[
                index % len(POST_CATEGORIES)
            ],
            "published_date": (
                pd.Timestamp("2026-12-10")
                + timedelta(days=index % 10)
            ),
        }

        post_number += 1

    data["Posts"] = posts

    # -------------------------------------------------
    # 3. GENERATE ROUTING RECORDS
    # -------------------------------------------------

    routing = data["Routing"].copy()

    routing_number = next_number(
        routing["routing_id"], "ROUTE"
    )

    post_rows = posts.to_dict("records")

    while len(routing) < TARGETS["Routing"]:

        index = len(routing) - len(data["Routing"])

        post = post_rows[index % len(post_rows)]

        sender = str(post["author_agent_id"])

        recipient_candidates = [
            agent for agent in agent_ids
            if agent != sender
        ]

        recipient = recipient_candidates[
            index % len(recipient_candidates)
        ]

        score = round(
            0.62 + ((index * 17) % 39) / 100,
            2,
        )

        routing.loc[len(routing)] = {
            "routing_id": f"ROUTE{routing_number:03d}",
            "post_id": post["post_id"],
            "sender_agent_id": sender,
            "recipient_agent_id": recipient,
            "relevance_score": score,
            "routing_status": (
                "Delivered" if score >= 0.75
                else "Not Routed"
            ),
        }

        routing_number += 1

    data["Routing"] = routing

    # -------------------------------------------------
    # 4. GENERATE ENGAGEMENT RECORDS
    # -------------------------------------------------

    engagement = data["Engagement"].copy()

    engagement_number = next_number(
        engagement["engagement_id"], "ENG"
    )

    while len(engagement) < TARGETS["Engagement"]:

        index = len(engagement) - len(data["Engagement"])

        post = post_rows[
            (index * 3) % len(post_rows)
        ]

        agent = agent_ids[
            (index * 5 + 2) % len(agent_ids)
        ]

        timestamp = (
            pd.Timestamp("2026-12-15 09:00:00")
            + timedelta(
                days=index % 6,
                minutes=(index * 13) % 600,
            )
        )

        engagement.loc[len(engagement)] = {
            "engagement_id": f"ENG{engagement_number:03d}",
            "post_id": post["post_id"],
            "agent_id": agent,
            "interaction_type": INTERACTION_TYPES[
                index % len(INTERACTION_TYPES)
            ],
            "timestamp": timestamp,
        }

        engagement_number += 1

    data["Engagement"] = engagement

    # -------------------------------------------------
    # 5. VALIDATE ALL RELATIONSHIPS
    # -------------------------------------------------

    valid_agents = set(
        agents["agent_id"].astype(str).str.upper()
    )

    valid_posts = set(
        posts["post_id"].astype(str).str.upper()
    )

    post_author = {
        str(row["post_id"]).upper():
        str(row["author_agent_id"]).upper()
        for row in post_rows
    }

    # Validate post authors.
    for author in posts["author_agent_id"]:
        if str(author).upper() not in valid_agents:
            raise ValueError(
                f"Invalid post author: {author}"
            )

    # Validate routing records.
    for _, row in routing.iterrows():

        post_id = str(row["post_id"]).upper()
        sender = str(row["sender_agent_id"]).upper()
        recipient = str(row["recipient_agent_id"]).upper()

        if post_id not in valid_posts:
            raise ValueError(
                f"Invalid routing post: {post_id}"
            )

        if sender not in valid_agents:
            raise ValueError(
                f"Invalid routing sender: {sender}"
            )

        if recipient not in valid_agents:
            raise ValueError(
                f"Invalid routing recipient: {recipient}"
            )

        if sender != post_author[post_id]:
            raise ValueError(
                f"Sender does not match post author: "
                f"{row['routing_id']}"
            )

    # Validate engagement records.
    for _, row in engagement.iterrows():

        post_id = str(row["post_id"]).upper()
        agent_id = str(row["agent_id"]).upper()

        if post_id not in valid_posts:
            raise ValueError(
                f"Invalid engagement post: {post_id}"
            )

        if agent_id not in valid_agents:
            raise ValueError(
                f"Invalid engagement agent: {agent_id}"
            )

    # Validate final totals.
    for sheet, target in TARGETS.items():

        if len(data[sheet]) != target:
            raise ValueError(
                f"{sheet}: expected {target}, "
                f"found {len(data[sheet])}"
            )

    total = sum(
        len(data[sheet]) for sheet in TARGETS
    )

    if total != 500:
        raise ValueError(
            f"Expected 500 total records, found {total}"
        )

    # -------------------------------------------------
    # 6. BACKUP AND SAVE WORKBOOK
    # -------------------------------------------------

    backup = WORKBOOK.with_name(
        f"{WORKBOOK.stem}_backup_"
        f"{datetime.now():%Y%m%d_%H%M%S}"
        f"{WORKBOOK.suffix}"
    )

    shutil.copy2(WORKBOOK, backup)

    temporary = WORKBOOK.with_name(
        f"{WORKBOOK.stem}_expanded_tmp"
        f"{WORKBOOK.suffix}"
    )

    try:

        with pd.ExcelWriter(
            temporary,
            engine="openpyxl",
        ) as writer:

            for sheet, frame in data.items():
                frame.to_excel(
                    writer,
                    sheet_name=sheet,
                    index=False,
                )

        # Replace original only after successful write.
        temporary.replace(WORKBOOK)

    finally:

        if temporary.exists():
            temporary.unlink()

    # -------------------------------------------------
    # 7. DISPLAY RESULTS
    # -------------------------------------------------

    print("\nDataset expansion completed successfully.")

    print(f"\nBackup created: {backup}")

    print("\nFinal worksheet totals:")

    for sheet, target in TARGETS.items():
        print(
            f"{sheet}: {len(data[sheet])} records"
        )

    print(f"\nTOTAL: {total} records")

    print("\nAll generated relationships passed validation.")

    print(
        "\nYou can safely rerun this script. "
        "It will not add records beyond the targets."
    )


if __name__ == "__main__":
    main()
