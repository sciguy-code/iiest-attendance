import unittest
import datetime
from academic_calendar import AcademicCalendar
from routine import Routine
from attendance_manager import AttendanceManager
from planner import AttendancePlanner
from storage import StorageManager

class TestAttendanceTracker(unittest.TestCase):
    def test_academic_calendar(self):
        is_working, reason = AcademicCalendar.get_day_status(datetime.date(2026, 7, 20))
        self.assertTrue(is_working)
        self.assertEqual(reason, "Working Day")

        is_working, reason = AcademicCalendar.get_day_status(datetime.date(2026, 7, 27))
        self.assertFalse(is_working)
        self.assertEqual(reason, "Muharram")

        is_working, reason = AcademicCalendar.get_day_status(datetime.date(2026, 8, 15))
        self.assertFalse(is_working)
        self.assertEqual(reason, "Independence Day")

        is_working, reason = AcademicCalendar.get_day_status(datetime.date(2026, 10, 20))
        self.assertFalse(is_working)
        self.assertEqual(reason, "Puja Vacation / Semester Break")

    def test_routine(self):
        slots_hx_mon = Routine.get_schedule_for_day(0, "HX")
        self.assertTrue(len(slots_hx_mon) > 0)
        subjects_hx_mon = [s.subject for s in slots_hx_mon]
        self.assertIn("Signals and Systems", subjects_hx_mon)

        slots_hy_tue = Routine.get_schedule_for_day(1, "HY")
        subjects_hy_tue = [s.subject for s in slots_hy_tue]
        self.assertIn("Data Structure Lab", subjects_hy_tue)

    def test_attendance_calculations(self):
        manager = AttendanceManager(group="HX", ref_date=datetime.date(2026, 8, 1))
        stats = manager.compute_stats()
        self.assertIn("Mathematics", stats)
        math_stat = stats["Mathematics"]
        self.assertGreater(math_stat.total_semester_classes, 0)
        self.assertEqual(math_stat.minimum_required_attendance, int(0.75 * math_stat.total_semester_classes + 0.999))
        self.assertEqual(math_stat.max_allowed_bunks, math_stat.total_semester_classes - math_stat.minimum_required_attendance)

    def test_planner_simulation(self):
        manager = AttendanceManager(group="HX", ref_date=datetime.date(2026, 8, 1))
        planner = AttendancePlanner(manager)
        roadmap = planner.generate_roadmap()
        self.assertTrue(len(roadmap) > 0)

        sim_res = planner.simulate_skip_plan([datetime.date(2026, 8, 3)])
        self.assertIn("Mathematics", sim_res)

    def test_storage(self):
        storage = StorageManager("test_temp_storage.json")
        data = {"group": "HY", "logs": {"key1": "ATTENDED"}, "extra_classes": []}
        saved = storage.save_data(data)
        self.assertTrue(saved)

        loaded = storage.load_data()
        self.assertEqual(loaded["group"], "HY")
        self.assertEqual(loaded["logs"]["key1"], "ATTENDED")

        import os
        if os.path.exists("test_temp_storage.json"):
            os.remove("test_temp_storage.json")

if __name__ == "__main__":
    unittest.main()
