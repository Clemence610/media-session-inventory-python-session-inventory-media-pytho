"""Session inventory decision and the small set of media-domain models it serves."""

from dataclasses import dataclass
from typing import Any, Mapping, Sequence


@dataclass(frozen=True)
class AssetIngestion:
    asset_id: str
    source_name: str


@dataclass(frozen=True)
class ProcessingJob:
    job_id: str
    asset_id: str
    state: str


@dataclass(frozen=True)
class CreatorDelivery:
    creator_id: str
    job_id: str
    destination: str


@dataclass(frozen=True)
class SessionSignOutPlan:
    current_session_id: str
    other_session_ids: tuple[str, ...]


def plan_sign_out_others(
    sessions: Sequence[Mapping[str, Any]], current_session_id: str
) -> SessionSignOutPlan:
    """Keep the named session and select every other session for revocation."""
    other_ids = tuple(
        str(session["session_id"])
        for session in sessions
        if str(session.get("session_id")) != current_session_id
        and bool(session.get("active", True))
    )
    return SessionSignOutPlan(current_session_id, other_ids)
