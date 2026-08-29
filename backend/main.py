from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import joblib
import pandas as pd
import os


# ==========================================
# CREATE FASTAPI APP
# ==========================================

app = FastAPI(
    title="Hospital Queue Predictor API"
)


# ==========================================
# ALLOW FRONTEND CONNECTION
# ==========================================

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# ==========================================
# LOAD ML MODEL
# ==========================================

MODEL_PATH = os.path.join(
    os.path.dirname(__file__),
    "..",
    "ml",
    "queue_model.pkl"
)

model = joblib.load(MODEL_PATH)


# ==========================================
# CURRENT HOSPITAL QUEUE DATA
# ==========================================

current_queue = {

    "General Medicine": {
        "patients_waiting": 20,
        "doctors_available": 2,
        "emergency_cases": 1,
        "avg_consultation_time": 10
    },

    "Cardiology": {
        "patients_waiting": 15,
        "doctors_available": 2,
        "emergency_cases": 1,
        "avg_consultation_time": 15
    },

    "Orthopedics": {
        "patients_waiting": 18,
        "doctors_available": 2,
        "emergency_cases": 1,
        "avg_consultation_time": 12
    },

    "Pediatrics": {
        "patients_waiting": 12,
        "doctors_available": 3,
        "emergency_cases": 0,
        "avg_consultation_time": 10
    },

    "Dermatology": {
        "patients_waiting": 10,
        "doctors_available": 2,
        "emergency_cases": 0,
        "avg_consultation_time": 8
    }

}


# ==========================================
# STAFF INPUT MODEL
# ==========================================

class QueueData(BaseModel):

    department: str

    patients_waiting: int

    doctors_available: int

    emergency_cases: int

    avg_consultation_time: int


# ==========================================
# PATIENT INPUT MODEL
# ==========================================

class PatientData(BaseModel):

    day_of_week: str

    hour: int

    department: str


# ==========================================
# HOME
# ==========================================

@app.get("/")
def home():

    return {
        "message":
            "Hospital Queue Predictor API is running!"
    }


# ==========================================
# UPDATE QUEUE
# ==========================================

@app.post("/update-queue")
def update_queue(data: QueueData):

    current_queue[data.department] = {

        "patients_waiting":
            data.patients_waiting,

        "doctors_available":
            data.doctors_available,

        "emergency_cases":
            data.emergency_cases,

        "avg_consultation_time":
            data.avg_consultation_time
    }


    return {

        "message":
            "Queue information updated successfully",

        "department":
            data.department,

        "queue_data":
            current_queue[data.department]

    }


# ==========================================
# GET CURRENT QUEUE
# ==========================================

@app.get("/queue/{department}")
def get_queue(department: str):

    if department not in current_queue:

        return {
            "message":
                "Department not found"
        }


    return {

        "department":
            department,

        "queue_data":
            current_queue[department]

    }


# ==========================================
# GET ALL DEPARTMENT QUEUES
# WITH ML PREDICTIONS
# ==========================================

@app.get("/all-queues")
def get_all_queues():

    departments = {}


    # Loop through every department

    for department, queue in current_queue.items():

        # Create input for ML model

        input_data = pd.DataFrame([{

            "day_of_week":
                "Monday",

            "hour":
                10,

            "department":
                department,

            "patients_waiting":
                queue["patients_waiting"],

            "doctors_available":
                queue["doctors_available"],

            "emergency_cases":
                queue["emergency_cases"],

            "avg_consultation_time":
                queue["avg_consultation_time"]

        }])


        # Make prediction

        prediction = model.predict(
            input_data
        )


        waiting_time = float(
            prediction[0]
        )


        # Determine queue status

        if waiting_time <= 30:

            queue_status = "LOW"

        elif waiting_time <= 60:

            queue_status = "MODERATE"

        else:

            queue_status = "HIGH"


        # Store everything

        departments[department] = {

            "patients_waiting":
                queue["patients_waiting"],

            "doctors_available":
                queue["doctors_available"],

            "emergency_cases":
                queue["emergency_cases"],

            "avg_consultation_time":
                queue["avg_consultation_time"],

            "predicted_waiting_time":
                round(waiting_time, 2),

            "queue_status":
                queue_status

        }


    return {

        "departments":
            departments

    }


# ==========================================
# PREDICT WAITING TIME FOR PATIENT
# ==========================================

@app.post("/predict")
def predict_waiting_time(data: PatientData):

    # Get latest staff-updated queue

    queue = current_queue.get(
        data.department
    )


    if queue is None:

        return {

            "message":
                "Department not found"

        }


    # ==========================================
    # CREATE ML INPUT
    # ==========================================

    input_data = pd.DataFrame([{

        "day_of_week":
            data.day_of_week,

        "hour":
            data.hour,

        "department":
            data.department,

        "patients_waiting":
            queue["patients_waiting"],

        "doctors_available":
            queue["doctors_available"],

        "emergency_cases":
            queue["emergency_cases"],

        "avg_consultation_time":
            queue["avg_consultation_time"]

    }])


    # ==========================================
    # ML PREDICTION
    # ==========================================

    prediction = model.predict(
        input_data
    )


    waiting_time = float(
        prediction[0]
    )


    # ==========================================
    # QUEUE STATUS
    # ==========================================

    if waiting_time <= 30:

        queue_status = "LOW"

    elif waiting_time <= 60:

        queue_status = "MODERATE"

    else:

        queue_status = "HIGH"


    # ==========================================
    # RETURN RESULT
    # ==========================================

    return {

        "predicted_waiting_time":
            round(waiting_time, 2),

        "queue_status":
            queue_status,

        "department":
            data.department,

        "patients_waiting":
            queue["patients_waiting"],

        "doctors_available":
            queue["doctors_available"],

        "emergency_cases":
            queue["emergency_cases"]

    }