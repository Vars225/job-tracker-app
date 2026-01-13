# app.py
import streamlit as st
import requests
import pandas as pd

# Backend URL
try:
    API_URL = st.secrets["API_URL"]
except FileNotFoundError:
    st.error("Secrets file not found! Make sure .streamlit/secrets.toml exists.")
    st.stop()

st.title("🚀 Smart Job Tracker & Matcher")

# Sidebar Menu
menu = st.sidebar.selectbox("Menu", ["Dashboard", "Add Job", "Resume Matcher"])

# --- PAGE 1: ADD JOB ---
if menu == "Add Job":
    st.header("Add a New Job Application")
    col1, col2 = st.columns(2)
    company = col1.text_input("Company Name")
    role = col2.text_input("Job Role")
    status = st.selectbox("Status", ["Applied", "Interview", "Offer", "Rejected"])
    jd = st.text_area("Job Description (Paste here)")
    
    if st.button("Save Job"):
        payload = {"company": company, "role": role, "status": status, "description": jd}
        res = requests.post(f"{API_URL}/add_job/", json=payload)
        if res.status_code == 200:
            st.success("Job Saved Successfully!")
        else:
            st.error("Error saving job")

# --- PAGE 2: DASHBOARD ---
elif menu == "Dashboard":
    st.header("Your Applications")
    res = requests.get(f"{API_URL}/get_jobs/")
    if res.status_code == 200:
        data = res.json()
        if data:
            # Convert to DataFrame for better look
            df = pd.DataFrame(data, columns=["ID", "Company", "Role", "Status", "Description"])
            st.dataframe(df)
            
            # Simple Chart
            st.subheader("Application Status")
            status_count = df['Status'].value_counts()
            st.bar_chart(status_count)
        else:
            st.info("No jobs added yet.")

# --- PAGE 3: RESUME MATCHER ---
elif menu == "Resume Matcher":
    st.header("Check Resume Compatibility")
    
    col1, col2 = st.columns(2)
    resume_text = col1.text_area("Paste Your Resume Text", height=200)
    job_desc = col2.text_area("Paste Job Description", height=200)
    
    if st.button("Check Match Score"):
        if resume_text and job_desc:
            payload = {"resume_text": resume_text, "job_description": job_desc}
            res = requests.post(f"{API_URL}/match_resume/", json=payload)
            
            if res.status_code == 200:
                score = res.json()['match_score']
                st.metric(label="Match Percentage", value=f"{score}%")
                
                if score > 70:
                    st.success("Great Match! Apply Yu can apply.")
                elif score > 40:
                    st.warning("Average Match. You need to add more keywords.")
                else:
                    st.error("Poor Match. Modify your Resume.")
        else:
            st.warning("Please enter both texts.")