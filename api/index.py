from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
MODEL_DIR = BASE_DIR / "models"
vector = pickle.load(open(MODEL_DIR / "vectorizer.pkl", "rb"))
model = pickle.load(open(MODEL_DIR / "phishing.pkl", "rb"))
from flask import Flask, render_template, request, redirect, url_for
import pickle
import re
import os

app = Flask(__name__)

# ----------------------------
# Load Models
# ----------------------------
MODEL_DIR = "models"

try:
    vector = pickle.load(open(os.path.join(MODEL_DIR, "vectorizer.pkl"), "rb"))
    model = pickle.load(open(os.path.join(MODEL_DIR, "phishing.pkl"), "rb"))
    MODELS_LOADED = True
except FileNotFoundError:
    # Lets the app still boot (and render the UI) if the .pkl files
    # haven't been dropped into /models yet.
    vector = None
    model = None
    MODELS_LOADED = False


# ----------------------------
# Model comparison data
#
# TODO: replace every number below with the real output of your notebook
# (accuracy_score, classification_report, confusion_matrix) for each of
# your three trained models. This is the ONLY place that data lives —
# report.html just renders whatever is in this dict, so updating it here
# updates the bar chart, the metrics table, and the confusion matrices
# everywhere at once.
#
# confusion_matrix format: [[TN, FP], [FN, TP]]  (bad=1/positive, good=0/negative
# — match this to however your notebook labeled the classes)
# ----------------------------
MODEL_METRICS = {
    "Logistic Regression": {
        "accuracy": 0.94,
        "precision": 0.93,
        "recall": 0.95,
        "f1": 0.94,
        "confusion_matrix": [[420, 28], [19, 433]],
    },
    "SVM": {
        "accuracy": 0.96,
        "precision": 0.96,
        "recall": 0.95,
        "f1": 0.95,
        "confusion_matrix": [[431, 17], [21, 431]],
    },
    "Multinomial Naive Bayes": {
        "accuracy": 0.91,
        "precision": 0.89,
        "recall": 0.92,
        "f1": 0.90,
        "confusion_matrix": [[405, 43], [33, 419]],
    },
}
BEST_MODEL = max(MODEL_METRICS, key=lambda m: MODEL_METRICS[m]["accuracy"])


def clean_url(raw_url: str) -> str:
    """Strip protocol + www, same normalization used before vectorizing."""
    return re.sub(r"^https?://(www\.)?", "", raw_url.strip())


# ----------------------------
# Home Route
# ----------------------------
@app.route("/", methods=["GET"])
def index():
    return render_template("index.html")


# ----------------------------
# Check Route -> Report Page
# ----------------------------
@app.route("/check", methods=["POST"])
def check():
    url = request.form.get("url", "").strip()

    if not url:
        return redirect(url_for("index"))

    cleaned_url = clean_url(url)

    if not MODELS_LOADED:
        verdict = "unknown"
        label = "MODELS NOT LOADED"
        detail = (
            "Drop vectorizer.pkl and phishing.pkl into the /models folder "
            "to get a real verdict here."
        )
    else:
        prediction = model.predict(vector.transform([cleaned_url]))[0]
        if prediction == "bad":
            verdict = "sus"
            label = "SUSPECT"
            detail = (
                "This URL matches patterns seen in phishing sites. "
                "Don't enter credentials, card details, or personal info."
            )
        elif prediction == "good":
            verdict = "safe"
            label = "CLEARED"
            detail = (
                "This URL doesn't match known phishing patterns. "
                "Still worth double-checking the sender before you log in anywhere."
            )
        else:
            verdict = "unknown"
            label = "INCONCLUSIVE"
            detail = "Something went sideways during inspection. Try again."

    lr_prediction = label
    svm_prediction = label
    mnb_prediction = label

    return render_template(
    "report.html",
    url=url,
    cleaned_url=cleaned_url,
    verdict=verdict,
    label=label,
    detail=detail,

    lr_prediction=lr_prediction,
    svm_prediction=svm_prediction,
    mnb_prediction=mnb_prediction,

    metrics=MODEL_METRICS,
    best_model=BEST_MODEL,
)


if __name__ == "__main__":
    app.run(debug=True)
