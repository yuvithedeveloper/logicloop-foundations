import re

from app.core.exceptions import api_error


def _dig(payload: dict, path: str):
    value = payload
    for part in path.split("."):
        if isinstance(value, dict) and part in value:
            value = value[part]
        else:
            return None
    return value


def validate_project_submission(validation_config: dict, payload: dict) -> tuple[bool, dict]:
    for field in validation_config.get("required_fields", []):
        if field not in payload:
            raise api_error(400, "INVALID_SUBMISSION_PAYLOAD", f"{field} is required.")
    checks = []
    passed = True
    for rule in validation_config.get("rules", []):
        value = _dig(payload, rule["path"])
        operator = rule["operator"]
        expected = rule.get("value")
        result = False
        if operator == "equals":
            result = value == expected
        elif operator == "min_length":
            result = isinstance(value, str) and len(value) >= expected
        elif operator == "regex":
            result = isinstance(value, str) and bool(re.search(expected, value))
        elif operator == "is_url":
            result = isinstance(value, str) and value.startswith(("http://", "https://"))
        elif operator == "exists":
            result = value is not None
        else:
            raise api_error(400, "INVALID_VALIDATION_RULE", f"Unsupported operator: {operator}")
        checks.append({"key": rule["key"], "passed": result, "message": rule["message"]})
        passed = passed and result
    return passed, {"summary": "Passed validation." if passed else "One or more checks failed.", "checks": checks}
