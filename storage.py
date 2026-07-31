import json
import os
from typing import Dict, Any

class StorageManager:
    DEFAULT_DIR = "database"
    DEFAULT_FILE = os.path.join("database", "attendance_data.json")

    def __init__(self, filepath: str = DEFAULT_FILE, enrollment_number: str = None):
        self.filepath = filepath
        self.enrollment_number = (enrollment_number or "").upper()
        self._ensure_dir()
        self.supabase_client = self._init_supabase()

    def _ensure_dir(self):
        dirname = os.path.dirname(self.filepath)
        if dirname:
            os.makedirs(dirname, exist_ok=True)

    def _init_supabase(self):
        try:
            import streamlit as st
            from supabase import create_client
            url = st.secrets.get("SUPABASE_URL", os.environ.get("SUPABASE_URL", ""))
            key = st.secrets.get("SUPABASE_KEY", os.environ.get("SUPABASE_KEY", ""))
            if url and key:
                return create_client(url, key)
        except Exception:
            pass
        return None

    def load_data(self) -> Dict[str, Any]:
        if self.supabase_client and self.enrollment_number:
            try:
                res = self.supabase_client.table("student_attendance").select("*").eq("enrollment_number", self.enrollment_number).execute()
                if res.data and len(res.data) > 0:
                    row = res.data[0]
                    return {
                        "group": row.get("group_name", "HX"),
                        "name": row.get("name", ""),
                        "enrollment_number": row.get("enrollment_number", self.enrollment_number),
                        "logs": row.get("logs", {}),
                        "extra_classes": row.get("extra_classes", []),
                        "holiday_overrides": row.get("holiday_overrides", {})
                    }
            except Exception:
                pass

        if not os.path.exists(self.filepath):
            return {
                "group": "HX",
                "logs": {},
                "extra_classes": [],
                "holiday_overrides": {}
            }
        try:
            with open(self.filepath, "r", encoding="utf-8") as f:
                data = json.load(f)
                if "group" not in data:
                    data["group"] = "HX"
                if "logs" not in data:
                    data["logs"] = {}
                if "extra_classes" not in data:
                    data["extra_classes"] = []
                if "holiday_overrides" not in data:
                    data["holiday_overrides"] = {}
                return data
        except Exception:
            return {
                "group": "HX",
                "logs": {},
                "extra_classes": [],
                "holiday_overrides": {}
            }

    def save_data(self, data: Dict[str, Any]) -> bool:
        local_success = False
        try:
            self._ensure_dir()
            with open(self.filepath, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2)
            local_success = True
        except Exception:
            local_success = False

        if self.supabase_client and self.enrollment_number:
            try:
                record = {
                    "enrollment_number": self.enrollment_number,
                    "name": data.get("name", ""),
                    "group_name": data.get("group", "HX"),
                    "logs": data.get("logs", {}),
                    "extra_classes": data.get("extra_classes", []),
                    "holiday_overrides": data.get("holiday_overrides", {})
                }
                self.supabase_client.table("student_attendance").upsert(record).execute()
                return True
            except Exception:
                pass

        return local_success

    @classmethod
    def load_all_students_from_supabase(cls):
        try:
            import streamlit as st
            from supabase import create_client
            url = st.secrets.get("SUPABASE_URL", os.environ.get("SUPABASE_URL", ""))
            key = st.secrets.get("SUPABASE_KEY", os.environ.get("SUPABASE_KEY", ""))
            if url and key:
                client = create_client(url, key)
                res = client.table("student_attendance").select("*").execute()
                return res.data or []
        except Exception:
            pass
        return []
