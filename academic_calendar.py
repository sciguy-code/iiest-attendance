import datetime
from typing import Tuple, List, Dict

class AcademicCalendar:
    SEMESTER_START = datetime.date(2026, 7, 20)
    SEMESTER_END = datetime.date(2026, 11, 13)

    HOLIDAYS: Dict[datetime.date, str] = {
        datetime.date(2026, 7, 27): "Muharram",
        datetime.date(2026, 8, 15): "Independence Day",
        datetime.date(2026, 9, 25): "Fateha-Dwaz-Daham / Milad-un-Nabi",
        datetime.date(2026, 10, 2): "Mahatma Gandhi Jayanti",
        datetime.date(2026, 10, 10): "Mahalaya",
        datetime.date(2026, 10, 27): "Bhatridwitiya",
    }

    SUSPENDED_RANGES: List[Tuple[datetime.date, datetime.date, str]] = [
        (datetime.date(2026, 9, 24), datetime.date(2026, 9, 27), "Instruo Tech Fest"),
        (datetime.date(2026, 10, 5), datetime.date(2026, 10, 13), "Mid-Semester Examination"),
        (datetime.date(2026, 10, 19), datetime.date(2026, 10, 25), "Puja Vacation / Semester Break"),
        (datetime.date(2026, 10, 26), datetime.date(2026, 10, 28), "Mid-Semester Make-up Examination"),
    ]

    @classmethod
    def get_day_status(cls, dt: datetime.date) -> Tuple[bool, str]:
        if dt < cls.SEMESTER_START or dt > cls.SEMESTER_END:
            return False, "Outside Semester Duration"
        if dt in cls.HOLIDAYS:
            return False, cls.HOLIDAYS[dt]
        if dt.weekday() >= 5:
            return False, "Weekend"
        for start, end, reason in cls.SUSPENDED_RANGES:
            if start <= dt <= end:
                return False, reason
        return True, "Working Day"

    @classmethod
    def get_all_semester_dates(cls) -> List[datetime.date]:
        dates = []
        curr = cls.SEMESTER_START
        while curr <= cls.SEMESTER_END:
            dates.append(curr)
            curr += datetime.timedelta(days=1)
        return dates

    @classmethod
    def get_working_dates(cls) -> List[datetime.date]:
        working_dates = []
        curr = cls.SEMESTER_START
        while curr <= cls.SEMESTER_END:
            is_working, _ = cls.get_day_status(curr)
            if is_working:
                working_dates.append(curr)
            curr += datetime.timedelta(days=1)
        return working_dates
