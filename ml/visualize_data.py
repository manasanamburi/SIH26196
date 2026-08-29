import pandas as pd
import matplotlib.pyplot as plt

# Load dataset
df = pd.read_csv("hospital_queue_data.csv")


# -----------------------------------
# GRAPH 1
# Patients Waiting vs Waiting Time
# -----------------------------------

plt.figure(figsize=(8, 5))

plt.scatter(
    df["patients_waiting"],
    df["waiting_time"],
    alpha=0.3
)

plt.xlabel("Number of Patients Waiting")
plt.ylabel("Waiting Time (minutes)")
plt.title("Patients Waiting vs Waiting Time")

plt.show()


# -----------------------------------
# GRAPH 2
# Department vs Average Waiting Time
# -----------------------------------

department_wait = (
    df.groupby("department")["waiting_time"]
    .mean()
)

plt.figure(figsize=(8, 5))

department_wait.plot(kind="bar")

plt.xlabel("Department")
plt.ylabel("Average Waiting Time (minutes)")
plt.title("Average Waiting Time by Department")

plt.xticks(rotation=30)

plt.show()


# -----------------------------------
# GRAPH 3
# Hour vs Average Waiting Time
# -----------------------------------

hour_wait = (
    df.groupby("hour")["waiting_time"]
    .mean()
)

plt.figure(figsize=(8, 5))

hour_wait.plot(kind="line", marker="o")

plt.xlabel("Hour")
plt.ylabel("Average Waiting Time (minutes)")
plt.title("Average Waiting Time by Hour")

plt.grid(True)

plt.show()