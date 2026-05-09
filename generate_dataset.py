import pandas as pd
import random

data = []

for i in range(1200):   # 1000+ rows

    age = random.randint(18, 80)
    gender = random.choice([0, 1])

    hemoglobin = round(random.uniform(8, 16), 1)
    wbc = random.randint(4000, 11000)
    platelets = random.randint(150000, 450000)
    glucose = random.randint(70, 250)
    cholesterol = random.randint(120, 300)
    creatinine = round(random.uniform(0.5, 2.0), 1)

    # Disease logic
    if hemoglobin < 10:
        disease = "Anemia"
    elif glucose > 180:
        disease = "Diabetes"
    elif cholesterol > 240:
        disease = "Heart Disease"
    elif wbc > 10000:
        disease = "Infection"
    elif creatinine > 1.5:
        disease = "Kidney Disease"
    else:
        disease = "Normal"

    data.append([
        age, gender, hemoglobin, wbc,
        platelets, glucose, cholesterol,
        creatinine, disease
    ])

df = pd.DataFrame(data, columns=[
    "age","gender","hemoglobin","wbc",
    "platelets","glucose","cholesterol",
    "creatinine","disease"
])

df.to_csv("dataset.csv", index=False)

print("Dataset created successfully!")