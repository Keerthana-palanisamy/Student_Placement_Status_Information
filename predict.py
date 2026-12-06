import os
import joblib
import numpy as np


BASE_DIR = os.path.dirname(
    os.path.abspath(__file__)
)

MODEL_PATH = os.path.join(
    BASE_DIR,
    "ml",
    "placement_model.pkl"
)

SCALER_PATH = os.path.join(
    BASE_DIR,
    "ml",
    "scaler.pkl"
)


def predict_placement(
    cgpa,
    tenth_percentage,
    twelfth_percentage,
    arrears,
    projects,
    aptitude_score,
    resume_score
):

    model = joblib.load(
        MODEL_PATH
    )

    scaler = joblib.load(
        SCALER_PATH
    )

    features = np.array([[
        float(cgpa),
        float(tenth_percentage),
        float(twelfth_percentage),
        int(arrears),
        int(projects),
        float(aptitude_score),
        float(resume_score)
    ]])

    features_scaled = scaler.transform(
        features
    )

    prediction = model.predict(
        features_scaled
    )[0]

    probability = model.predict_proba(
        features_scaled
    )[0][1]

    percentage = round(
        probability * 100,
        2
    )

    if prediction == 1:
        status = "High Placement Probability"
    else:
        status = "Low Placement Probability"

    return status, percentage