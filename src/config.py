"""Konfigurasi bersama: path, skema yang diharapkan, dan pemetaan kategori."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw" / "StudentPerformanceFactors.csv"
RAW_LOG = ROOT / "data" / "raw" / "acquisition_log.json"
PROC_DIR = ROOT / "data" / "processed"
CLEAN = PROC_DIR / "student_performance_clean.csv"
MODEL = PROC_DIR / "student_performance_model_ready.csv"
FIG = ROOT / "figures"
TAB = ROOT / "tables"
for d in (PROC_DIR, FIG, TAB):
    d.mkdir(parents=True, exist_ok=True)

DATASET_SLUG = "lainguyn123/student-performance-factors"
DATASET_URL = "https://www.kaggle.com/datasets/" + DATASET_SLUG
LICENSE = "CC0 1.0 Universal (Public Domain)"
EXPECTED_SHA256 = "e8df8c4148ef83fb295ca1c092f2c6ee15272c0a8e3018b769a788ab50e96e97"

TARGET = "Exam_Score"
NUMERIC = ["Hours_Studied", "Attendance", "Sleep_Hours", "Previous_Scores",
           "Tutoring_Sessions", "Physical_Activity"]
ORDINAL = {  # urutan rendah -> tinggi
    "Parental_Involvement": ["Low", "Medium", "High"],
    "Access_to_Resources": ["Low", "Medium", "High"],
    "Motivation_Level": ["Low", "Medium", "High"],
    "Family_Income": ["Low", "Medium", "High"],
    "Teacher_Quality": ["Low", "Medium", "High"],
    "Parental_Education_Level": ["High School", "College", "Postgraduate"],
    "Distance_from_Home": ["Near", "Moderate", "Far"],
}
BINARY = {  # kolom -> nilai yang dikodekan 1
    "Extracurricular_Activities": "Yes",
    "Internet_Access": "Yes",
    "Learning_Disabilities": "Yes",
    "School_Type": "Private",
    "Gender": "Male",
}
NOMINAL = {"Peer_Influence": ["Negative", "Neutral", "Positive"]}
CATEGORICAL = list(ORDINAL) + list(BINARY) + list(NOMINAL)
COLS_WITH_NA = ["Teacher_Quality", "Parental_Education_Level", "Distance_from_Home"]

EXPECTED_SCHEMA = {c: "int" for c in NUMERIC + [TARGET]}
EXPECTED_SCHEMA.update({c: "str" for c in CATEGORICAL})
EXPECTED_COLUMNS = 20

# rentang logis (batas fisik/skala), bukan batas statistik
VALID_RANGE = {"Hours_Studied": (0, 168), "Attendance": (0, 100), "Sleep_Hours": (0, 24),
               "Previous_Scores": (0, 100), "Tutoring_Sessions": (0, 31),
               "Physical_Activity": (0, 168), "Exam_Score": (0, 100)}

DIMENSIONS = {
    "Individual/akademik": ["Hours_Studied", "Attendance", "Previous_Scores", "Motivation_Level",
                            "Sleep_Hours", "Physical_Activity", "Tutoring_Sessions",
                            "Extracurricular_Activities", "Learning_Disabilities", "Gender"],
    "Keluarga/sosial-ekonomi": ["Parental_Involvement", "Family_Income",
                                "Parental_Education_Level", "Access_to_Resources",
                                "Internet_Access"],
    "Sekolah/lingkungan": ["Teacher_Quality", "School_Type", "Distance_from_Home",
                           "Peer_Influence"],
}

# ---------------- Tugas 3: pemodelan dan evaluasi ----------------
SEED = 42                       # satu seed untuk seluruh eksperimen Tugas 3
SPLIT = PROC_DIR / "split_assignment.csv"
VAL_SIZE, TEST_SIZE = 0.15, 0.15  # train 70% / validation 15% / test 15%
LEVEL_CUTS = (66, 69)           # batas Performance_Level dari Tugas 2: <=66, 67-69, >=70
MS = ROOT / "docs" / "milestones" / "tugas-3"
MS.mkdir(parents=True, exist_ok=True)
