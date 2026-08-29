import pandas as pd
import numpy as np

# Make the random data reproducible
np.random.seed(42)

# Number of records
num_records = 10000

# Generate dates
dates = pd.date_range(
    start="2026-01-01",
    end="2026-06-30",
    periods=num_records
)

# Departments
departments = np.random.choice(
    ["General Medicine", "Cardiology", "Orthopedics", "Pediatrics"],
    size=num_records
)

# Hour of the day
hours = np.random.randint(8, 20, num_records)

# Day of the week
day_of_week = dates.day_name()

# Number of patients waiting
patients_waiting = np.random.randint(1, 51, num_records)

# Number of doctors available
doctors_available = np.random.randint(1, 6, num_records)

# Emergency cases
emergency_cases = np.random.randint(0, 6, num_records)

# Average consultation time
avg_consultation_time = np.random.randint(5, 21, num_records)

# Calculate waiting time
waiting_time = (
    patients_waiting * avg_consultation_time / doctors_available
    + emergency_cases * 5
    + np.random.normal(0, 5, num_records)
)

# Waiting time cannot be negative
waiting_time = np.clip(waiting_time, 5, 240)

# Create DataFrame
df = pd.DataFrame({
    "date": dates,
    "day_of_week": day_of_week,
    "hour": hours,
    "department": departments,
    "patients_waiting": patients_waiting,
    "doctors_available": doctors_available,
    "emergency_cases": emergency_cases,
    "avg_consultation_time": avg_consultation_time,
    "waiting_time": waiting_time.round(2)
})

# Save dataset
df.to_csv("hospital_queue_data.csv", index=False)

print("Dataset created successfully!")
print(f"Total records: {len(df)}")
print("\nFirst 5 records:")
print(df.head())