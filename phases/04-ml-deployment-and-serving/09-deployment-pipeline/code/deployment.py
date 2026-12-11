def deployment_status(current_version: str, target_version: str, is_healthy: bool) -> str:
    if current_version == target_version:
        return "SUCCESS"
    if not is_healthy:
        return "ROLLBACK"
    return "IN_PROGRESS"
