import os
import datetime
import pandas as pd
import streamlit as st
from academic_calendar import AcademicCalendar
from routine import Routine, SlotInfo
from attendance_manager import AttendanceManager
from planner import AttendancePlanner
from storage import StorageManager

def get_batch_leaderboard():
    sp_students = StorageManager.load_all_students_from_supabase()
    leaderboard = []

    if sp_students:
        for row in sp_students:
            try:
                st_group = row.get("group_name", "HX")
                st_name = row.get("name", "Unknown Student")
                st_enroll = row.get("enrollment_number", "UNKNOWN")
                
                temp_mgr = AttendanceManager(group=st_group, ref_date=datetime.date.today())
                temp_mgr.set_logs(row.get("logs", {}) or {})
                temp_mgr.set_extra_classes(row.get("extra_classes", []) or [])
                temp_mgr.set_holiday_overrides(row.get("holiday_overrides", {}) or {})
                
                st_stats = temp_mgr.compute_stats()
                tot_conducted = sum(item.conducted for item in st_stats.values())
                tot_attended = sum(item.attended for item in st_stats.values())
                tot_skipped = sum(item.skipped for item in st_stats.values())
                pct = (tot_attended / tot_conducted * 100.0) if tot_conducted > 0 else 100.0
                
                leaderboard.append({
                    "Name": st_name,
                    "Enrollment Number": st_enroll,
                    "Group": st_group,
                    "Overall Attendance %": round(pct, 2),
                    "Attended": tot_attended,
                    "Conducted": tot_conducted,
                    "Skipped": tot_skipped
                })
            except Exception:
                pass
    else:
        db_dir = "database"
        if os.path.exists(db_dir):
            for filename in os.listdir(db_dir):
                if filename.startswith("attendance_data_") and filename.endswith(".json"):
                    filepath = os.path.join(db_dir, filename)
                    try:
                        storage_inst = StorageManager(filepath=filepath)
                        st_data = storage_inst.load_data()
                        st_group = st_data.get("group", "HX")
                        st_name = st_data.get("name", "Unknown Student")
                        st_enroll = st_data.get("enrollment_number", filename.replace("attendance_data_", "").replace(".json", ""))
                        
                        temp_mgr = AttendanceManager(group=st_group, ref_date=datetime.date.today())
                        temp_mgr.set_logs(st_data.get("logs", {}))
                        temp_mgr.set_extra_classes(st_data.get("extra_classes", []))
                        temp_mgr.set_holiday_overrides(st_data.get("holiday_overrides", {}))
                        
                        st_stats = temp_mgr.compute_stats()
                        tot_conducted = sum(item.conducted for item in st_stats.values())
                        tot_attended = sum(item.attended for item in st_stats.values())
                        tot_skipped = sum(item.skipped for item in st_stats.values())
                        pct = (tot_attended / tot_conducted * 100.0) if tot_conducted > 0 else 100.0
                        
                        leaderboard.append({
                            "Name": st_name,
                            "Enrollment Number": st_enroll,
                            "Group": st_group,
                            "Overall Attendance %": round(pct, 2),
                            "Attended": tot_attended,
                            "Conducted": tot_conducted,
                            "Skipped": tot_skipped
                        })
                    except Exception:
                        pass
                
    leaderboard.sort(key=lambda x: x["Overall Attendance %"], reverse=True)
    for idx, item in enumerate(leaderboard, 1):
        item["Rank"] = idx
    return leaderboard

st.set_page_config(
    page_title="IIEST Shibpur IT 3rd Sem Attendance Tracker",
    layout="wide",
)

st.title("IIEST Shibpur IT 3rd Sem Attendance Tracker & Bunk Planner")

st.sidebar.header("Student Verification & Config")
student_name = st.sidebar.text_input("Name", value="Sagnik Biswas").strip()
enrollment_number = st.sidebar.text_input("Enrollment Number", value="2025ITB004").strip()

if "2025ITB" not in enrollment_number.upper():
    st.error("Invalid Enrollment Number. This routine and attendance tracker is strictly for the 2025ITB batch (B.Tech IT 3rd Semester). Access Denied.")
    st.stop()

group = st.sidebar.radio("Select Lab Group", ["HX", "HY"], index=0)
today_date = datetime.date.today()
ref_date = st.sidebar.date_input("Reference Date", value=today_date)

storage_file = os.path.join("database", f"attendance_data_{enrollment_number.upper()}.json")
storage = StorageManager(filepath=storage_file, enrollment_number=enrollment_number.upper())
data = storage.load_data()
data["group"] = group
data["name"] = student_name
data["enrollment_number"] = enrollment_number.upper()

manager = AttendanceManager(group=group, ref_date=ref_date)
manager.set_logs(data.get("logs", {}))
manager.set_extra_classes(data.get("extra_classes", []))
manager.set_holiday_overrides(data.get("holiday_overrides", {}))
planner = AttendancePlanner(manager)

tab1, tab2, tab3, tab4, tab5, tab6 = st.tabs([
    "Dashboard Overview",
    "Mark Daily Attendance",
    "Upcoming Class Roadmap",
    "Bunk Simulator",
    "Batch Leaderboard",
    "Routine & Calendar Reference"
])

with tab1:
    st.header(f"Attendance Dashboard - {student_name} ({enrollment_number.upper()})")
    stats = manager.compute_stats()
    
    total_conducted = sum(st_item.conducted for st_item in stats.values())
    total_attended = sum(st_item.attended for st_item in stats.values())
    total_skipped = sum(st_item.skipped for st_item in stats.values())
    overall_pct = (total_attended / total_conducted * 100.0) if total_conducted > 0 else 100.0

    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Overall Attendance", f"{overall_pct:.2f}%")
    col2.metric("Total Conducted", total_conducted)
    col3.metric("Total Attended", total_attended)
    col4.metric("Total Skipped", total_skipped)

    st.subheader("Subject-Wise Breakdown")
    table_data = []
    for sub, st_item in stats.items():
        status = "SAFE" if st_item.current_percentage >= 75.0 else "WARNING"
        if st_item.remaining_bunks_allowed == 0 and st_item.current_percentage >= 75.0:
            status = "BORDERLINE"
        
        table_data.append({
            "Subject": sub,
            "Conducted": st_item.conducted,
            "Attended": st_item.attended,
            "Skipped": st_item.skipped,
            "Current Attendance": f"{st_item.current_percentage:.2f}%",
            "Min Required (75%)": st_item.minimum_required_attendance,
            "Remaining Bunks": st_item.remaining_bunks_allowed,
            "Status": status
        })

    df = pd.DataFrame(table_data)
    st.dataframe(df)
    st.caption("Criteria: Minimum 75% attendance mandatory per subject. Remaining Bunks shows how many more classes can be skipped without dropping below 75%.")

with tab2:
    st.header("Mark Daily Attendance")
    log_date = st.date_input("Select Date", value=ref_date, key="log_date_picker")
    date_key = log_date.isoformat()
    
    is_working, reason = AcademicCalendar.get_day_status(log_date)
    has_override = data.get("holiday_overrides", {}).get(date_key, False)
    
    allow_marking = is_working
    
    if not is_working:
        st.info(f"Notice: {log_date.strftime('%Y-%m-%d (%A)')} is marked as a non-teaching day ({reason}) in the official calendar.")
        override_choice = st.checkbox("Did a class or extra class take place on this day?", value=has_override)
        
        if override_choice != has_override:
            if "holiday_overrides" not in data:
                data["holiday_overrides"] = {}
            data["holiday_overrides"][date_key] = override_choice
            storage.save_data(data)
            st.rerun()

        allow_marking = override_choice

    if allow_marking:
        slots = Routine.get_schedule_for_day(log_date.weekday(), group)
        if not slots:
            st.write("No scheduled routine classes for this day. You can add an extra class below.")
            extra_sub = st.selectbox("Select Subject for Extra Class", Routine.get_all_subjects())
            extra_status = st.radio("Status", ["Attended", "Skipped"])
            if st.button("Log Extra Class"):
                key = manager.get_slot_key(log_date, 99, extra_sub)
                manager.logs[key] = "ATTENDED" if extra_status == "Attended" else "SKIPPED"
                data["logs"] = manager.logs
                storage.save_data(data)
                st.success("Extra class logged successfully!")
        else:
            st.write(f"Class Schedule for {log_date.strftime('%Y-%m-%d (%A)')}:")
            for slot in slots:
                key = manager.get_slot_key(log_date, slot.slot_number, slot.subject)
                current_val = manager.logs.get(key, "ATTENDED")
                
                idx = 0
                if current_val == "SKIPPED":
                    idx = 1
                elif current_val == "CANCELLED":
                    idx = 2

                choice = st.radio(
                    f"{slot.time_str}: {slot.subject}",
                    ["Attended", "Skipped", "Class Canceled"],
                    index=idx,
                    key=f"radio_{key}",
                    horizontal=True
                )

                new_status = "ATTENDED"
                if choice == "Skipped":
                    new_status = "SKIPPED"
                elif choice == "Class Canceled":
                    new_status = "CANCELLED"

                if new_status != current_val:
                    manager.logs[key] = new_status

            if st.button("Save Attendance"):
                data["logs"] = manager.logs
                if "holiday_overrides" not in data:
                    data["holiday_overrides"] = {}
                data["holiday_overrides"][date_key] = True
                storage.save_data(data)
                st.success("Attendance saved successfully!")
    else:
        st.write("No classes recorded for this holiday/break date.")

with tab3:
    st.header("Upcoming Class Roadmap & Skippable Matrix")
    roadmap = planner.generate_roadmap(ref_now=ref_date)
    
    roadmap_data = []
    for item in roadmap[:50]:
        roadmap_data.append({
            "Date": item.date.strftime("%Y-%m-%d (%A)"),
            "Slot": f"Slot {item.slot.slot_number} ({item.slot.time_str})",
            "Subject": item.slot.subject,
            "Recommendation": "CAN SKIP" if item.can_skip else "MUST ATTEND",
            "Bunks Remaining": item.remaining_bunks,
            "Current Subject %": f"{item.current_pct:.2f}%"
        })

    df_roadmap = pd.DataFrame(roadmap_data)
    st.dataframe(df_roadmap)

with tab4:
    st.header("Bunk Simulator")
    st.write("Select upcoming dates to simulate skipping all scheduled classes on those dates:")
    
    sim_dates = st.date_input("Select dates to skip", value=[ref_date], key="sim_dates_picker")
    if isinstance(sim_dates, datetime.date):
        sim_dates = [sim_dates]
    
    if st.button("Run Simulation"):
        sim_results = planner.simulate_skip_plan(sim_dates)
        sim_data = []
        for sub, res in sim_results.items():
            sim_data.append({
                "Subject": sub,
                "Current %": f"{res['initial_pct']:.2f}%",
                "Simulated %": f"{res['projected_pct']:.2f}%",
                "Bunks Remaining Before": res["initial_bunks_left"],
                "Bunks Remaining After": res["simulated_bunks_left"],
                "Safety Status": "SAFE" if res["is_safe"] else "DANGER (Below 75%)"
            })
        st.dataframe(pd.DataFrame(sim_data))

with tab5:
    st.header("2025 IT Batch Attendance Leaderboard")
    lb_data = get_batch_leaderboard()
    if not lb_data:
        st.write("No student records found in database.")
    else:
        df_lb = pd.DataFrame(lb_data)
        cols_order = ["Rank", "Name", "Enrollment Number", "Group", "Overall Attendance %", "Attended", "Conducted", "Skipped"]
        df_lb = df_lb[cols_order]
        st.dataframe(df_lb)
        st.caption("Leaderboard ranks all students in the 2025 IT Batch by overall attendance percentage.")

with tab6:
    st.header("Routine & Academic Calendar Reference")
    
    st.subheader(f"Weekly Class Routine (Group {group})")
    days = ["MONDAY", "TUESDAY", "WEDNESDAY", "THURSDAY", "FRIDAY"]
    routine_rows = []
    for d_idx, day_name in enumerate(days):
        slots = Routine.get_schedule_for_day(d_idx, group)
        slot_strs = [f"{s.subject} ({s.time_str})" for s in slots]
        routine_rows.append({"Day": day_name, "Scheduled Classes": " | ".join(slot_strs) if slot_strs else "No Classes"})
    st.dataframe(pd.DataFrame(routine_rows))

    st.subheader("Official IIEST Shibpur Odd Semester 2026-2027 Key Dates")
    st.write("- Semester Duration: July 20, 2026 to November 13, 2026")
    st.write("- Instruo Tech Fest: September 24 - 27, 2026")
    st.write("- Mid-Semester Examination: October 05 - 13, 2026")
    st.write("- Puja Vacation / Semester Break: October 19 - 25, 2026")
    st.write("- Mid-Sem Make-up Examination: October 26 - 28, 2026")
