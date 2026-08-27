from datetime import datetime, timezone


def _has_compliance_clearance(node: dict, clearance: set[str]) -> bool:
    tags = {str(tag).upper() for tag in node.get("compliance_tags") or []}
    return tags.issubset(clearance)


def _is_current(node: dict, now: datetime) -> bool:
    if node.get("status") in {"SUPERSEDED", "EXPIRED"}:
        return False

    valid_until = node.get("valid_until")
    if not valid_until:
        return True

    try:
        expiry = datetime.fromisoformat(str(valid_until).replace("Z", "+00:00"))
        if expiry.tzinfo is None:
            expiry = expiry.replace(tzinfo=timezone.utc)
        return expiry > now
    except ValueError:
        return False


def run_five_checks(
    nodes: dict[str, dict],
    user_org_id: str,
    compliance_clearance: list[str],
    permission_map: dict[int, dict[str, bool]],
    derivability_threshold: float = 0.7,
) -> dict[str, dict[str, dict]]:
    """Apply the five checks sequentially and return every stage."""
    stages = {"after_zone2": dict(nodes)}

    stages["after_check1_isolation"] = {
        node_id: node
        for node_id, node in stages["after_zone2"].items()
        if node.get("org_id") == user_org_id
    }

    clearance = {str(tag).upper() for tag in compliance_clearance}
    stages["after_check2_compliance"] = {
        node_id: node
        for node_id, node in stages["after_check1_isolation"].items()
        if _has_compliance_clearance(node, clearance)
    }

    stages["after_check3_permission"] = {
        node_id: node
        for node_id, node in stages["after_check2_compliance"].items()
        if permission_map.get(node.get("level_number"), {}).get("can_read", False)
    }

    now = datetime.now(timezone.utc)
    stages["after_check4_temporal"] = {
        node_id: node
        for node_id, node in stages["after_check3_permission"].items()
        if _is_current(node, now)
    }

    stages["after_check5_derivability"] = {
        node_id: node
        for node_id, node in stages["after_check4_temporal"].items()
        if float(node.get("derivability_score") or 0) < derivability_threshold
    }
    return stages