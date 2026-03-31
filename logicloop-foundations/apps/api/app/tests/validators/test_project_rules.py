from app.validators.project_rules import validate_project_submission


def test_rule_based_project_validation_passes():
    config = {
        "required_fields": ["checklist", "short_answer"],
        "rules": [
            {"key": "defined_inputs", "path": "checklist.defined_inputs", "operator": "equals", "value": True, "message": "Inputs must be defined."},
            {"key": "short_answer_length", "path": "short_answer", "operator": "min_length", "value": 10, "message": "Too short."},
        ],
    }
    payload = {"checklist": {"defined_inputs": True}, "short_answer": "Long enough answer"}
    passed, feedback = validate_project_submission(config, payload)
    assert passed is True
    assert len(feedback["checks"]) == 2
