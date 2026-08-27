import os
import streamlit as st
import pandas as pd
import google.generativeai as genai
from supabase import create_client, Client

# --- PAGE CONFIGURATION ---
st.set_page_config(
    page_title="SentinelAI | Autonomous Threat Intelligence",
    page_icon="🛡️",
    layout="wide"
)

# --- SUPABASE & GEMINI INITIALIZATION ---
SUPABASE_URL = st.secrets.get("SUPABASE_URL", os.getenv("SUPABASE_URL", ""))
SUPABASE_KEY = st.secrets.get("SUPABASE_KEY", os.getenv("SUPABASE_KEY", ""))
GEMINI_API_KEY = st.secrets.get("GEMINI_API_KEY", os.getenv("GEMINI_API_KEY", ""))

if GEMINI_API_KEY:
    genai.configure(api_key=GEMINI_API_KEY)

@st.cache_resource
def init_supabase(url, key):
    if url and key:
        return create_client(url, key)
    return None

supabase = init_supabase(SUPABASE_URL, SUPABASE_KEY)

# --- SESSION STATE MANAGEMENT FOR AUTH ---
if "user" not in st.session_state:
    st.session_state.user = None

def render_auth_page():
    st.title("🛡️ SentinelAI Security Gateway")
    st.markdown("### Multi-Tenant Autonomous Threat Intelligence Portal")
    
    if not SUPABASE_URL or not SUPABASE_KEY:
        st.warning("⚠️ Supabase credentials not detected. Please configure your `SUPABASE_URL` and `SUPABASE_KEY` in Streamlit secrets to enable multi-user authentication.")
        
    tab1, tab2 = st.tabs(["🔐 Sign In", "📝 Create Account"])
    
    with tab1:
        st.subheader("Sign In to Your Workspace")
        signin_email = st.text_input("Email Address", key="si_email")
        signin_password = st.text_input("Password", type="password", key="si_password")
        
        if st.button("Log In", type="primary"):
            if supabase:
                try:
                    response = supabase.auth.sign_in_with_password({
                        "email": signin_email,
                        "password": signin_password
                    })
                    st.session_state.user = response.user
                    st.success("Successfully logged in!")
                    st.rerun()
                except Exception as e:
                    st.error(f"Authentication Failed: {e}")
            else:
                if signin_email and signin_password:
                    st.session_state.user = {"email": signin_email}
                    st.success("Logged in via local mock session!")
                    st.rerun()
                else:
                    st.error("Please enter credentials.")

    with tab2:
        st.subheader("Register New Account")
        signup_email = st.text_input("Email Address", key="su_email")
        signup_password = st.text_input("Choose Password", type="password", key="su_password")
        
        if st.button("Sign Up", type="secondary"):
            if supabase:
                try:
                    response = supabase.auth.sign_up({
                        "email": signup_email,
                        "password": signup_password
                    })
                    st.success("Account created successfully! Please check your email for verification or sign in.")
                except Exception as e:
                    st.error(f"Registration Failed: {e}")
            else:
                st.info("Supabase URL/Key required for remote user registration.")

# --- MAIN DASHBOARD APP ---
def render_dashboard():
    user_email = st.session_state.user.get("email") if isinstance(st.session_state.user, dict) else st.session_state.user.email
    
    with st.sidebar:
        st.markdown(f"👤 **Logged in as:** `{user_email}`")
        if st.button("Sign Out", type="secondary"):
            if supabase:
                try:
                    supabase.auth.sign_out()
                except:
                    pass
            st.session_state.user = None
            st.rerun()
            
        st.divider()
        st.markdown("### ⚙️ Engine Configuration")
        model_choice = st.selectbox("Select AI Model", ["gemini-2.5-flash", "gemini-2.5-pro"])
        st.info("System Status: Online & Monitoring 🟢")

    st.title("🛡️ Autonomous Threat Detection System")
    st.markdown("Upload your network telemetry CSV file to run automated AI-driven threat intelligence and vulnerability analysis.")
    
    uploaded_file = st.file_uploader("Upload Network Telemetry (CSV)", type=["csv"])
    
    if uploaded_file is not None:
        df = pd.read_csv(uploaded_file)
        st.markdown("### 📊 Telemetry Preview")
        st.dataframe(df.head(), use_container_width=True)
        
        if st.button("🚨 Run AI Threat Analysis", type="primary"):
            if not GEMINI_API_KEY:
                st.error("Gemini API key missing! Please set `GEMINI_API_KEY`.")
                return
                
            with st.spinner("Analyzing telemetry data and processing logic paths with Gemini..."):
                csv_data = df.to_string()
                prompt = f"""
                You are an elite cybersecurity automation agent and AI red-teaming expert. 
                Analyze the following network/gateway telemetry log CSV dataset and generate an expert Autonomous Threat Intelligence Report.
                
                Data:
                {csv_data}
                
                Provide a structured report containing:
                1. Executive Summary
                2. Threat & Anomaly Breakdown by Incident (Highlighting policy logic flaws or bypasses)
                3. Log Correlation & Findings Table
                4. Root Cause Analysis (RCA)
                5. Actionable Recommendations (P0, P1, P2 priorities)
                """
                
                try:
                    model = genai.GenerativeModel(model_choice)
                    response = model.generate_content(prompt)
                    
                    st.markdown("---")
                    st.markdown("## 🚨 Autonomous Threat Intelligence Report")
                    st.markdown(response.text)
                    
                except Exception as e:
                    st.error(f"Error during Gemini generation: {e}")

# --- APP ROUTER CONTROLLER ---
if st.session_state.user is None:
    render_auth_page()
else:
    render_dashboard()
