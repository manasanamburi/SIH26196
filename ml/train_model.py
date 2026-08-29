import pandas as pd
import joblib
from sklearn.model_selection import train_test_split
from sklearn.compose import ColumnTransformer
from sklearn.preprocessing import OneHotEncoder
from sklearn.ensemble import RandomForestRegressor
from sklearn.pipeline import Pipeline
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score


# 1. Load dataset
df = pd.read_csv("hospital_queue_data.csv")


# 2. Select input features
X = df[
    [
        "day_of_week",
        "hour",
        "department",
        "patients_waiting",
        "doctors_available",
        "emergency_cases",
        "avg_consultation_time"
    ]
]


# 3. Select target
y = df["waiting_time"]


# 4. Identify categorical columns
categorical_features = [
    "day_of_week",
    "department"
]


# 5. Identify numerical columns
numerical_features = [
    "hour",
    "patients_waiting",
    "doctors_available",
    "emergency_cases",
    "avg_consultation_time"
]


# 6. Convert categorical data into numbers
preprocessor = ColumnTransformer(
    transformers=[
        (
            "categorical",
            OneHotEncoder(handle_unknown="ignore"),
            categorical_features
        )
    ],
    remainder="passthrough"
)


# 7. Create ML model
model = RandomForestRegressor(
    n_estimators=100,
    random_state=42
)


# 8. Create pipeline
pipeline = Pipeline(
    steps=[
        ("preprocessor", preprocessor),
        ("model", model)
    ]
)


# 9. Split data
X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.2,
    random_state=42
)


# 10. Train model
pipeline.fit(X_train, y_train)


# 11. Make predictions
y_pred = pipeline.predict(X_test)


# 12. Evaluate model
mae = mean_absolute_error(y_test, y_pred)
mse = mean_squared_error(y_test, y_pred)
rmse = mse ** 0.5
r2 = r2_score(y_test, y_pred)


print("MODEL PERFORMANCE")
print("---------------------------")
print(f"MAE  : {mae:.2f} minutes")
print(f"RMSE : {rmse:.2f} minutes")
print(f"R²   : {r2:.2f}")
# 13. Make a prediction for a new hospital situation

new_patient_data = pd.DataFrame({
    "day_of_week": ["Monday"],
    "hour": [10],
    "department": ["General Medicine"],
    "patients_waiting": [20],
    "doctors_available": [2],
    "emergency_cases": [1],
    "avg_consultation_time": [10]
})

predicted_waiting_time = pipeline.predict(new_patient_data)

print("\nNEW PREDICTION")
print("---------------------------")
print(f"Predicted waiting time: {predicted_waiting_time[0]:.2f} minutes")
# Save the trained model
joblib.dump(pipeline, "queue_model.pkl")

print("\nModel saved successfully!")