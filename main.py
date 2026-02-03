import streamlit as st
import os
from dotenv import load_dotenv
from langchain_google_genai import ChatGoogleGenerativeAI
from pypdf import PdfReader

# 1. Loading Environment Variables
load_dotenv()
api_key = os.getenv("GOOGLE_API_KEY")

# Checking if the key exists
# If I forgot to add the key to the .env file, I want the app to stop and warn me immediately.
if not api_key:
    st.error("Please ensure GOOGLE_API_KEY is added to the .env file.")
    st.stop()

# 2. Setting up the Gemini Model
# I'm using 'gemini-flash-latest' for speed. I set temperature to 0.7 to get creative but relevant advice.
llm = ChatGoogleGenerativeAI(
    model="gemini-flash-latest", 
    google_api_key=api_key,
    temperature=0.7
)

# Page Configuration
# Setting the page title and icon to make it look professional when I open it in the browser.
st.set_page_config(page_title="AI Career Agent", page_icon="🚀", layout="wide")

# --- Helper Functions ---

def extract_text_from_pdf(pdf_file):
    """Extracts text from the uploaded PDF file."""
    # I need this function to parse the raw text from my CV PDF so the AI can read it.
    try:
        pdf_reader = PdfReader(pdf_file)
        text = ""
        for page in pdf_reader.pages:
            text += page.extract_text()
        return text
    except Exception as e:
        # If the PDF is corrupted, I'll catch the error here.
        st.error(f"Error reading PDF: {e}")
        return None

def get_clean_response(prompt):
    """Cleans up the response from the model (Fixes the list issue)."""
    try:
        response = llm.invoke(prompt)
        
        # Sometimes the new models return a list instead of a string.
        # I added this check to handle that case and merge the text parts.
        if isinstance(response.content, list):
            full_text = ""
            for part in response.content:
                if isinstance(part, dict) and 'text' in part:
                    full_text += part['text']
            return full_text
        
        # If it's already plain text, I just return it.
        return response.content
    except Exception as e:
        return f"An error occurred: {str(e)}"

def analyze_career_path(cv_text, target_role):
    """Provides general career advice based on the CV."""
    # This is where I ask the AI to act as a Career Coach to analyze my fit for the role.
    prompt = f"""
    You are an expert Technical Career Coach.
    Analyze the following CV and create a roadmap for the role: '{target_role}'.
    
    CV: {cv_text}
    TARGET ROLE: {target_role}
    
    Response Format (Please use Markdown):
    1. **Match Score** (0-100)
    2. **Missing Critical Skills** (What am I missing?)
    3. **Weekly Study Plan** (Step-by-step learning path)
    """
    return get_clean_response(prompt)

def optimize_cv_for_job(cv_text, job_description):
    """Re-writes the CV based on a specific Job Description (ATS Focused)."""
    # Here, I'm telling the AI to act as an ATS expert to help me beat the automated systems.
    prompt = f"""
    You are an expert 'CV Writer' and 'ATS (Applicant Tracking System) Specialist'.
    
    TASK:
    Optimize the candidate's CV below according to the provided JOB DESCRIPTION.
    
    CANDIDATE CV:
    {cv_text}
    
    TARGET JOB DESCRIPTION:
    {job_description}
    
    Please respond in the following format (Use Markdown):
    
    ### 1. 🎯 Match Analysis
    * **Current Score:** (How well does my CV currently fit this job? /100)
    * **Missing Keywords:** (Critical terms present in the ad but missing from my CV).
    
    ### 2. ✍️ Summary Section Suggestion
    (Write a new, striking 2-3 sentence 'About Me' section for the top of my CV that aligns with this job's vision.)
    
    ### 3. 🛠️ Experience Bullet Point Enhancements (STAR Method)
    (Pick 2-3 of my experience items and rewrite them using the 'STAR Technique' to match the job requirements.)
    
    ### 4. 🚀 Project Recommendation
    (One specific project idea I should add to my portfolio just to land this specific job.)
    """
    return get_clean_response(prompt)

# --- User Interface (UI) ---
st.title("🚀 AI Career & CV Agent")
st.markdown("Upload your CV to get a general career plan or optimize it for a specific job application.")

# Sidebar - File Upload
with st.sidebar:
    st.header("📂 Your Profile")
    # I'm using the file uploader widget here so I can easily drop my PDF.
    uploaded_file = st.file_uploader("Upload Your CV (PDF)", type="pdf")
    
    if uploaded_file:
        cv_text = extract_text_from_pdf(uploaded_file)
        st.success("CV Uploaded Successfully ✅")
    else:
        cv_text = None

# Tabs for different functionalities
# I split the app into two tabs to keep the interface clean.
tab1, tab2 = st.tabs(["🗺️ Career Roadmap", "🎯 Job-Specific Optimization"])

# --- TAB 1: General Career Plan ---
with tab1:
    st.subheader("General Career Path")
    target_role = st.text_input("What is your Target Role?", placeholder="e.g., Junior Backend Developer")
    
    if st.button("Create Roadmap", type="primary"):
        if cv_text and target_role:
            with st.spinner("Drafting your career roadmap..."):
                result = analyze_career_path(cv_text, target_role)
                st.markdown(result)
        else:
            # Simple validation to make sure I don't run the model without inputs.
            st.warning("Please upload a CV from the sidebar and enter a target role.")

# --- TAB 2: Job Description Optimization ---
with tab2:
    st.subheader("Tailor CV for a Job")
    st.info("Paste the text of the job advertisement (Job Description) here.")
    
    job_desc = st.text_area("Job Description", height=250, placeholder="Requirements: Java, Spring Boot, Docker experience...")
    
    if st.button("Optimize My CV for This Job"):
        if cv_text and job_desc:
            with st.spinner("Analyzing ATS compatibility and rewriting CV..."):
                result = optimize_cv_for_job(cv_text, job_desc)
                st.markdown(result)
        else:
            st.warning("Please upload a CV from the sidebar and paste the job description.")