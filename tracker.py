import os
import sys
import datetime
from typing import Dict, Any, List
from academic_calendar import AcademicCalendar
from routine import Routine
from attendance_manager import AttendanceManager
from planner import AttendancePlanner
from storage import StorageManager

class AttendanceTrackerCLI:
    def __init__(self):
        default_path = os.path.join("database", "attendance_data.json")
        self.storage = StorageManager(filepath=default_path)
        self.data = self.storage.load_data()
        self.group = self.data.get("group", "HX")
        self.ref_date = datetime.date.today()
        if self.ref_date < AcademicCalendar.SEMESTER_START:
            self.ref_date = AcademicCalendar.SEMESTER_START
        elif self.ref_date > AcademicCalendar.SEMESTER_END:
            self.ref_date = AcademicCalendar.SEMESTER_END
        self.manager = AttendanceManager(group=self.group, ref_date=self.ref_date)
        self.manager.set_logs(self.data.get("logs", {}))
        self.manager.set_extra_classes(self.data.get("extra_classes", []))
        self.manager.set_holiday_overrides(self.data.get("holiday_overrides", {}))
        self.planner = AttendancePlanner(self.manager)

    def save_state(self):
        self.data["group"] = self.group
        self.data["logs"] = self.manager.logs
        self.data["extra_classes"] = self.manager.extra_classes
        self.data["holiday_overrides"] = self.manager.holiday_overrides
        self.storage.save_data(self.data)

    def print_header(self, title: str):
        width = 80
        print("=" * width)
        print(f"{title.center(width)}")
        print("=" * width)

    def display_dashboard(self):
        self.print_header(f"IIEST SHIBPUR IT 3RD SEM ATTENDANCE DASHBOARD (GROUP {self.group})")
        print(f"Reference Date: {self.ref_date.strftime('%Y-%m-%d')} ({self.ref_date.strftime('%A')})\n")

        stats = self.manager.compute_stats()
        header = f"| {'Subject':<32} | {'Conduct':<7} | {'Attend':<6} | {'Skip':<4} | {'Current %':<9} | {'Min Req':<7} | {'Bunks Left':<10} | {'Status':<10} |"
        divider = "+" + "-"*34 + "+" + "-"*9 + "+" + "-"*8 + "+" + "-"*6 + "+" + "-"*11 + "+" + "-"*9 + "+" + "-"*12 + "+" + "-"*12 + "+"
        
        print(divider)
        print(header)
        print(divider)

        for sub, st in stats.items():
            status_str = "SAFE" if st.current_percentage >= 75.0 else "WARNING"
            if st.remaining_bunks_allowed == 0 and st.current_percentage >= 75.0:
                status_str = "BORDERLINE"
            line = f"| {sub:<32} | {st.conducted:<7} | {st.attended:<6} | {st.skipped:<4} | {st.current_percentage:8.2f}% | {st.minimum_required_attendance:<7} | {st.remaining_bunks_allowed:<10} | {status_str:<10} |"
            print(line)

        print(divider)
        print("\nNote: 75% attendance criteria enforced. Min Req = Minimum classes to attend out of total semester classes.\n")

    def display_roadmap(self):
        self.print_header("UPCOMING CLASS ROADMAP & SKIPPABLE MATRIX")
        roadmap = self.planner.generate_roadmap(start_date=self.ref_date)

        if not roadmap:
            print("No remaining classes in the semester roadmap.\n")
            return

        current_date = None
        for item in roadmap[:40]:
            if item.date != current_date:
                current_date = item.date
                print(f"\n--- {current_date.strftime('%Y-%m-%d (%A)')} ---")
            
            action = "CAN SKIP" if item.can_skip else "MUST ATTEND"
            print(f"  Slot {item.slot.slot_number} ({item.slot.time_str}): {item.slot.subject:<32} => [{action}] (Bunks Left: {item.remaining_bunks})")

        print("\nShowing first 40 upcoming class slots. Roadmap generated successfully.\n")

    def mark_daily_attendance(self):
        self.print_header("MARK DAILY ATTENDANCE")
        date_str = input(f"Enter date (YYYY-MM-DD) [Default: {self.ref_date.strftime('%Y-%m-%d')}]: ").strip()
        if not date_str:
            target_date = self.ref_date
        else:
            try:
                target_date = datetime.date.fromisoformat(date_str)
            except ValueError:
                print("Invalid date format.\n")
                return

        is_working, reason = AcademicCalendar.get_day_status(target_date)
        if not is_working:
            print(f"Date {target_date} is marked as a non-teaching day ({reason}).")
            override_ans = input("Did a class take place on this day anyway? (y/n): ").strip().lower()
            if override_ans == "y":
                self.manager.holiday_overrides[target_date.isoformat()] = True
            else:
                self.manager.holiday_overrides[target_date.isoformat()] = False
                self.save_state()
                return

        slots = Routine.get_schedule_for_day(target_date.weekday(), self.group)
        if not slots:
            print(f"No classes scheduled for {target_date.strftime('%A')}.\n")
            return

        print(f"\nScheduled classes for {target_date.strftime('%Y-%m-%d (%A)')}:")
        for slot in slots:
            key = self.manager.get_slot_key(target_date, slot.slot_number, slot.subject)
            current_status = self.manager.logs.get(key, "ATTENDED (Default)")
            print(f"\nSlot {slot.slot_number} ({slot.time_str}): {slot.subject}")
            print(f"Current Status: {current_status}")
            print("Select option: [1] Attended  [2] Skipped  [3] Class Canceled  [4] Keep Unchanged")
            choice = input("Enter choice (1-4): ").strip()
            
            if choice == "1":
                self.manager.logs[key] = "ATTENDED"
            elif choice == "2":
                self.manager.logs[key] = "SKIPPED"
            elif choice == "3":
                self.manager.logs[key] = "CANCELLED"

        self.save_state()
        print("\nAttendance updated and saved successfully.\n")

    def run_simulator(self):
        self.print_header("SIMULATE BUNK PLAN")
        date_str = input("Enter date to simulate skipping (YYYY-MM-DD): ").strip()
        try:
            target_date = datetime.date.fromisoformat(date_str)
        except ValueError:
            print("Invalid date format.\n")
            return

        results = self.planner.simulate_skip_plan([target_date])
        print(f"\nSimulation results for skipping all classes on {target_date.strftime('%Y-%m-%d (%A)')}:")
        print("-" * 80)
        for sub, res in results.items():
            status = "SAFE" if res["is_safe"] else "DANGER (Below 75%)"
            print(f"Subject: {sub:<32} | Current: {res['initial_pct']:6.2f}% -> Simulated: {res['projected_pct']:6.2f}% | Bunks Left: {res['simulated_bunks_left']} | Status: {status}")
        print("-" * 80 + "\n")

    def switch_group(self):
        new_group = "HY" if self.group == "HX" else "HX"
        self.group = new_group
        self.manager.group = self.group
        self.planner = AttendancePlanner(self.manager)
        self.save_state()
        print(f"Switched lab group to GROUP {self.group}.\n")

    def run(self):
        while True:
            self.print_header("IIEST SHIBPUR 3RD SEM ATTENDANCE TRACKER & BUNK PLANNER")
            print("1. Dashboard Overview")
            print("2. Skippable vs Non-Skippable Roadmap")
            print("3. Mark Daily Attendance")
            print("4. 'Can I Skip?' Bunk Simulator")
            print(f"5. Switch Lab Group (Current: {self.group})")
            print("6. Exit")
            choice = input("\nEnter choice (1-6): ").strip()

            if choice == "1":
                self.display_dashboard()
            elif choice == "2":
                self.display_roadmap()
            elif choice == "3":
                self.mark_daily_attendance()
            elif choice == "4":
                self.run_simulator()
            elif choice == "5":
                self.switch_group()
            elif choice == "6":
                print("Exiting Attendance Tracker.")
                sys.exit(0)

if __name__ == "__main__":
    app = AttendanceTrackerCLI()
    app.run()
