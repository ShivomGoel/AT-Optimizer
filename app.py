import streamlit as st
import os
from utils.scraper import extract_jd
from utils.llm import tailor_resume
from utils.pdf_gen import generate_pdf
from utils.tracker import load_tracking, save_tracking

st.set_page_config(page_title="AI Resume Tailor", page_icon="📄", layout="wide")

# Custom CSS for a cleaner Streamlit look
st.markdown("""
<style>
    .stTextArea textarea {
        font-family: 'Courier New', Courier, monospace;
    }
</style>
""", unsafe_allow_html=True)

st.title("📄 AI Resume Tailor")
st.markdown("Tailor your master resume to job descriptions for higher ATS scores.")

# Sidebar for History and Settings
st.sidebar.header("Cloud Settings")
ollama_host = st.sidebar.text_input("Ollama API Host", value="http://localhost:11434")
ollama_api_key = st.sidebar.text_input("Ollama API Key", type="password")
ollama_model = st.sidebar.text_input("Ollama Model Name", value="llama3")

st.sidebar.divider()
st.sidebar.header("Company History")
history = load_tracking()
if history:
    for company, path in history.items():
        if os.path.exists(path):
            with open(path, "rb") as f:
                st.sidebar.download_button(
                    label=f"Download {company}",
                    data=f,
                    file_name=os.path.basename(path),
                    mime="application/pdf"
                )
        else:
            st.sidebar.warning(f"File not found for {company}")
else:
    st.sidebar.info("No tailored resumes yet.")

# Main Application Flow
col1, col2 = st.columns([1, 1])

with col1:
    st.subheader("Inputs")
    uploaded_file = st.file_uploader("Upload Master Resume (.md or .txt)", type=["md", "txt"])

    master_resume_text = ""
    if uploaded_file:
        master_resume_text = uploaded_file.read().decode("utf-8")
        st.text_area("Master Resume Content", master_resume_text, height=300)

    job_url = st.text_input("Job Posting Link (URL)")

    # Process JD
    if job_url:
        if st.button("Extract Job Description"):
            with st.spinner("Fetching JD..."):
                jd_text = extract_jd(job_url)
                st.session_state['jd_text'] = jd_text

    # Display and allow edit of JD
    if 'jd_text' in st.session_state:
        st.subheader("Job Description")
        edited_jd = st.text_area("Review and Edit JD", st.session_state['jd_text'], height=300)
        st.session_state['jd_text'] = edited_jd

with col2:
    st.subheader("Tailoring")

    if st.button("✨ Tailor Resume"):
        if not master_resume_text:
            st.error("Please upload a master resume first.")
        elif 'jd_text' not in st.session_state or not st.session_state['jd_text']:
            st.error("Please extract or provide a job description first.")
        else:
            with st.spinner(f"Ollama is tailoring your resume using {ollama_model}..."):
                tailored_text = tailor_resume(
                    master_resume_text,
                    st.session_state['jd_text'],
                    model=ollama_model,
                    host=ollama_host,
                    api_key=ollama_api_key
                )
                st.session_state['tailored_text'] = tailored_text

    if 'tailored_text' in st.session_state:
        st.markdown("### Tailored Resume Preview")
        # Editable area for the result
        final_text = st.text_area("Final Review (Markdown)", st.session_state['tailored_text'], height=400)
        st.session_state['tailored_text'] = final_text

        # PDF Generation
        company_name = st.text_input("Company Name (for tracking)", value="Company")

        if st.button("🚀 Generate & Save PDF"):
            with st.spinner("Generating PDF..."):
                try:
                    pdf_path = generate_pdf(final_text, company_name)
                    save_tracking(company_name, pdf_path)

                    with open(pdf_path, "rb") as f:
                        st.download_button(
                            label="Download PDF",
                            data=f,
                            file_name=os.path.basename(pdf_path),
                            mime="application/pdf"
                        )
                    st.success(f"Resume saved successfully for {company_name}!")
                    # Refresh history in sidebar would happen on next run
                except Exception as e:
                    st.error(f"PDF generation failed: {e}")

if not uploaded_file and 'jd_text' not in st.session_state:
    st.info("Ready! Upload your resume and provide a link to start.")
