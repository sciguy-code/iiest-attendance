import datetime
import math
from typing import Dict, List, Any
from academic_calendar import AcademicCalendar
from routine import Routine, SlotInfo

class SubjectStats:
    def __init__(self, subject: str):
        self.subject = subject
        self.conducted: int = 0
        self.attended: int = 0
        self.skipped: int = 0
        self.canceled: int = 0
        self.remaining: int = 0

    @property
    def total_semester_classes(self) -> int:
        return self.conducted + self.remaining

    @property
    def current_percentage(self) -> float:
        if self.conducted == 0:
            return 100.0
        return (self.attended / self.conducted) * 100.0

    @property
    def minimum_required_attendance(self) -> int:
        return math.ceil(self.total_semester_classes * 0.75)

    @property
    def max_allowed_bunks(self) -> int:
        return max(0, self.total_semester_classes - self.minimum_required_attendance)

    @property
    def remaining_bunks_allowed(self) -> int:
        return max(0, self.max_allowed_bunks - self.skipped)

    @property
    def max_possible_percentage(self) -> float:
        total = self.total_semester_classes
        if total == 0:
            return 100.0
        return ((self.attended + self.remaining) / total) * 100.0

    def can_skip_n_classes(self, n: int = 1) -> bool:
        new_skipped = self.skipped + n
        return new_skipped <= self.max_allowed_bunks

class AttendanceManager:
    def __init__(self, group: str = "HX", ref_date: datetime.date = None):
        self.group = group.upper()
        self.ref_date = ref_date or datetime.date.today()
        self.logs: Dict[str, str] = {}
        self.extra_classes: List[Dict[str, Any]] = []
        self.holiday_overrides: Dict[str, bool] = {}

    def get_slot_key(self, dt: datetime.date, slot_num: int, subject: str) -> str:
        return f"{dt.isoformat()}_{slot_num}_{subject}"

    def set_logs(self, logs: Dict[str, str]):
        self.logs = logs

    def set_extra_classes(self, extras: List[Dict[str, Any]]):
        self.extra_classes = extras

    def set_holiday_overrides(self, overrides: Dict[str, bool]):
        self.holiday_overrides = overrides

    def compute_stats(self) -> Dict[str, SubjectStats]:
        subjects = Routine.get_all_subjects()
        stats = {sub: SubjectStats(sub) for sub in subjects}

        curr = AcademicCalendar.SEMESTER_START
        while curr <= AcademicCalendar.SEMESTER_END:
            is_working, _ = AcademicCalendar.get_day_status(curr)
            date_key = curr.isoformat()
            if date_key in self.holiday_overrides and self.holiday_overrides[date_key]:
                is_working = True

            if is_working:
                slots = Routine.get_schedule_for_day(curr.weekday(), self.group)
                for slot in slots:
                    sub = slot.subject
                    key = self.get_slot_key(curr, slot.slot_number, sub)
                    status = self.logs.get(key, None)

                    if curr <= self.ref_date:
                        if status == "CANCELLED":
                            stats[sub].canceled += 1
                        elif status == "ATTENDED":
                            stats[sub].conducted += 1
                            stats[sub].attended += 1
                        elif status == "SKIPPED":
                            stats[sub].conducted += 1
                            stats[sub].skipped += 1
                        else:
                            stats[sub].conducted += 1
                            stats[sub].attended += 1
                    else:
                        if status == "CANCELLED":
                            stats[sub].canceled += 1
                        else:
                            stats[sub].remaining += 1

            curr += datetime.timedelta(days=1)

        for extra in self.extra_classes:
            sub = extra.get("subject")
            status = extra.get("status", "ATTENDED")
            dt_str = extra.get("date")
            if sub in stats:
                try:
                    ex_date = datetime.date.fromisoformat(dt_str)
                    if ex_date <= self.ref_date:
                        if status == "ATTENDED":
                            stats[sub].conducted += 1
                            stats[sub].attended += 1
                        elif status == "SKIPPED":
                            stats[sub].conducted += 1
                            stats[sub].skipped += 1
                    else:
                        stats[sub].remaining += 1
                except ValueError:
                    pass

        return stats
