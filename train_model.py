import os
import numpy as np
import pandas as pd

from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score

import joblib


# -----------------------------------------
# PATH
# -----------------------------------------

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

ML_DIR = os.path.join(BASE_DIR, "ml")

os.makedirs(ML_DIR, exist_ok=True)


MODEL_PATH = os.path.join(
    ML_DIR,
    "placement_model.pkl"
)

SCALER_PATH = os.path.join(
    ML_DIR,
    "scaler.pkl"
)


# -----------------------------------------
# SAMPLE TRAINING DATA
# -----------------------------------------

np.random.seed(42)

data = []

for i in range(500):

    cgpa = np.round(np.random.uniform(5.0, 10.0), 2)

    tenth = np.round(
        np.random.uniform(50, 100),
        2
    )

    twelfth = np.round(
        np.random.uniform(50, 100),
        2
    )

    arrears = np.random.randint(0, 6)

    projects = np.random.randint(0, 6)

    aptitude = np.round(
        np.random.uniform(40, 100),
        2
    )

    resume = np.round(
        np.random.uniform(40, 100),
        2
    )

    # Score used only for creating training labels
    score = (
        cgpa * 7
        + tenth * 0.12
        + twelfth * 0.10
        + aptitude * 0.08
        + resume * 0.05
        + projects * 2
        - arrears * 6
    )

    placement = 1 if score >= 90 else 0

    data.append([
        cgpa,
        tenth,
        twelfth,
        arrears,
        projects,
        aptitude,
        resume,
        placement
    ])


columns = [
    "cgpa",
    "tenth_percentage",
    "twelfth_percentage",
    "arrears",
    "projects",
    "aptitude_score",
    "resume_score",
    "placement"
]


df = pd.DataFrame(
    data,
    columns=columns
)


# -----------------------------------------
# FEATURES AND TARGET
# -----------------------------------------

X = df[
    [
        "cgpa",
        "tenth_percentage",
        "twelfth_percentage",
        "arrears",
        "projects",
        "aptitude_score",
        "resume_score"
    ]
]

y = df["placement"]


# -----------------------------------------
# TRAIN TEST SPLIT
# -----------------------------------------

X_train, X_test, y_train, y_test = train_test_split(
    X,
    y,
    test_size=0.20,
    random_state=42,
    stratify=y
)


# -----------------------------------------
# SCALING
# -----------------------------------------

scaler = StandardScaler()

X_train_scaled = scaler.fit_transform(X_train)

X_test_scaled = scaler.transform(X_test)


# -----------------------------------------
# MODEL
# -----------------------------------------

model = LogisticRegression(
    max_iter=1000,
    random_state=42
)

model.fit(
    X_train_scaled,
    y_train
)


# -----------------------------------------
# ACCURACY
# -----------------------------------------

y_pred = model.predict(
    X_test_scaled
)

accuracy = accuracy_score(
    y_test,
    y_pred
)


print("--------------------------------")
print("Student Placement ML Model")
print("--------------------------------")

print(
    f"Model Accuracy: {accuracy * 100:.2f}%"
)


# -----------------------------------------
# SAVE MODEL
# -----------------------------------------

joblib.dump(
    model,
    MODEL_PATH
)

joblib.dump(
    scaler,
    SCALER_PATH
)


print()
print("Model saved successfully.")
print("Location:", MODEL_PATH)
print("Scaler saved successfully.")
print("Location:", SCALER_PATH)