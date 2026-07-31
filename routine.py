from typing import Dict, List, NamedTuple

class SlotInfo(NamedTuple):
    slot_number: int
    time_str: str
    subject: str
    is_lab: bool
    block_id: str

class Routine:
    SLOT_TIMINGS: Dict[int, str] = {
        1: "09:00 - 09:55",
        2: "09:55 - 10:50",
        3: "10:50 - 11:45",
        4: "11:45 - 12:40",
        5: "13:50 - 14:45",
        6: "14:45 - 15:40",
        7: "15:40 - 16:35",
    }

    SUBJECT_NAMES: List[str] = [
        "Mathematics",
        "Signals and Systems",
        "Digital Logic & Circuit Design",
        "Data Structure",
        "Formal Language & Automata Theory",
        "Object Oriented Programming Lab",
        "Data Structure Lab",
        "DLCD Lab",
    ]

    ROUTINE_HX: Dict[int, List[SlotInfo]] = {
        0: [
            SlotInfo(2, "09:55 - 11:45", "Signals and Systems", False, "Mon_Signals"),
            SlotInfo(4, "11:45 - 12:40", "Digital Logic & Circuit Design", False, "Mon_DLCD"),
            SlotInfo(5, "13:50 - 15:40", "Data Structure", False, "Mon_DS"),
        ],
        1: [
            SlotInfo(2, "09:55 - 12:40", "Object Oriented Programming Lab", True, "Tue_OOP_Lab"),
            SlotInfo(5, "13:50 - 14:45", "Mathematics", False, "Tue_Math"),
            SlotInfo(6, "14:45 - 16:35", "Digital Logic & Circuit Design", False, "Tue_DLCD"),
        ],
        2: [
            SlotInfo(1, "09:00 - 09:55", "Mathematics", False, "Wed_Math"),
            SlotInfo(2, "09:55 - 11:45", "Signals and Systems", False, "Wed_Signals"),
            SlotInfo(4, "11:45 - 12:40", "Formal Language & Automata Theory", False, "Wed_FLAT"),
            SlotInfo(5, "13:50 - 16:35", "DLCD Lab", True, "Wed_DLCD_Lab"),
        ],
        3: [
            SlotInfo(2, "09:55 - 12:40", "Data Structure Lab", True, "Thu_DS_Lab"),
            SlotInfo(5, "13:50 - 15:40", "Data Structure", False, "Thu_DS"),
        ],
        4: [
            SlotInfo(3, "10:50 - 12:40", "Formal Language & Automata Theory", False, "Fri_FLAT"),
            SlotInfo(5, "13:50 - 14:45", "Mathematics", False, "Fri_Math"),
        ],
    }

    ROUTINE_HY: Dict[int, List[SlotInfo]] = {
        0: [
            SlotInfo(2, "09:55 - 11:45", "Signals and Systems", False, "Mon_Signals"),
            SlotInfo(4, "11:45 - 12:40", "Digital Logic & Circuit Design", False, "Mon_DLCD"),
            SlotInfo(5, "13:50 - 15:40", "Data Structure", False, "Mon_DS"),
        ],
        1: [
            SlotInfo(2, "09:55 - 12:40", "Data Structure Lab", True, "Tue_DS_Lab"),
            SlotInfo(5, "13:50 - 14:45", "Mathematics", False, "Tue_Math"),
            SlotInfo(6, "14:45 - 16:35", "Digital Logic & Circuit Design", False, "Tue_DLCD"),
        ],
        2: [
            SlotInfo(1, "09:00 - 09:55", "Mathematics", False, "Wed_Math"),
            SlotInfo(2, "09:55 - 11:45", "Signals and Systems", False, "Wed_Signals"),
            SlotInfo(4, "11:45 - 12:40", "Formal Language & Automata Theory", False, "Wed_FLAT"),
            SlotInfo(5, "13:50 - 16:35", "Object Oriented Programming Lab", True, "Wed_OOP_Lab"),
        ],
        3: [
            SlotInfo(2, "09:55 - 12:40", "DLCD Lab", True, "Thu_DLCD_Lab"),
            SlotInfo(5, "13:50 - 15:40", "Data Structure", False, "Thu_DS"),
        ],
        4: [
            SlotInfo(3, "10:50 - 12:40", "Formal Language & Automata Theory", False, "Fri_FLAT"),
            SlotInfo(5, "13:50 - 14:45", "Mathematics", False, "Fri_Math"),
        ],
    }

    @classmethod
    def get_schedule_for_day(cls, weekday: int, group: str) -> List[SlotInfo]:
        routine = cls.ROUTINE_HX if group.upper() == "HX" else cls.ROUTINE_HY
        return routine.get(weekday, [])

    @classmethod
    def get_all_subjects(cls) -> List[str]:
        return cls.SUBJECT_NAMES
