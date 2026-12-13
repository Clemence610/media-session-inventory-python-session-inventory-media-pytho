"""Runnable example: inventory a creator's sessions and sign out the others."""

import argparse
from collections.abc import Mapping

from infrai_sessions import SessionListRequest, SessionRevokeRequest, client_from_environment
from session_inventory import plan_sign_out_others


def main() -> None:
    parser = argparse.ArgumentParser(description="Keep one media session and revoke the others")
    parser.add_argument("user_id")
    parser.add_argument("current_session_id")
    args = parser.parse_args()
    client = client_from_environment()
    response = client.list_for_user(SessionListRequest(args.user_id))
    sessions = response.get("sessions", []) if isinstance(response, Mapping) else response
    plan = plan_sign_out_others(sessions or [], args.current_session_id)
    for session_id in plan.other_session_ids:
        client.revoke(SessionRevokeRequest(session_id))
    print({"kept": plan.current_session_id, "revoked": list(plan.other_session_ids)})


if __name__ == "__main__":
    main()
