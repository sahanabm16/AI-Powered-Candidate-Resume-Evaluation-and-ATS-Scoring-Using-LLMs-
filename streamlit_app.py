import streamlit as st
import requests
import pandas as pd
import plotly.graph_objects as go

API_URL = "http://localhost:8000"

st.title("ATS Resume Matcher Dashboard")

# Sidebar navigation
pages = ["Upload Files", "Results Table", "Candidate Details", "Export & Tips"]
selected_page = st.sidebar.radio("Navigate", pages)

if selected_page == "Upload Files":
    # Step 1: Upload Job Description
    st.header("Step 1: Upload Job Description")
    jd_file = st.file_uploader("Select Job Description (PDF/DOCX/TXT)", type=["pdf", "docx", "txt"])
    if st.button("Upload JD") and jd_file:
        resp = requests.post(
            f"{API_URL}/upload_jd/",
            files={"jd_file": jd_file},
            data={"title": jd_file.name}
        )
        jd_id = resp.json()["jd_id"]
        st.session_state["jd_id"] = jd_id
        st.success(f"Uploaded JD: {jd_id}")

    # Step 2: Upload Resumes
    st.header("Step 2: Upload Resumes")
    resume_files = st.file_uploader("Upload candidate resumes (PDF/DOCX)", type=["pdf", "docx"], accept_multiple_files=True)
    resume_ids = []
    if st.button("Upload Resumes") and resume_files:
        for rf in resume_files:
            resp = requests.post(
                f"{API_URL}/upload_resume/",
                files={"resume_file": rf},
                data={"candidate_name": rf.name}
            )
            resume_ids.append(resp.json()["resume_id"])
        st.session_state["resume_ids"] = resume_ids
        st.success(f"Uploaded: {len(resume_files)} resumes")

    # --- ✅ Run Match Button (always visible) ---
    jd_id = st.session_state.get("jd_id")
    resume_ids = st.session_state.get("resume_ids", [])

    if st.button("Run Match"):
        if not jd_id:
            st.warning("⚠️ Please upload a Job Description before running the match.")
        elif not resume_ids:
            st.warning("⚠️ Please upload at least one Resume before running the match.")
        else:
            resp = requests.post(
                f"{API_URL}/score/",
                json={"jd_id": jd_id, "resume_ids": resume_ids}
            )
            if resp.status_code == 200:
                results = resp.json().get("results", [])
                st.session_state["results"] = results
                st.success("✅ Matching completed. Check the Results Table page.")
            else:
                st.error("❌ Error while scoring resumes. Please try again.")

if selected_page == "Results Table":
    st.header("Matching Results")
    results = st.session_state.get("results")
    if results:
        df_results = pd.DataFrame(results)
        st.dataframe(df_results[["resume_id", "final_score"]].sort_values("final_score", ascending=False))
    else:
        st.info("Please upload and run a match first.")

if selected_page == "Candidate Details":
    st.header("Candidate Detailed Analysis")
    results = st.session_state.get("results")
    if results:
        candidate = st.selectbox("Select candidate", [r["resume_id"] for r in results])
        detail = next(r["details"] for r in results if r["resume_id"] == candidate)

        st.metric("Final Score", detail['final_score'])
        st.progress(detail['semantic_score'] / 100)
        st.write("Skills matched:", detail["matched_skills"])
        st.write("Formatting issues:", detail["formatting_issues"])

        # Skill Coverage Radar
        skill_labels = list(detail["keyword_density"].keys())
        skill_values = [val*100 for val in detail["keyword_density"].values()]
        fig = go.Figure()
        fig.add_trace(go.Scatterpolar(r=skill_values, theta=skill_labels, fill='toself', name='Skill Density'))
        st.plotly_chart(fig)
    else:
        st.info("Please run a match to view candidate details.")

if selected_page == "Export & Tips":
    st.header("Export Results & ATS Tips")
    results = st.session_state.get("results")
    if results:
        df = pd.DataFrame(results)
        st.download_button(
            "Download results CSV",
            df.to_csv(index=False),
            "results.csv"
        )
        st.write(
          "ATS Resume Tips:\n"
          "- Avoid tables, images, and multi-column layouts.\n"
          "- Ensure clear section headers ('Experience', 'Skills').\n"
          "- Use standard fonts and structure."
        )
    else:
        st.info("No results to export yet.")

st.sidebar.write("Built for Capstone Project - FastAPI + Streamlit Dashboard")
