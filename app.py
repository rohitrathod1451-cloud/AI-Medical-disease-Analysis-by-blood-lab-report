from flask import Flask, render_template, request
import pickle
import numpy as np
import pdfplumber
import re

app = Flask(__name__)

#Load trained ML model
model = pickle.load(open("model.pkl", "rb"))

def extract_values(text):

    text = text.replace("\n", " ").lower()
    text = text.replace(",", "")

    def find_value(keywords, default):
        for keyword in keywords:

            # flexible pattern
            pattern = rf"{keyword}.*?(\d+\.?\d*)"

            match = re.search(pattern, text)

            if match:
                try:
                    return float(match.group(1))
                except:
                    return default

        return default
    DEFAULT = {
        "hb": 13.5,
        "wbc": 7500,
        "platelets": 250000,
        "glucose": 100,
        "cholesterol": 180,
        "creatinine": 1.0
    }
    # Hemoglobin
    hemoglobin = find_value([
        "hemoglobin", "haemoglobin", "hb", "hgb","hemoglobin", "haemoglobin", "hb", "hgb","Hemoglobin (Hb)"
    ],DEFAULT["hb"])

    # WBC
    wbc = find_value([
        "wbc", "wbc count", "white blood cell", "tlc","wbc", "wbc count", "white blood cell","WBC Count (Total)","WBC Count","WBC"
    ],DEFAULT["wbc"]),

    # Platelets
    platelets = find_value([
        "platelet", "platelet count", "plt","platelet", "platelet count", "platelets","Platelet Count","Platelet ","Platelets","Platelet Count"
    ],DEFAULT["platelets"])

    # Glucose
    glucose = find_value([
        "glucose", "blood sugar", "fasting glucose","glucose", "glucose count", "blood sugar", "fasting glucose","Glucose (Fasting) ","Glucose"
    ],DEFAULT["glucose"])

    # Cholesterol
    cholesterol = find_value([
        "cholesterol", "total cholesterol","cholesterol", "total cholesterol", "cholesterol level","Cholesterol ","Cholesterol"
    ],DEFAULT["cholesterol"])

    # Creatinine
    creatinine = find_value([
        "creatinine", "serum creatinine","creatinine", "serum creatinine","Creatinine "
    ],DEFAULT["creatinine"])

    return [hemoglobin, wbc, platelets, glucose, cholesterol, creatinine]

@app.route("/")
def home():
    return render_template("index.html")


@app.route("/predict", methods=["POST"])
def predict():

    file = request.files["file"]

    # Extract text from PDF
    text = ""
    with pdfplumber.open(file) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text

    
    print("\n===== PDF TEXT (Preview) =====\n")
    print(text[:500])

    # Extract lab values
    lab_values = extract_values(text)

   
    print("Extracted Values:", lab_values)

    # Warning if something missing
    if 0 in lab_values:
        print("⚠ Warning: Some values not detected correctly!")

    # Convert to numpy format
    lab_values = extract_values(text)

    print("Raw lab_values:", lab_values)

    clean_values = []

    for v in lab_values:
        if isinstance(v, (list, tuple)):
            v = v[0] if len(v) > 0 else 0

        try:
            v = float(v)
        except:
            v = 0

        clean_values.append(v)

    print("Clean values:", clean_values)

    data = np.array([clean_values], dtype=float)

    prediction = model.predict(data)

    # Predict disease
    

    return render_template("index.html",
                           result=f"Predicted Disease: {prediction[0]}",
                           values=lab_values)


if __name__ == "__main__":
    app.run(debug=True)