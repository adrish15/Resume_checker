import streamlit as st
import plotly.graph_objects as go
import PyPDF2
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(page_title="Resume Evaluator", layout="wide")

# ---------- BANNER -------------
st.markdown(
    """
    <div style="text-align: center;">
        <img src="https://www.myperfectresume.com/wp-content/uploads/2025/02/ats-resume-checker-hero.png" width="600">
    </div>
    """,
    unsafe_allow_html=True
)    # Add a custom banner/logo if you want

st.title("🤖 AI Resume Evaluator")
st.write("Upload your resume and get a breakdown of your strengths by section.")

# ---------- FILE UPLOAD -------------
uploaded_file = st.file_uploader("📤 Upload your resume (PDF only)", type=["pdf"])

# Dummy resume text storage
if "resume_text" not in st.session_state:
    st.session_state.resume_text = ""

# ---------- DONUT CHARTS PER SECTION ----------
def plot_donut(section, score):
    main_color = "#41a48a" if score >= 50 else "#ff4d4d"   # green / red
    fig = go.Figure(go.Pie(
        values=[score, 100 - score],
        labels=["Score", "Remaining"],
        hole=0.6,
        marker=dict(colors=[main_color, "#e0e0e0"]),
        textinfo="none"
    ))
    fig.update_layout(
        showlegend=False,
        margin=dict(t=10, b=10, l=10, r=10),
        height=250,
        annotations=[dict(text=f"{score}%", x=0.5, y=0.5, font_size=20, showarrow=False)]
    )
    st.subheader(f"📝 {section}")
    st.plotly_chart(fig, use_container_width=True, key=f"donut_{section}")

#----- plot gauge-------
def plot_gauge(section, score):
    """
    section: str -> title text for the gauge
    score: float -> percentage score (0–100)
    """
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=score,
        number={'suffix': "%", 'font': {'size': 60}},
        title={'text': section, 'font': {'size': 20}},
        gauge={
            'axis': {'range': [0, 100]},
            'bar': {'color': "#00cc96"},
            'steps': [
                {'range': [0, 50], 'color': "#ffcccc"},
                {'range': [50, 75], 'color': "#ffe699"},
                {'range': [75, 100], 'color': "#c6efce"}
            ],
            'threshold': {
                'line': {'color': "red", 'width': 4},
                'thickness': 0.75,
                'value': score
            }
        }
    ))
    st.plotly_chart(fig, use_container_width=True, key=f"gauge_{section}")


if uploaded_file is not None:
    # Show success message
    st.success("✅ File uploaded successfully!")

    # Optional: Display file name
    st.write("Filename:", uploaded_file.name)
    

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

    # Call the function to read pdf
    st.session_state.resume_text,pno = read_pdf_text(uploaded_file)

    # Evaluate
    if st.button("🧠 Get AI Insights"):
        resume_text = st.session_state.resume_text

        if not resume_text:
            st.warning("Please read the file first.")
        else:
            #import only when needed
            from llm_compute import evaluate_resume

            with st.spinner("Evaluating resume..."):
                evaluation = evaluate_resume(resume_text)

            st.success("✅ Evaluation completed!")

            # ---------- OVERALL SCORE ----------
            st.markdown("---")
            st.subheader("🌟 Overall Evaluation")

            score=round((evaluation.overall_score/10)*100,4)
            plot_gauge("Overall Score %", score)

            st.markdown("---")

            plot_donut("Summary", (evaluation.summary.score/10)*100)
            st.write(f"**Feedback:** {evaluation.summary.feedback}")
            st.write(f"**Suggested Updates:** {evaluation.summary.updates}")

            plot_donut("Education", (evaluation.education.score/10)*100)
            st.write(f"**Feedback:** {evaluation.education.feedback}")
            st.write(f"**Suggested Updates:** {evaluation.education.updates}")

            plot_donut("Experience", (evaluation.professional_experience.score/10*100))
            st.write(f"**Feedback:** {evaluation.professional_experience.feedback}")
            st.write(f"**Suggested Updates:** {evaluation.professional_experience.updates}")

            plot_donut("Skills", (evaluation.skills.score/10)*100)
            st.write(f"**Feedback:** {evaluation.skills.feedback}")
            st.write(f"**Suggested Updates:** {evaluation.skills.updates}")

            plot_donut("Certifications", (evaluation.certification.score/10)*100)
            st.write(f"**Feedback:** {evaluation.certification.feedback}")
            st.write(f"**Suggested Updates:** {evaluation.certification.updates}")

            
