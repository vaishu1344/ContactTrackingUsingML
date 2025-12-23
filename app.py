import streamlit as st
import pickle
import pandas as pd
from fpdf import FPDF
from datetime import datetime
import base64

# Load the trained model
model = pickle.load(open("model.pkl", "rb"))

# App title
st.title("Contact Tracing Risk Prediction System")
st.markdown("---")

# User input section
st.header("🧾 Enter Contact Details")

contact_duration = st.number_input("Contact Duration (in seconds)", min_value=0)
distance = st.number_input("Distance (in meters)", min_value=0.0, step=0.1)
mask_usage = st.selectbox("Was a mask used?", ["Yes", "No"])
risk_score = st.slider("Risk Score (0.0 to 1.0)", 0.0, 1.0, step=0.01)

# Convert mask usage to binary
mask_binary = 1 if mask_usage == "Yes" else 0

# Predict button
if st.button("🔍 Predict Risk"):

    # Prepare input for prediction
    input_df = pd.DataFrame([{
        "contact_duration": contact_duration,
        "distance": distance,
        "mask_usage": mask_binary,
        "risk_score": risk_score
    }])

    prediction = model.predict(input_df)[0]
    result = "High Risk" if prediction == 1 else "Low Risk"
    st.success(f"🩺 Prediction: *{result}*")

    # Create PDF Report
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Arial", size=12)
    pdf.cell(200, 10, txt="Contact Tracing Risk Report", ln=True, align="C")
    pdf.cell(200, 10, txt=f"Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True, align="C")
    pdf.ln(10)
    pdf.cell(200, 10, txt=f"Contact Duration: {contact_duration} seconds", ln=True)
    pdf.cell(200, 10, txt=f"Distance: {distance} meters", ln=True)
    pdf.cell(200, 10, txt=f"Mask Usage: {mask_usage}", ln=True)
    pdf.cell(200, 10, txt=f"Risk Score: {risk_score}", ln=True)
    pdf.cell(200, 10, txt=f"Prediction: {result}", ln=True)

    # Save and encode PDF
    pdf_file_name = "contact_tracing_report.pdf"
    pdf.output(pdf_file_name)

    with open(pdf_file_name, "rb") as f:
        base64_pdf = base64.b64encode(f.read()).decode('utf-8')

    # PDF download button
    download_button = f'<a href="data:application/pdf;base64,{base64_pdf}" download="{pdf_file_name}">📥 Click to Download PDF Report</a>'
    st.markdown(download_button, unsafe_allow_html=True)