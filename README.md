# IIEST Shibpur IT 3rd Semester Attendance Tracker

An attendance tracker and bunk planner tailored for IIEST Shibpur B.Tech IT 3rd Semester (2025ITB batch). It calculates remaining allowable bunks per subject to strictly maintain >= 75% attendance criteria based on the official academic calendar and class routine.

## Prerequisites

Python 3.10+ installed.

## Setup & Installation

Install dependencies:
```bash
pip install -r requirements.txt
```

## How to Run

### Web Application (Streamlit)
```bash
streamlit run app.py
```
Open http://localhost:8501 in your browser. Enter your Name and Enrollment Number (must contain 2025ITB) to track daily attendance, view remaining bunks, and simulate skipping future classes.

### Command Line Interface (CLI)
```bash
python3 tracker.py
```

### Run Unit Tests
```bash
python3 -m unittest test_tracker.py
```
