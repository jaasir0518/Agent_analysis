"""
Expand data/agent_network.xlsx to the target record counts.

Safe to rerun: the script only adds records until each worksheet reaches
its target total. Existing rows are preserved. A timestamped backup is
created before any workbook changes.
"""

from datetime import datetime, timedelta
from pathlib import Path
import shutil

import pandas as pd


PROJECT_ROOT = Path(__file__).resolve().parent
WORKBOOK = PROJECT_ROOT / "data" / "agent_network.xlsx"

TARGETS = {
    "Agents": 60,
    "Posts": 75,
    "Routing": 150,
    "Engagement": 100,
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
    "Northstar Digital", "BrightPath Systems", "CloudHarbor", "NexaWorks",
    "BluePeak Technologies", "Vertex Mobility", "UrbanBasket", "FinBridge",
    "CareSpring Digital", "LearnLoop", "RoutePilot", "ConnectSphere",
    "NovaCart", "PulseGrid", "EverTrail", "SwiftDesk", "DataCrest",
    "OrbitAssist", "GreenLane Tech", "SilverOak Systems", "MetroLink AI",
    "CoreWave", "Skyward Solutions", "PrimeNest", "Aster Technologies",
    "Redwood Digital", "Zenith Support",
]

POST_CATEGORIES = [
    "Operations", "Security", "Service Update", "Customer Support",
    "Product Update", "Technology", "Delivery", "Payments",
    "Automation", "Business Update",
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
    numbers = []
    for value in values:
        text = str(value).strip().upper()
        if text.startswith(prefix):
            suffix = text[len(prefix):]
            if suffix.isdigit():
                numbers.append(int(suffix))
    return max(numbers, default=0) + 1


def main():
    if not WORKBOOK.exists():
        raise FileNotFoundError(
            f"Workbook not found: {WORKBOOK}\n"
            "Place this script in the project root beside the data folder."
        )

    data = pd.read_excel(WORKBOOK, sheet_name=None, engine="openpyxl")
    required_sheets = set(TARGETS)
    if not required_sheets.issubset(data):
        raise ValueError(
            f"Workbook is missing worksheets: {sorted(required_sheets - set(data))}"
        )

    required_columns = {
        "Agents": ["agent_id", "company_name", "industry", "capabilities",
                   "registration_date", "status"],
        "Posts": ["post_id", "author_agent_id", "title", "category", "published_date"],
        "Routing": ["routing_id", "post_id", "sender_agent_id",
                    "recipient_agent_id", "relevance_score", "routing_status"],
        "Engagement": ["engagement_id", "post_id", "agent_id",
                       "interaction_type", "timestamp"],
    }
    for sheet, columns in required_columns.items():
        missing = [column for column in columns if column not in data[sheet].columns]
        if missing:
            raise ValueError(f"{sheet} is missing required columns: {missing}")

    # Validate existing primary IDs before adding anything.
    id_columns = {
        "Agents": "agent_id",
        "Posts": "post_id",
        "Routing": "routing_id",
        "Engagement": "engagement_id",
    }
    for sheet, column in id_columns.items():
        values = data[sheet][column].dropna().astype(str).str.strip().str.upper()
        if values.duplicated().any():
            duplicates = values[values.duplicated(keep=False)].tolist()
            raise ValueError(f"Existing duplicate IDs in {sheet}.{column}: {duplicates}")

    # Avoid creating records that would exceed the requested totals.
    for sheet, target in TARGETS.items():
        if len(data[sheet]) > target:
            raise ValueError(
                f"{sheet} already has {len(data[sheet])} records, above target {target}. "
                "No changes were made."
            )

    # Generate agents first so all later records can reference them.
    agents = data["Agents"].copy()
    agent_number = next_number(agents["agent_id"], "AG")
    while len(agents) < TARGETS["Agents"]:
        index = len(agents) - (len(data["Agents"]))
        industry, capabilities = INDUSTRIES[index % len(INDUSTRIES)]
        company = COMPANY_NAMES[index % len(COMPANY_NAMES)]
        agent_id = f"AG{agent_number:03d}"
        agent_number += 1
        agents.loc[len(agents)] = {
            "agent_id": agent_id,
            "company_name": company,
            "industry": industry,
            "capabilities": capabilities,
            "registration_date": pd.Timestamp("2026-12-19") + timedelta(days=index % 5),
            "status": "Active" if index % 7 != 0 else "Inactive",
        }
    data["Agents"] = agents

    # Generate posts with valid authors.
    posts = data["Posts"].copy()
    post_number = next_number(posts["post_id"], "POST")
    agent_ids = agents["agent_id"].dropna().astype(str).tolist()
    while len(posts) < TARGETS["Posts"]:
        index = len(posts) - len(data["Posts"])
        author = agent_ids[index % len(agent_ids)]
        posts.loc[len(posts)] = {
            "post_id": f"POST{post_number:03d}",
            "author_agent_id": author,
            "title": f"Network update: {POST_TOPICS[index % len(POST_TOPICS)]}",
            "category": POST_CATEGORIES[index % len(POST_CATEGORIES)],
            "published_date": pd.Timestamp("2026-12-10") + timedelta(days=index % 10),
        }
        post_number += 1
    data["Posts"] = posts

    # Generate routing records; sender always equals the referenced post author.
    routing = data["Routing"].copy()
    routing_number = next_number(routing["routing_id"], "ROUTE")
    post_rows = posts.to_dict("records")
    while len(routing) < TARGETS["Routing"]:
        index = len(routing) - len(data["Routing"])
        post = post_rows[index % len(post_rows)]
        sender = str(post["author_agent_id"])
        recipient_candidates = [agent for agent in agent_ids if agent != sender]
        recipient = recipient_candidates[index % len(recipient_candidates)]
        score = round(0.62 + ((index * 17) % 39) / 100, 2)
        routing.loc[len(routing)] = {
            "routing_id": f"ROUTE{routing_number:03d}",
            "post_id": post["post_id"],
            "sender_agent_id": sender,
            "recipient_agent_id": recipient,
            "relevance_score": score,
            "routing_status": "Delivered" if score >= 0.75 else "Not Routed",
        }
        routing_number += 1
    data["Routing"] = routing

    # Generate engagement records with valid post and agent references.
    engagement = data["Engagement"].copy()
    engagement_number = next_number(engagement["engagement_id"], "ENG")
    while len(engagement) < TARGETS["Engagement"]:
        index = len(engagement) - len(data["Engagement"])
        post = post_rows[(index * 3) % len(post_rows)]
        agent = agent_ids[(index * 5 + 2) % len(agent_ids)]
        timestamp = pd.Timestamp("2026-12-15 09:00:00") + timedelta(
            days=index % 6, minutes=(index * 13) % 600
        )
        engagement.loc[len(engagement)] = {
            "engagement_id": f"ENG{engagement_number:03d}",
            "post_id": post["post_id"],
            "agent_id": agent,
            "interaction_type": INTERACTION_TYPES[index % len(INTERACTION_TYPES)],
            "timestamp": timestamp,
        }
        engagement_number += 1
    data["Engagement"] = engagement

    # Final integrity checks before touching the original workbook.
    valid_agents = set(agents["agent_id"].astype(str).str.upper())
    valid_posts = set(posts["post_id"].astype(str).str.upper())
    post_author = {
        str(row["post_id"]).upper(): str(row["author_agent_id"]).upper()
        for row in post_rows
    }

    if not set(posts["author_agent_id"].astype(str).str.upper()).issubset(valid_agents):
        raise ValueError("Generated posts contain an invalid author reference.")
    if not set(routing["post_id"].astype(str).str.upper()).issubset(valid_posts):
        raise ValueError("Generated routing contains an invalid post reference.")
    if not set(routing["sender_agent_id"].astype(str).str.upper()).issubset(valid_agents):
        raise ValueError("Generated routing contains an invalid sender reference.")
    if not set(routing["recipient_agent_id"].astype(str).str.upper()).issubset(valid_agents):
        raise ValueError("Generated routing contains an invalid recipient reference.")
    if not set(engagement["post_id"].astype(str).str.upper()).issubset(valid_posts):
        raise ValueError("Generated engagement contains an invalid post reference.")
    if not set(engagement["agent_id"].astype(str).str.upper()).issubset(valid_agents):
        raise ValueError("Generated engagement contains an invalid agent reference.")

    for _, row in routing.iterrows():
        expected_sender = post_author[str(row["post_id"]).upper()]
        if str(row["sender_agent_id"]).upper() != expected_sender:
            raise ValueError(
                f"Routing sender mismatch for {row['routing_id']}."
            )

    for sheet, target in TARGETS.items():
        if len(data[sheet]) != target:
            raise ValueError(f"{sheet} total is {len(data[sheet])}, expected {target}.")

    backup = WORKBOOK.with_name(
        f"{WORKBOOK.stem}_backup_{datetime.now():%Y%m%d_%H%M%S}{WORKBOOK.suffix}"
    )
    shutil.copy2(WORKBOOK, backup)

    # Write to a temporary workbook first, then replace the original.
    temporary = WORKBOOK.with_name(f"{WORKBOOK.stem}_expanded_tmp{WORKBOOK.suffix}")
    with pd.ExcelWriter(temporary, engine="openpyxl") as writer:
        for sheet, frame in data.items():
            frame.to_excel(writer, sheet_name=sheet, index=False)
    temporary.replace(WORKBOOK)

    print("Dataset expansion completed successfully.")
    print(f"Backup created: {backup}")
    print("\nFinal worksheet totals:")
    for sheet, target in TARGETS.items():
        print(f"{sheet}: {len(data[sheet])} records")
    print(f"TOTAL: {sum(len(data[sheet]) for sheet in TARGETS)} records")
    print("\nYou can safely rerun this script; it will not add beyond the targets.")


if __name__ == "__main__":
    main()
