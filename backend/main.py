from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import joblib
import pandas as pd
import os

from backend.database import get_connection


# ==========================================
# CREATE FASTAPI APP
# ==========================================

app = FastAPI(
    title="Hospital Queue Predictor API"
)


# ==========================================
# CORS
# ==========================================

app.add_middleware(
    CORSMiddleware,

    allow_origins=[
        "http://localhost:5500",
        "http://127.0.0.1:5500"
    ],

    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"]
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
# DATA MODELS
# ==========================================

class SignupData(BaseModel):

    name: str
    email: str
    password: str
    role: str


class LoginData(BaseModel):

    email: str
    password: str


class QueueData(BaseModel):

    department: str
    patients_waiting: int
    doctors_available: int
    emergency_cases: int
    avg_consultation_time: int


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
        "message": "Hospital Queue Predictor API is running!"
    }


# ==========================================
# SIGNUP
# ==========================================

@app.post("/signup")
def signup(data: SignupData):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        # Check whether email already exists

        cursor.execute(
            """
            SELECT user_id
            FROM users
            WHERE email = %s
            """,
            (data.email,)
        )

        existing_user = cursor.fetchone()

        if existing_user:

            return {
                "success": False,
                "message": "Email already registered"
            }


        # Create user

        cursor.execute(
            """
            INSERT INTO users
            (name, email, password, role)
            VALUES (%s, %s, %s, %s)
            RETURNING user_id
            """,
            (
                data.name,
                data.email,
                data.password,
                data.role
            )
        )

        user_id = cursor.fetchone()[0]

        connection.commit()

        return {

            "success": True,

            "message":
                "Account created successfully",

            "user_id":
                user_id,

            "name":
                data.name,

            "email":
                data.email,

            "role":
                data.role

        }

    except Exception as e:

        connection.rollback()

        return {

            "success": False,

            "message":
                "Signup failed",

            "error":
                str(e)

        }

    finally:

        cursor.close()
        connection.close()


# ==========================================
# LOGIN
# ==========================================

@app.post("/login")
def login(data: LoginData):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            SELECT
                user_id,
                name,
                email,
                role
            FROM users
            WHERE email = %s
            AND password = %s
            """,
            (
                data.email,
                data.password
            )
        )

        user = cursor.fetchone()

        if user is None:

            return {

                "success": False,

                "message":
                    "Invalid email or password"

            }


        return {

            "success": True,

            "message":
                "Login successful",

            "user_id":
                user[0],

            "name":
                user[1],

            "email":
                user[2],

            "role":
                user[3]

        }

    except Exception as e:

        return {

            "success": False,

            "message":
                "Login failed",

            "error":
                str(e)

        }

    finally:

        cursor.close()
        connection.close()


# ==========================================
# UPDATE QUEUE
# ==========================================

@app.post("/update-queue")
def update_queue(data: QueueData):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        # Find department ID

        cursor.execute(
            """
            SELECT department_id
            FROM departments
            WHERE department_name = %s
            """,
            (data.department,)
        )

        department = cursor.fetchone()


        if department is None:

            return {

                "success": False,

                "message":
                    "Department not found"

            }


        department_id = department[0]


        # Check existing queue

        cursor.execute(
            """
            SELECT queue_id
            FROM queue_data
            WHERE department_id = %s
            """,
            (department_id,)
        )

        existing_queue = cursor.fetchone()


        if existing_queue:

            # UPDATE existing queue

            cursor.execute(
                """
                UPDATE queue_data

                SET
                    patients_waiting = %s,
                    doctors_available = %s,
                    emergency_cases = %s,
                    avg_consultation_time = %s,
                    updated_at = CURRENT_TIMESTAMP

                WHERE department_id = %s
                """,
                (
                    data.patients_waiting,
                    data.doctors_available,
                    data.emergency_cases,
                    data.avg_consultation_time,
                    department_id
                )
            )

        else:

            # INSERT new queue

            cursor.execute(
                """
                INSERT INTO queue_data
                (
                    department_id,
                    patients_waiting,
                    doctors_available,
                    emergency_cases,
                    avg_consultation_time
                )

                VALUES (%s, %s, %s, %s, %s)
                """,
                (
                    department_id,
                    data.patients_waiting,
                    data.doctors_available,
                    data.emergency_cases,
                    data.avg_consultation_time
                )
            )


        connection.commit()


        return {

            "success": True,

            "message":
                "Queue information updated successfully",

            "department":
                data.department,

            "queue_data": {

                "patients_waiting":
                    data.patients_waiting,

                "doctors_available":
                    data.doctors_available,

                "emergency_cases":
                    data.emergency_cases,

                "avg_consultation_time":
                    data.avg_consultation_time

            }

        }


    except Exception as e:

        connection.rollback()

        return {

            "success": False,

            "message":
                "Queue update failed",

            "error":
                str(e)

        }

    finally:

        cursor.close()
        connection.close()


# ==========================================
# GET QUEUE FOR ONE DEPARTMENT
# ==========================================

@app.get("/queue/{department}")
def get_queue(department: str):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            SELECT
                d.department_name,
                q.patients_waiting,
                q.doctors_available,
                q.emergency_cases,
                q.avg_consultation_time,
                q.updated_at

            FROM departments d

            LEFT JOIN queue_data q
            ON d.department_id = q.department_id

            WHERE d.department_name = %s
            """,
            (department,)
        )

        row = cursor.fetchone()


        if row is None:

            return {

                "success": False,

                "message":
                    "Department not found"

            }


        return {

            "success": True,

            "department":
                row[0],

            "queue_data": {

                "patients_waiting":
                    row[1] if row[1] is not None else 0,

                "doctors_available":
                    row[2] if row[2] is not None else 0,

                "emergency_cases":
                    row[3] if row[3] is not None else 0,

                "avg_consultation_time":
                    row[4] if row[4] is not None else 0,

                "updated_at":
                    str(row[5]) if row[5] else None

            }

        }

    finally:

        cursor.close()
        connection.close()


# ==========================================
# GET ALL QUEUES + ML PREDICTIONS
# ==========================================

@app.get("/all-queues")
def get_all_queues():

    connection = get_connection()
    cursor = connection.cursor()

    try:

        cursor.execute(
            """
            SELECT
                d.department_name,
                q.patients_waiting,
                q.doctors_available,
                q.emergency_cases,
                q.avg_consultation_time

            FROM departments d

            LEFT JOIN queue_data q

            ON d.department_id = q.department_id

            ORDER BY d.department_id
            """
        )

        rows = cursor.fetchall()

        departments = {}


        for row in rows:

            department = row[0]

            patients_waiting = (
                row[1] if row[1] is not None else 0
            )

            doctors_available = (
                row[2] if row[2] is not None else 0
            )

            emergency_cases = (
                row[3] if row[3] is not None else 0
            )

            avg_consultation_time = (
                row[4] if row[4] is not None else 10
            )


            # ==================================
            # ML INPUT
            # ==================================

            input_data = pd.DataFrame([{

                "day_of_week":
                    "Monday",

                "hour":
                    10,

                "department":
                    department,

                "patients_waiting":
                    patients_waiting,

                "doctors_available":
                    doctors_available,

                "emergency_cases":
                    emergency_cases,

                "avg_consultation_time":
                    avg_consultation_time

            }])


            # ==================================
            # ML PREDICTION
            # ==================================

            prediction = model.predict(
                input_data
            )

            waiting_time = float(
                prediction[0]
            )


            # ==================================
            # QUEUE STATUS
            # ==================================

            if waiting_time <= 30:

                queue_status = "LOW"

            elif waiting_time <= 60:

                queue_status = "MODERATE"

            else:

                queue_status = "HIGH"


            departments[department] = {

                "patients_waiting":
                    patients_waiting,

                "doctors_available":
                    doctors_available,

                "emergency_cases":
                    emergency_cases,

                "avg_consultation_time":
                    avg_consultation_time,

                "predicted_waiting_time":
                    round(waiting_time, 2),

                "queue_status":
                    queue_status

            }


        # ==================================
        # TOTALS
        # ==================================

        total_patients = sum(
            item["patients_waiting"]
            for item in departments.values()
        )

        total_doctors = sum(
            item["doctors_available"]
            for item in departments.values()
        )

        total_emergency = sum(
            item["emergency_cases"]
            for item in departments.values()
        )


        return {

            "success": True,

            "total_patients_waiting":
                total_patients,

            "total_doctors_available":
                total_doctors,

            "total_emergency_cases":
                total_emergency,

            "departments":
                departments

        }


    finally:

        cursor.close()
        connection.close()


# ==========================================
# PATIENT WAITING TIME PREDICTION
# ==========================================

@app.post("/predict")
def predict_waiting_time(data: PatientData):

    connection = get_connection()
    cursor = connection.cursor()

    try:

        # Get department queue from database

        cursor.execute(
            """
            SELECT
                q.patients_waiting,
                q.doctors_available,
                q.emergency_cases,
                q.avg_consultation_time

            FROM departments d

            JOIN queue_data q

            ON d.department_id = q.department_id

            WHERE d.department_name = %s
            """,
            (data.department,)
        )

        queue = cursor.fetchone()


        if queue is None:

            return {

                "success": False,

                "message":
                    "Queue data not found for department"

            }


        patients_waiting = queue[0]
        doctors_available = queue[1]
        emergency_cases = queue[2]
        avg_consultation_time = queue[3]


        # ==================================
        # ML INPUT
        # ==================================

        input_data = pd.DataFrame([{

            "day_of_week":
                data.day_of_week,

            "hour":
                data.hour,

            "department":
                data.department,

            "patients_waiting":
                patients_waiting,

            "doctors_available":
                doctors_available,

            "emergency_cases":
                emergency_cases,

            "avg_consultation_time":
                avg_consultation_time

        }])


        # ==================================
        # PREDICT
        # ==================================

        prediction = model.predict(
            input_data
        )

        waiting_time = float(
            prediction[0]
        )


        # ==================================
        # STATUS
        # ==================================

        if waiting_time <= 30:

            queue_status = "LOW"

        elif waiting_time <= 60:

            queue_status = "MODERATE"

        else:

            queue_status = "HIGH"


        return {

            "success": True,

            "predicted_waiting_time":
                round(waiting_time, 2),

            "queue_status":
                queue_status,

            "department":
                data.department,

            "patients_waiting":
                patients_waiting,

            "doctors_available":
                doctors_available,

            "emergency_cases":
                emergency_cases

        }


    finally:

        cursor.close()
        connection.close()