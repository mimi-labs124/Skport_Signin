import unittest

from skport_signin.attendance_state import derive_attendance_state


class AttendanceStateTests(unittest.TestCase):
    def test_ready_to_sign_when_calendar_has_available_reward(self) -> None:
        payload = {
            "code": 0,
            "data": {
                "calendar": [
                    {"available": False, "done": True},
                    {"available": True, "done": False},
                    {"available": False, "done": False},
                ]
            },
        }

        result = derive_attendance_state(payload)

        self.assertEqual(result.status, "READY_TO_SIGN")
        self.assertEqual(result.day_number, 2)

    def test_already_done_when_no_available_reward_exists(self) -> None:
        payload = {
            "code": 0,
            "data": {
                "calendar": [
                    {"available": False, "done": True},
                    {"available": False, "done": True},
                    {"available": False, "done": False},
                ]
            },
        }

        result = derive_attendance_state(payload)

        self.assertEqual(result.status, "ALREADY_DONE")
        self.assertIsNone(result.day_number)

    def test_unknown_when_calendar_is_missing(self) -> None:
        payload = {"code": 0, "data": {"records": []}}

        result = derive_attendance_state(payload)

        self.assertEqual(result.status, "UNKNOWN")

    def test_unknown_when_payload_root_is_not_object(self) -> None:
        result = derive_attendance_state([])

        self.assertEqual(result.status, "UNKNOWN")

    def test_logged_out_endfield_calendar_is_not_already_done(self) -> None:
        # Shape observed from a logged-out browser: full calendar, nothing
        # available, nothing done, and hasToday=false.
        payload = {
            "code": 0,
            "data": {
                "calendar": [{"available": False, "done": False} for _ in range(30)],
                "hasToday": False,
            },
        }

        result = derive_attendance_state(payload)

        self.assertEqual(result.status, "UNKNOWN")
        self.assertEqual(result.reason, "not_signed_in")

    def test_endfield_has_today_true_is_already_done(self) -> None:
        calendar = [{"available": False, "done": index < 9} for index in range(30)]
        payload = {"code": 0, "data": {"calendar": calendar, "hasToday": True}}

        result = derive_attendance_state(payload)

        self.assertEqual(result.status, "ALREADY_DONE")
        self.assertEqual(result.done_count, 9)

    def test_has_today_false_overrides_done_count(self) -> None:
        calendar = [{"available": False, "done": index < 9} for index in range(30)]
        payload = {"code": 0, "data": {"calendar": calendar, "hasToday": False}}

        result = derive_attendance_state(payload)

        self.assertEqual(result.status, "UNKNOWN")
        self.assertEqual(result.reason, "not_signed_in")

    def test_calendar_without_has_today_and_no_done_days_is_unknown(self) -> None:
        payload = {
            "code": 0,
            "data": {"calendar": [{"available": False, "done": False} for _ in range(30)]},
        }

        result = derive_attendance_state(payload)

        self.assertEqual(result.status, "UNKNOWN")
        self.assertEqual(result.reason, "not_signed_in")

    def test_unknown_when_data_is_not_object(self) -> None:
        result = derive_attendance_state({"data": []})

        self.assertEqual(result.status, "UNKNOWN")


if __name__ == "__main__":
    unittest.main()


