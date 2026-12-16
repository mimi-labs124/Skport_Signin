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
    if not isinstance(payload, dict) or payload.get("code", 0) != 0:
        return AttendanceState(status=UNKNOWN, reason=REASON_NO_CALENDAR)

    data = payload.get("data", {})
    if not isinstance(data, dict):
        return AttendanceState(status=UNKNOWN, reason=REASON_NO_CALENDAR)

    calendar = data.get("calendar", [])
    if not isinstance(calendar, list) or not calendar:
        return AttendanceState(status=UNKNOWN, reason=REASON_NO_CALENDAR)

    if any(
        not isinstance(item, dict)
        or any(type(item.get(key, False)) is not bool for key in ("done", "available"))
        for item in calendar
    ) or ("hasToday" in data and type(data["hasToday"]) is not bool):
        return AttendanceState(status=UNKNOWN, reason=REASON_NO_CALENDAR)

    available_indexes = [
        index + 1
        for index, item in enumerate(calendar)
        if item.get("available") and not item.get("done")
    ]
    done_count = sum(1 for item in calendar if item.get("done"))
    if data.get("hasToday") is True:
        return AttendanceState(status=ALREADY_DONE, done_count=done_count)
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
    if "hasToday" not in data and done_count > 0:
        return AttendanceState(status=ALREADY_DONE, done_count=done_count)
    return AttendanceState(
        status=UNKNOWN,
        done_count=done_count,
        reason=REASON_NOT_SIGNED_IN,
    )
