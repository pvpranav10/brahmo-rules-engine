def inject_global_nodes(
    reachable_nodes: dict[str, dict], global_nodes: list[dict]
) -> dict[str, dict]:
    """Add Zone 2 nodes without replacing a node already reached by BFS."""
    combined = dict(reachable_nodes)
    for node in global_nodes:
        node_id = node["id"]
        if node_id not in combined:
            combined[node_id] = {
                **node,
                "distance_from_entry": None,
            }
    return combined