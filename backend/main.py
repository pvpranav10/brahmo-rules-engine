from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from models.candidate_set import Input
from database_service.supabase_client import (
    get_global_nodes,
    get_hierarchy_levels,
    get_nodes_for_hierarchy_levels,
    get_total_node_count,
    get_levels,
    get_user_data,
)
from pipeline.permission_compiler import compile_permissions
from pipeline.entry_point_resolver import get_entry_point_for_user
from pipeline.bfs_traversal import collect_reachable_nodes, traverse_upward
from pipeline.zone2_injector import inject_global_nodes
from pipeline.five_check_filter import run_five_checks

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["GET", "POST"],
    allow_headers=["Content-Type"],
)

@app.get("/users")
def return_users():
    return get_user_data()

@app.post("/candidateSet")
def return_candidate_set(input:Input):
    levels = get_levels()
    h_level_map = compile_permissions(input,levels)
    entry_point = get_entry_point_for_user(input)
    if entry_point is None:
        return {
            "entry_point": None,
            "reachable_nodes": [],
            "after_zone2": [],
            "funnel": {"total_nodes": get_total_node_count(), "after_bfs": 0, "after_zone2": 0},
        }

    hierarchy_levels = get_hierarchy_levels()
    distances = traverse_upward(entry_point, hierarchy_levels)
    reachable_nodes = collect_reachable_nodes(
        get_nodes_for_hierarchy_levels(list(distances)), distances
    )
    combined_nodes = inject_global_nodes(reachable_nodes, get_global_nodes())
    level_numbers = {
        level["id"]: level.get("level_number")
        for level in hierarchy_levels
    }
    combined_nodes = {
        node_id: {
            **node,
            "level_number": level_numbers.get(node.get("hierarchy_level_id")),
        }
        for node_id, node in combined_nodes.items()
    }

    check_stages = run_five_checks(
        combined_nodes,
        input.org_id,
        input.compliance_clearing,
        h_level_map,
    )

    return {
        "user": input.model_dump(),
        "entry_point": entry_point,
        "permission_map": h_level_map,
        "reachable_hierarchy_levels": distances,
        "reachable_nodes": list(reachable_nodes.values()),
        "after_zone2": list(combined_nodes.values()),
        "after_check1_isolation": list(check_stages["after_check1_isolation"].values()),
        "after_check2_compliance": list(check_stages["after_check2_compliance"].values()),
        "after_check3_permission": list(check_stages["after_check3_permission"].values()),
        "after_check4_temporal": list(check_stages["after_check4_temporal"].values()),
        "candidate_set": list(check_stages["after_check5_derivability"].values()),
        "funnel": {
            "total_nodes": get_total_node_count(),
            "after_bfs": len(reachable_nodes),
            "after_zone2": len(combined_nodes),
            "after_check1_isolation": len(check_stages["after_check1_isolation"]),
            "after_check2_compliance": len(check_stages["after_check2_compliance"]),
            "after_check3_permission": len(check_stages["after_check3_permission"]),
            "after_check4_temporal": len(check_stages["after_check4_temporal"]),
            "after_check5_derivability": len(check_stages["after_check5_derivability"]),
        },
    }
if __name__=="__main__":
    return_candidate_set(input=Input(dept="admin",ceiling_level=1,role="ADMIN",write_ceiling=1,compliance_clearing=["MNPI","PHI","CONFIDENTIAL"]))