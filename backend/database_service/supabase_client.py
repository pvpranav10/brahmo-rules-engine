import os
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv(encoding="utf-16")
# Initialize the Supabase client
url: str = os.environ.get("SUPABASE_URL")
key: str = os.environ.get("SUPABASE_ANON_KEY") or os.environ.get("SUPABASE_PUBLISHABLE_KEY")
supabase: Client = create_client(url, key)

def get_user_data():
    response = supabase.table("users").select("*").execute()
    return response.data

def get_levels():
    response = supabase.table("hierarchy_levels").select("level_number").execute()
    return sorted({row["level_number"] for row in response.data if row.get("level_number")})


def get_hierarchy_levels() -> list[dict]:
    response = (
        supabase.table("hierarchy_levels")
        .select("id, level_number, department, parent_ids, zone")
        .execute()
    )
    return response.data


def get_nodes_for_hierarchy_levels(level_ids: list[str]) -> list[dict]:
    if not level_ids:
        return []

    response = (
        supabase.table("knowledge_nodes")
        .select("id, org_id, hierarchy_level_id, type, title, content, importance, zone, department, compliance_tags, derivability_score, status, valid_until")
        .in_("hierarchy_level_id", level_ids)
        .execute()
    )
    return response.data


def get_global_nodes() -> list[dict]:
    response = (
        supabase.table("knowledge_nodes")
        .select("id, org_id, hierarchy_level_id, type, title, content, importance, zone, department, compliance_tags, derivability_score, status, valid_until")
        .eq("zone", 2)
        .execute()
    )
    return response.data


def get_total_node_count() -> int:
    response = supabase.table("knowledge_nodes").select("id", count="exact").execute()
    return response.count or 0

def get_entry_level_on_dept(dept: str, ceiling: int) -> str | None:
    response = (
        supabase.table("hierarchy_levels")
        .select("id, level_number")
        # .eq("department", dept)
        .execute()
    )

    eligible_levels = [
        row for row in response.data
        if row.get("level_number", 0) >= ceiling
    ]

    if not eligible_levels:
        return None

    exact_level = next(
        (row for row in eligible_levels if row.get("level_number") == ceiling),
        None,
    )
    entry_level = exact_level or min(
        eligible_levels,
        key=lambda row: row.get("level_number", 0),
    )

    return entry_level.get("id")

