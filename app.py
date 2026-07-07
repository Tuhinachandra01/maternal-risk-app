import streamlit as st
import joblib
import pandas as pd

# Load the trained model from the file. This only happens once when the app starts.
model = joblib.load("model.pkl")

# --- Page setup ---
st.set_page_config(page_title="Maternal Health Risk Predictor", page_icon="🩺", layout="centered")

# --- Custom styling (colors, rounded cards, spacing) ---
# This block injects a bit of CSS (styling code) into the page.
# You don't need to understand CSS deeply — just know it's controlling
# how the result boxes and header look.
st.markdown("""
<style>
.result-card {
    padding: 28px;
    border-radius: 16px;
    text-align: center;
    margin-top: 10px;
    margin-bottom: 10px;
}
.high-risk {
    background-color: #FDE2E2;
    border: 2px solid #EF4444;
}
.mid-risk {
    background-color: #FEF3C7;
    border: 2px solid #F59E0B;
}
.low-risk {
    background-color: #DCFCE7;
    border: 2px solid #22C55E;
}
.result-title {
    font-size: 34px;
    font-weight: 700;
    margin-bottom: 8px;
}
.result-sub {
    font-size: 17px;
}
.subtitle {
    color: #6B7280;
    font-size: 16px;
    margin-bottom: 20px;
}
</style>
""", unsafe_allow_html=True)

# --- Header ---
st.markdown("# 🩺 Maternal Health Risk Predictor")
st.markdown('<p class="subtitle">Enter the patient\'s vital signs, then click <b>Predict</b> to see the risk level.</p>', unsafe_allow_html=True)

# --- Input boxes, arranged in two neat columns ---
col1, col2 = st.columns(2)

with col1:
    age = st.number_input("Age (years)", min_value=0, max_value=120, value=25, step=1)
    diastolic_bp = st.number_input("Diastolic BP (mmHg)", min_value=0, max_value=200, value=80, step=1)
    body_temp = st.number_input("Body Temperature (°F)", min_value=80.0, max_value=115.0, value=98.0, step=0.1)

with col2:
    systolic_bp = st.number_input("Systolic BP (mmHg)", min_value=0, max_value=300, value=120, step=1)
    bs = st.number_input("Blood Sugar (BS, mmol/L)", min_value=0.0, max_value=30.0, value=7.0, step=0.1)
    heart_rate = st.number_input("Heart Rate (bpm)", min_value=0, max_value=250, value=75, step=1)

st.write("")  # a little breathing room before the button

# --- Sanity check function ---
def find_problems(age, systolic_bp, diastolic_bp, bs, body_temp, heart_rate):
    problems = []
    if age < 10 or age > 90:
        problems.append(f"Age of {age} is outside a plausible range (10-90 years).")
    if systolic_bp < 60 or systolic_bp > 250:
        problems.append(f"Systolic BP of {systolic_bp} mmHg is outside a plausible range (60-250).")
    if diastolic_bp < 40 or diastolic_bp > 150:
        problems.append(f"Diastolic BP of {diastolic_bp} mmHg is outside a plausible range (40-150).")
    if systolic_bp <= diastolic_bp:
        problems.append("Systolic BP should be higher than Diastolic BP.")
    if bs < 2 or bs > 25:
        problems.append(f"Blood Sugar of {bs} mmol/L is outside a plausible range (2-25).")
    if body_temp < 90 or body_temp > 110:
        problems.append(f"Body Temperature of {body_temp}°F is outside a plausible range (90-110).")
    if heart_rate < 30 or heart_rate > 200:
        problems.append(f"Heart Rate of {heart_rate} bpm is outside a plausible range (30-200).")
    return problems

# --- Predict button (centered, full width) ---
predict_clicked = st.button("🔍 Predict", use_container_width=True)

if predict_clicked:
    problems = find_problems(age, systolic_bp, diastolic_bp, bs, body_temp, heart_rate)

    if problems:
        st.warning("⚠️ Please double-check the following before we can predict:")
        for p in problems:
            st.write(f"- {p}")
    else:
        input_data = pd.DataFrame([{
            "Age": age,
            "SystolicBP": systolic_bp,
            "DiastolicBP": diastolic_bp,
            "BS": bs,
            "BodyTemp": body_temp,
            "HeartRate": heart_rate
        }])

        prediction = model.predict(input_data)[0]

        # Also grab the model's confidence for a little extra polish
        probs = model.predict_proba(input_data)[0]
        confidence = max(probs) * 100

        if prediction == "high risk":
            st.markdown(f"""
            <div class="result-card high-risk">
                <div class="result-title">🔴 HIGH RISK</div>
                <div class="result-sub">Confidence: {confidence:.0f}%</div>
                <div class="result-sub"><b>Recommendation:</b> Follow-up within 24-48 hours.</div>
            </div>
            """, unsafe_allow_html=True)
        elif prediction == "mid risk":
            st.markdown(f"""
            <div class="result-card mid-risk">
                <div class="result-title">🟡 MID RISK</div>
                <div class="result-sub">Confidence: {confidence:.0f}%</div>
                <div class="result-sub"><b>Recommendation:</b> Follow-up within 1-2 weeks.</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="result-card low-risk">
                <div class="result-title">🟢 LOW RISK</div>
                <div class="result-sub">Confidence: {confidence:.0f}%</div>
                <div class="result-sub"><b>Recommendation:</b> Routine follow-up at next scheduled visit.</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("---")
    st.caption("This tool provides decision support only and is not a medical diagnosis. "
               "Please consult a qualified healthcare provider.")