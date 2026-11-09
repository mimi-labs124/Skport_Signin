from __future__ import annotations

from dataclasses import dataclass

from skport_signin.statuses import ALREADY_DONE, READY_TO_SIGN, UNKNOWN

REASON_NO_CALENDAR = "no_calendar"
REASON_NOT_SIGNED_IN = "not_signed_in"


@dataclass
class AttendanceState:
    status: str
    day_number: int | None = None
    available_count: int = 0
    done_count: int = 0
    reason: str | None = None


def derive_attendance_state(payload: dict) -> AttendanceState:
    if not isinstance(payload, dict):
        return AttendanceState(status=UNKNOWN, reason=REASON_NO_CALENDAR)

    data = payload.get("data", {})
    if not isinstance(data, dict):
        return AttendanceState(status=UNKNOWN, reason=REASON_NO_CALENDAR)

    calendar = data.get("calendar", [])
    if not isinstance(calendar, list) or not calendar:
        return AttendanceState(status=UNKNOWN, reason=REASON_NO_CALENDAR)

    available_indexes = [
        index + 1
        for index, item in enumerate(calendar)
        if isinstance(item, dict) and item.get("available") and not item.get("done")
    ]
    done_count = sum(1 for item in calendar if isinstance(item, dict) and item.get("done"))
    if available_indexes:
        return AttendanceState(
            status=READY_TO_SIGN,
            day_number=available_indexes[0],
            available_count=len(available_indexes),
            done_count=done_count,
        )

    # A logged-out session still receives a full calendar with nothing available,
    # so "nothing to claim" alone is not proof that today's reward was claimed.
    # Endfield exposes `hasToday`; other sites need at least one claimed day.
    has_today = data.get("hasToday")
    if has_today is True or (has_today is None and done_count > 0):
        return AttendanceState(status=ALREADY_DONE, done_count=done_count)
    return AttendanceState(
        status=UNKNOWN,
        done_count=done_count,
        reason=REASON_NOT_SIGNED_IN,
    )
