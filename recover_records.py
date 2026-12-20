
import pandas as pd

source = "data/agent_network_100_records_30_agents.xlsx"
destination = "data/agent_network.xlsx"

# Read the source records
source_agents = pd.read_excel(source, sheet_name="Agents")
source_posts = pd.read_excel(source, sheet_name="Posts")

# Read the original workbook
agents = pd.read_excel(destination, sheet_name="Agents")
posts = pd.read_excel(destination, sheet_name="Posts")

# Select only the genuine new records
new_agents = source_agents[
    source_agents["agent_id"] == "AG031"
]

new_posts = source_posts[
    source_posts["post_id"] == "P0T01"
]

# Safety checks
if len(new_agents) != 1:
    raise ValueError("Expected exactly one AG031 record.")

if len(new_posts) != 1:
    raise ValueError("Expected exactly one P0T01 record.")

if "AG031" in agents["agent_id"].astype(str).values:
    raise ValueError("AG031 already exists in the original workbook.")

if "P0T01" in posts["post_id"].astype(str).values:
    raise ValueError("P0T01 already exists in the original workbook.")

if new_posts.iloc[0]["author_agent_id"] != "AG031":
    raise ValueError("Post author reference does not match AG031.")

# Append records
updated_agents = pd.concat(
    [agents, new_agents],
    ignore_index=True,
)

updated_posts = pd.concat(
    [posts, new_posts],
    ignore_index=True,
)

# Update only the two affected worksheets
with pd.ExcelWriter(
    destination,
    engine="openpyxl",
    mode="a",
    if_sheet_exists="replace",
) as writer:
    updated_agents.to_excel(
        writer,
        sheet_name="Agents",
        index=False,
    )

    updated_posts.to_excel(
        writer,
        sheet_name="Posts",
        index=False,
    )

print("Recovery completed successfully!")
print("Recovered agent: AG031")
print("Recovered post: P0T01")
print("Test records were not copied.")
