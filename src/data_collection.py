
from datetime import datetime

from src.excel_manager import add_record, get_records


def normalize_id(value):
    """Normalize IDs for consistent, case-insensitive comparisons."""
    return str(value).strip().upper()


def get_text(prompt):
    """Collect a non-empty text value."""
    while True:
        value = input(prompt).strip()

        if value:
            return value

        print("This field cannot be empty. Try again.")


def get_unique_id(prompt, sheet_name, id_column):
    """Collect an ID that is unique, ignoring letter case."""
    while True:
        record_id = get_text(prompt)
        existing = get_records(sheet_name)

        existing_ids = {
            normalize_id(value)
            for value in existing[id_column].dropna()
        }

        if normalize_id(record_id) in existing_ids:
            print("This ID already exists. Enter a different ID.")
        else:
            return normalize_id(record_id)


def get_existing_id(prompt, valid_ids, error_message):
    """Collect an ID that exists in a supplied set."""
    while True:
        record_id = get_text(prompt)
        
        if normalize_id(record_id) in valid_ids:
            return normalize_id(record_id)

        print(error_message)


def get_date(prompt):
    """Collect a valid date in YYYY-MM-DD format."""
    while True:
        value = get_text(prompt)

        try:
            datetime.strptime(value, "%Y-%m-%d")
            return value
        except ValueError:
            print("Invalid date. Use YYYY-MM-DD.")


def get_timestamp(prompt):
    """Collect a valid timestamp in YYYY-MM-DD HH:MM format."""
    while True:
        value = get_text(prompt)

        try:
            datetime.strptime(value, "%Y-%m-%d %H:%M")
            return value
        except ValueError:
            print("Invalid timestamp. Use YYYY-MM-DD HH:MM.")


def confirm_save():
    """Ask the user to confirm before saving."""
    while True:
        answer = get_text("Save this record? (y/n): ").lower()

        if answer in {"y", "yes"}:
            return True

        if answer in {"n", "no"}:
            return False

        print("Enter y or n.")


def get_agent_ids():
    """Return existing agent IDs in normalized form."""
    agents = get_records("Agents")

    return {
        normalize_id(value)
        for value in agents["agent_id"].dropna()
    }


def get_post_ids():
    """Return existing post IDs in normalized form."""
    posts = get_records("Posts")

    return {
        normalize_id(value)
        for value in posts["post_id"].dropna()
    }


def add_agent():
    print("\n--- ADD NEW AGENT ---")

    agent_id = get_unique_id("Agent ID: ", "Agents", "agent_id")

    company = get_text("Company name: ")
    industry = get_text("Industry: ")
    capabilities = get_text("Capabilities: ")
    registration_date = get_date(
        "Registration date (YYYY-MM-DD): "
    )

    while True:
        status = get_text(
            "Status (Active/Inactive): "
        ).capitalize()

        if status in {"Active", "Inactive"}:
            break

        print("Enter Active or Inactive.")

    record = {
        "agent_id": agent_id,
        "company_name": company,
        "industry": industry,
        "capabilities": capabilities,
        "registration_date": registration_date,
        "status": status,
    }

    if not confirm_save():
        print("Agent creation cancelled.")
        return

    add_record("Agents", record)
    print("Agent saved successfully!")


def add_post():
    print("\n--- ADD NEW POST ---")

    post_id = get_unique_id("Post ID: ", "Posts", "post_id")

    author_id = get_existing_id(
        "Author agent ID: ",
        get_agent_ids(),
        "Agent ID does not exist. Try again.",
    )

    title = get_text("Post title: ")
    category = get_text("Category: ")
    published_date = get_date(
        "Published date (YYYY-MM-DD): "
    )

    record = {
        "post_id": post_id,
        "author_agent_id": author_id,
        "title": title,
        "category": category,
        "published_date": published_date,
    }

    if not confirm_save():
        print("Post creation cancelled.")
        return

    add_record("Posts", record)
    print("Post saved successfully!")


def add_routing():
    print("\n--- ADD ROUTING RECORD ---")

    routing_id = get_unique_id(
        "Routing ID: ", "Routing", "routing_id"
    )

    post_id = get_existing_id(
        "Post ID: ",
        get_post_ids(),
        "Post ID does not exist. Try again.",
    )

    posts = get_records("Posts")

    matching_posts = posts[
        posts["post_id"].apply(normalize_id) == post_id
    ]

    post_author = normalize_id(
        matching_posts.iloc[0]["author_agent_id"]
    )

    agent_ids = get_agent_ids()

    while True:
        sender_id = get_existing_id(
            "Sender agent ID: ",
            agent_ids,
            "Sender agent does not exist. Try again.",
        )

        if sender_id == post_author:
            break

        print("Sender must be the author of this post.")

    while True:
        recipient_id = get_existing_id(
            "Recipient agent ID: ",
            agent_ids,
            "Recipient agent does not exist. Try again.",
        )

        if recipient_id != sender_id:
            break

        print("Sender and recipient must be different.")

    while True:
        try:
            score = float(
                get_text("Relevance score (0 to 1): ")
            )

            if 0 <= score <= 1:
                break

            print("Score must be between 0 and 1.")

        except ValueError:
            print("Enter a valid numeric score.")

    while True:
        status = get_text(
            "Routing status (Delivered/Not Routed): "
        ).title()

        if status in {"Delivered", "Not Routed"}:
            break

        print("Enter Delivered or Not Routed.")

    record = {
        "routing_id": routing_id,
        "post_id": post_id,
        "sender_agent_id": sender_id,
        "recipient_agent_id": recipient_id,
        "relevance_score": score,
        "routing_status": status,
    }

    if not confirm_save():
        print("Routing creation cancelled.")
        return

    add_record("Routing", record)
    print("Routing record saved successfully!")


def add_engagement():
    print("\n--- ADD ENGAGEMENT RECORD ---")

    engagement_id = get_unique_id(
        "Engagement ID: ",
        "Engagement",
        "engagement_id",
    )

    post_id = get_existing_id(
        "Post ID: ",
        get_post_ids(),
        "Post ID does not exist. Try again.",
    )

    agent_id = get_existing_id(
        "Agent ID: ",
        get_agent_ids(),
        "Agent ID does not exist. Try again.",
    )

    allowed_types = {
        "Comment",
        "Like",
        "Share",
        "Bookmark",
    }

    while True:
        interaction = get_text(
            "Interaction type (Comment/Like/Share/Bookmark): "
        ).capitalize()

        if interaction in allowed_types:
            break

        print("Invalid interaction type.")

    timestamp = get_timestamp(
        "Timestamp (YYYY-MM-DD HH:MM): "
    )

    record = {
        "engagement_id": engagement_id,
        "post_id": post_id,
        "agent_id": agent_id,
        "interaction_type": interaction,
        "timestamp": timestamp,
    }

    if not confirm_save():
        print("Engagement creation cancelled.")
        return

    add_record("Engagement", record)
    print("Engagement record saved successfully!")


def view_records():
    print("\n--- VIEW RECORDS ---")

    sheets = [
        "Agents",
        "Posts",
        "Routing",
        "Engagement",
    ]

    for sheet_name in sheets:
        print(f"\n{sheet_name.upper()}")
        print("-" * 50)

        records = get_records(sheet_name)

        if records.empty:
            print("No records found.")
        else:
            print(records.to_string(index=False))
