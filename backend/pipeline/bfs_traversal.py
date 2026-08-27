from collections import deque


def traverse_upward(entry_point_id: str, hierarchy_levels: list[dict]) -> dict[str, int]:
    """Return each reachable hierarchy level and its shortest distance from entry."""
    levels_by_id = {level["id"]: level for level in hierarchy_levels}
    if entry_point_id not in levels_by_id:
        return {}

    distances = {entry_point_id: 0}
    queue = deque([entry_point_id])

    while queue:
        current_id = queue.popleft()
        for parent_id in levels_by_id[current_id].get("parent_ids") or []:
            if parent_id in levels_by_id and parent_id not in distances:
                distances[parent_id] = distances[current_id] + 1
                queue.append(parent_id)

    return distances


def collect_reachable_nodes(
    nodes: list[dict], level_distances: dict[str, int]
) -> dict[str, dict]:
    """Map reachable node IDs to nodes annotated with BFS distance."""
    reachable = {}
    for node in nodes:
        level_id = node.get("hierarchy_level_id")
        if level_id in level_distances:
            reachable[node["id"]] = {
                **node,
                "distance_from_entry": level_distances[level_id],
            }
    return reachable