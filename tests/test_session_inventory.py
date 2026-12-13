from src.session_inventory import plan_sign_out_others


def test_keeps_current_session_and_selects_active_others():
    sessions = [
        {"session_id": "phone", "active": True},
        {"session_id": "laptop", "active": True},
        {"session_id": "old-tv", "active": False},
    ]
    plan = plan_sign_out_others(sessions, "phone")
    assert plan.other_session_ids == ("laptop",)
