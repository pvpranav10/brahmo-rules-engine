from models.candidate_set import Input

def compile_permissions(user: Input, levels: list[int]) -> dict[int, dict[str, bool]]:
    role = user.role.upper()
    ceiling = user.ceiling_level

    if role == "ADMIN":
        return {
            level: {"can_read": True, "can_write": True}
            for level in levels
        }

    if role == "HOD":
        return {
            level: {
                "can_read": True,
                "can_write": level >= ceiling,
            }
            for level in levels
        }

    if role == "EDITOR":
        write_ceiling = user.write_ceiling
        return {
            level: {
                "can_read": level >= ceiling,
                "can_write": level >= write_ceiling,
            }
            for level in levels
        }

    if role == "VIEWER":
        return {
            level: {
                "can_read": level >= ceiling,
                "can_write": False,
            }
            for level in levels
        }

    raise ValueError(f"Unsupported role: {role}")