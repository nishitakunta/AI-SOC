import streamlit as st
import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from auth import AuthManager

# Must be first - set page config before anything else
st.set_page_config(
    page_title="AI-SOC Dashboard",
    page_icon="🛡️",
    layout="wide"
)

# Check if user is logged in
if not AuthManager.is_logged_in():
    # Show login form directly in the main app
    st.markdown("""
    <style>
        .login-container {
            max-width: 400px;
            margin: 80px auto 0;
            padding: 40px;
            border-radius: 12px;
            background: white;
            box-shadow: 0 8px 24px rgba(0,0,0,0.12);
        }
        .login-title {
            text-align: center;
            margin-bottom: 30px;
        }
        .login-title h1 {
            color: #1e293b;
            font-size: 32px;
            margin-bottom: 5px;
        }
        .login-title p {
            color: #64748b;
            font-size: 14px;
        }
        .demo-cred {
            text-align: center;
            margin-top: 20px;
            padding: 12px;
            background: #f1f5f9;
            border-radius: 6px;
            color: #475569;
            font-size: 13px;
        }
        .demo-cred code {
            background: #e2e8f0;
            padding: 2px 8px;
            border-radius: 4px;
            font-weight: 600;
        }
    </style>
    """, unsafe_allow_html=True)
    
    st.markdown('<div class="login-container">', unsafe_allow_html=True)
    st.markdown("""
    <div class="login-title">
        <h1>🛡️ AI-SOC</h1>
        <p>Security Operations Center</p>
    </div>
    """, unsafe_allow_html=True)
    
    with st.form("login_form"):
        username = st.text_input("Username", placeholder="Enter username")
        password = st.text_input("Password", type="password", placeholder="Enter password")
        submitted = st.form_submit_button("🔓 Login", use_container_width=True)
        
        if submitted:
            if AuthManager.login(username, password):
                st.success("✅ Login successful!")
                st.rerun()
            else:
                st.error("❌ Invalid username or password")
    
    st.markdown("""
    <div class="demo-cred">
        <strong>Demo Credentials</strong><br>
        Username: <code>admin</code> &nbsp;|&nbsp; Password: <code>admin</code>
    </div>
    """, unsafe_allow_html=True)
    st.markdown('</div>', unsafe_allow_html=True)
    st.stop()

# If we get here, user is logged in - show the dashboard
from streamlit_autorefresh import st_autorefresh
import sqlite3
import pandas as pd
import logging

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Auto-refresh every 5 seconds
st_autorefresh(interval=5000, key="dashboard_refresh")

# Custom CSS
st.markdown("""
<style>
    .header {
        background: linear-gradient(135deg, #1e293b 0%, #0f172a 100%);
        padding: 25px 30px;
        border-radius: 12px;
        margin-bottom: 25px;
        color: white;
    }
    .header h1 {
        margin: 0;
        font-size: 28px;
        font-weight: 700;
    }
    .header p {
        margin: 5px 0 0 0;
        opacity: 0.8;
        font-size: 14px;
    }
</style>
""", unsafe_allow_html=True)

# Sidebar
with st.sidebar:
    st.markdown(f"### 👤 {AuthManager.get_current_user()}")
    st.markdown(f"**Role:** {st.session_state.user_role}")
    st.divider()
    
    if st.button("🚪 Logout", use_container_width=True):
        AuthManager.logout()
        st.rerun()
    
    st.divider()
    st.subheader("⚙️ Control Panel")
    
    if st.button("🔄 Reset All", use_container_width=True):
        try:
            conn = sqlite3.connect("database/security.db")
            cursor = conn.cursor()
            cursor.execute("DELETE FROM incidents")
            cursor.execute("DELETE FROM blocked_ips")
            conn.commit()
            conn.close()
            
            if os.path.exists("logs/nginx_access.log"):
                open("logs/nginx_access.log", "w").close()
            
            st.success("✅ System reset complete!")
            st.rerun()
        except Exception as e:
            st.error(f"Error: {str(e)}")
    
    st.divider()
    st.info("💡 System runs continuously. Data persists until reset.")

# Header
st.markdown("""
<div class="header">
    <h1>🛡️ AI-Powered Security Operations Center</h1>
    <p>Real‑time threat monitoring & automated response</p>
</div>
""", unsafe_allow_html=True)

# Load data
try:
    if not os.path.exists("database/security.db"):
        st.error("Database not found. Please run init_db.py")
        st.stop()
    
    conn = sqlite3.connect("database/security.db")
    df = pd.read_sql("SELECT * FROM incidents ORDER BY updated_at DESC", conn)
    conn.close()
    
    if df.empty:
        st.info("⏳ Waiting for incidents... The pipeline is collecting data.")
        st.stop()
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.metric("🔴 Critical", len(df[df["priority"] == "Critical"]))
    with col2:
        st.metric("🟠 High", len(df[df["priority"] == "High"]))
    with col3:
        st.metric("🟡 Medium", len(df[df["priority"] == "Medium"]))
    with col4:
        st.metric("🟢 Low", len(df[df["priority"] == "Low"]))
    
    st.divider()
    
    # Charts
    left, right = st.columns(2)
    with left:
        st.subheader("📊 Threat Distribution")
        if not df["priority"].empty:
            st.bar_chart(df["priority"].value_counts())
    with right:
        st.subheader("⚡ Automated Actions")
        if not df["action"].empty:
            st.bar_chart(df["action"].value_counts())
    
    st.divider()
    
    # Top risky IPs
    st.subheader("⚠️ Top 20 Risky IPs")
    top_ips = df.sort_values("risk_score", ascending=False).head(20)
    if not top_ips.empty:
        st.dataframe(top_ips, use_container_width=True)
    
    st.divider()
    st.subheader("📋 Live Incident Feed")
    st.dataframe(df, use_container_width=True)
    
    logger.info(f"Dashboard loaded {len(df)} incidents")
    
except Exception as e:
    st.error(f"Error loading data: {str(e)}")
    logger.error(f"Dashboard error: {str(e)}")