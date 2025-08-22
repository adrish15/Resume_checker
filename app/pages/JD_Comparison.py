import sys
import os

# Add the parent folder to sys.path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

print(sys.path)

import PyPDF2
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import json
from prompt_factory import *
import streamlit as st
import plotly.graph_objects as go

st.set_page_config(page_title="JD–Resume Match", layout="wide")

# Dummy resume text storage
if "resume_text" not in st.session_state:
    st.session_state.resume_text = ""

if "jd_text" not in st.session_state:
    st.session_state.jd_text = ""

def read_pdf_text(file):
            num_pages=0
            # Let's store the contents in text string
            text = ""
            pdf_reader = PyPDF2.PdfReader(file)
            num_pages=len(pdf_reader.pages)
            for page in pdf_reader.pages:
                text += page.extract_text()

            if not text.strip():
                print("Warning: No text extracted from PDF!")
            else:
                print(f"Successfully read PDF - extracted {len(text)} characters")
            cleaned = text.replace('\n', ' ').replace('  ', ' ')
            return cleaned.strip(),num_pages

# function to plot donut
def plot_donut(section, score):
                main_color = "#41a48a" if score >= 50 else "#ff4d4d"   # green / red
                fig = go.Figure(go.Pie(
                    values=[score, 100 - score],
                    labels=["Score", "Remaining"],
                    hole=0.6,
                    marker=dict(colors=[main_color, "#c6c3c3"]),
                    textinfo="none"
                ))
                fig.update_layout(
                    showlegend=False,
                    margin=dict(t=10, b=10, l=10, r=10),
                    height=250,
                    annotations=[dict(text=f"{score}%", x=0.5, y=0.5, font_size=20, showarrow=False)]
                )
                # st.subheader(f"📝 {section}")
                st.plotly_chart(fig, use_container_width=True, key=f"donut_{section}")


st.title("⚛️ AI-Powered Resume and JD Comparison")
st.write("Upload the Job description and get comparative analysis with the resume.")

# ---------- FILE UPLOAD -------------
col1,col2=st.columns(2)
with col1:
    uploaded_file_jd = st.file_uploader("📤 Upload the JD (PDF only)", type=["pdf"])
    if uploaded_file_jd is not None:
        # Show success message
        st.success("✅ File uploaded successfully!")
        st.session_state.jd_text = uploaded_file_jd.name  # Store the file name in session state
        # Optional: Display file name
        st.write("Filename:", uploaded_file_jd.name)

with col2:
    uploaded_file_resume = st.file_uploader("📤 Upload the Resume (PDF only)", type=["pdf"])
    if uploaded_file_resume is not None:
        st.session_state.resume_text = uploaded_file_resume.name  # Store the file name in session state
        # Show success message
        st.success("✅ File uploaded successfully!")

        # Optional: Display file name
        st.write("Filename:", uploaded_file_resume.name)

st.markdown("---")

if uploaded_file_jd is not None and uploaded_file_resume is not None:

    if st.button("🧠 Get AI Powered Comparison insights"):
        resume_text = st.session_state.resume_text
        jd_text = st.session_state.jd_text

        if resume_text=="" or jd_text=="":
            st.warning("Please upload the files first.")
        else:
            with st.spinner("Evaluating resume..."):
                # Read the PDF text
                jd_text,pno_jd = read_pdf_text(uploaded_file_jd)
                resume_text,pno_resume = read_pdf_text(uploaded_file_resume)
                #import when needed
                from llm_compute import evaluate_jd

                output = evaluate_jd(resume_text, jd_text)
                evaluation = json.loads(output.model_dump_json(indent=2))

                # Overall Match
                st.subheader("Overall Match Score")
                plot_donut("Overall Match", evaluation["overall_match_score"])
                st.info(evaluation["Executive_Summary"])

                st.markdown("---")
                # Sectional Info
                sections = {
                    "Skills Comparison": evaluation["Skills_Comparison"],
                    "Experience Required": evaluation["Experience_Required_Comparison"],
                    "Job Role Alignment": evaluation["Job_Role_Alignment"],
                    "Education Comparison": evaluation["Education_Comparison"],
                    "Software Tools Proficiency": evaluation["Software_Tools_Proficiency_Comparison"],
                }

                section_items = list(sections.items())

                # Display two sections per row
                for i in range(0, len(section_items), 2):
                    cols = st.columns(2)
                    for j, col in enumerate(cols):
                        if i + j < len(section_items):
                            title, sec = section_items[i + j]
                            with col:
                                st.subheader(f"{title}")
                                plot_donut(title, round((sec["score"]/10)*100,2))
                                st.info("**Feedback:**")
                                st.write(sec["feedback"])
                                st.info("**Updates:**")
                                st.write(sec["updates"])