import datetime
from typing import List, Dict, Any, Union
from academic_calendar import AcademicCalendar
from routine import Routine, SlotInfo
from attendance_manager import AttendanceManager, SubjectStats

class UpcomingClassPlan:
    def __init__(self, date: datetime.date, slot: SlotInfo, can_skip: bool, remaining_bunks: int, current_pct: float):
        self.date = date
        self.slot = slot
        self.can_skip = can_skip
        self.remaining_bunks = remaining_bunks
        self.current_pct = current_pct

class AttendancePlanner:
    def __init__(self, manager: AttendanceManager):
        self.manager = manager

    def _parse_slot_end_time(self, time_str: str) -> datetime.time:
        try:
            end_part = time_str.split("-")[1].strip()
            h, m = map(int, end_part.split(":"))
            return datetime.time(h, m)
        except Exception:
            return datetime.time(23, 59)

    def generate_roadmap(self, ref_now: Union[datetime.date, datetime.datetime] = None, start_date: Union[datetime.date, datetime.datetime] = None) -> List[UpcomingClassPlan]:
        target_ref = ref_now if ref_now is not None else start_date

        if target_ref is None:
            now_dt = datetime.datetime.now()
        elif isinstance(target_ref, datetime.date) and not isinstance(target_ref, datetime.datetime):
            if target_ref == datetime.date.today():
                now_dt = datetime.datetime.now()
            else:
                now_dt = datetime.datetime.combine(target_ref, datetime.time.min)
        else:
            now_dt = target_ref

        roadmap = []
        stats = self.manager.compute_stats()
        sim_skipped: Dict[str, int] = {sub: 0 for sub in Routine.get_all_subjects()}

        curr = now_dt.date()
        while curr <= AcademicCalendar.SEMESTER_END:
            is_working, _ = AcademicCalendar.get_day_status(curr)
            if is_working:
                slots = Routine.get_schedule_for_day(curr.weekday(), self.manager.group)
                for slot in slots:
                    slot_end_time = self._parse_slot_end_time(slot.time_str)
                    slot_end_dt = datetime.datetime.combine(curr, slot_end_time)

                    if slot_end_dt <= now_dt:
                        continue

                    sub = slot.subject
                    sub_stat = stats[sub]
                    allowed_bunks = sub_stat.remaining_bunks_allowed - sim_skipped[sub]
                    can_bunk = allowed_bunks > 0
                    roadmap.append(UpcomingClassPlan(
                        date=curr,
                        slot=slot,
                        can_skip=can_bunk,
                        remaining_bunks=max(0, allowed_bunks),
                        current_pct=sub_stat.current_percentage
                    ))
            curr += datetime.timedelta(days=1)

        return roadmap

    def simulate_skip_plan(self, dates_to_skip: List[datetime.date]) -> Dict[str, Dict[str, Any]]:
        initial_stats = self.manager.compute_stats()
        sim_logs = dict(self.manager.logs)

        for dt in dates_to_skip:
            is_working, _ = AcademicCalendar.get_day_status(dt)
            if is_working:
                slots = Routine.get_schedule_for_day(dt.weekday(), self.manager.group)
                for slot in slots:
                    key = self.manager.get_slot_key(dt, slot.slot_number, slot.subject)
                    sim_logs[key] = "SKIPPED"

        temp_manager = AttendanceManager(group=self.manager.group, ref_date=AcademicCalendar.SEMESTER_END)
        temp_manager.set_logs(sim_logs)
        temp_manager.set_extra_classes(self.manager.extra_classes)
        sim_stats = temp_manager.compute_stats()

        results = {}
        for sub, init_stat in initial_stats.items():
            sim_stat = sim_stats[sub]
            results[sub] = {
                "initial_pct": init_stat.current_percentage,
                "projected_pct": sim_stat.current_percentage,
                "initial_bunks_left": init_stat.remaining_bunks_allowed,
                "simulated_bunks_left": sim_stat.remaining_bunks_allowed,
                "is_safe": sim_stat.current_percentage >= 75.0,
            }

        return results
