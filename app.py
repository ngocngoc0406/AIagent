import streamlit as st
import pandas as pd
import os
import json
import plotly.express as px
import matplotlib.pyplot as plt
import re
from datetime import datetime

# --- 1. PAGE CONFIG & THEME ---
st.set_page_config(
    page_title="Finance Smart Manager - Groq AI",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --- 2. PREMIUM CSS STYLING (Emerald Luxury) ---
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;700&family=Roboto:wght@300;400;700&display=swap');

    .stApp {
        background-color: #0c1212;
        color: #e0f2f1;
    }

    [data-testid="stSidebar"] {
        background-color: #0a1a1a !important;
    }

    /* Premium Stats Cards */
    .stats-card {
        background: rgba(20, 43, 43, 0.4);
        padding: 20px;
        border-radius: 15px;
        border: 1px solid rgba(16, 185, 129, 0.3);
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.3);
        margin-bottom: 20px;
        text-align: center;
        transition: transform 0.3s ease;
    }
    .stats-card:hover {
        transform: translateY(-5px);
        border-color: #10b981;
    }
    .stats-card h3 {
        color: #10b981;
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 1px;
    }
    .stats-card p {
        font-size: 1.8rem;
        font-weight: bold;
        color: #fff;
    }

    /* Chat Styling */
    .stChatMessage {
        border-radius: 15px;
        border: 1px solid rgba(16, 185, 129, 0.1);
        margin-bottom: 10px;
    }
    .stChatMessage[data-testid="stChatMessageUser"] {
        background: rgba(16, 185, 129, 0.1) !important;
    }

    /* Button Styling */
    .stButton>button {
        background: linear-gradient(90deg, #10b981 0%, #059669 100%);
        color: white;
        border: none;
        padding: 10px 24px;
        border-radius: 10px;
        font-weight: bold;
        transition: all 0.3s;
    }
    .stButton>button:hover {
        box-shadow: 0 0 15px rgba(16, 185, 129, 0.5);
        transform: scale(1.02);
    }

    /* Custom Header */
    .main-title {
        font-family: 'Orbitron', sans-serif;
        color: #10b981;
        font-size: 3rem;
        text-align: center;
        margin-bottom: 0px;
        text-shadow: 0 0 20px rgba(16, 185, 129, 0.4);
    }
</style>
""", unsafe_allow_html=True)

# --- 3. FILES & DATA LOGIC ---
EXPENSE_FILE = "spending.csv"
DEBT_FILE = "debts.csv"
HISTORY_FILE = "chat_history.json"

from finance_tools import record_expense, record_debt, generate_finance_report, create_spending_chart, EXPENSE_FILE, DEBT_FILE

# --- 4. SESSION STATE & PERSISTENCE ---
def save_history():
    serializable_messages = [msg for msg in st.session_state.messages if "plotly_fig" not in msg]
    with open(HISTORY_FILE, "w", encoding="utf-8") as f:
        json.dump(serializable_messages, f, ensure_ascii=False, indent=2)

def load_history():
    if os.path.exists(HISTORY_FILE):
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                return json.load(f)
        except: return None
    return None

if "messages" not in st.session_state:
    st.session_state.messages = load_history() or [
        {"role": "assistant", "content": "Chào mừng bạn đến với **Finance Smart Manager**! ⚡ Hệ thống đang chạy bằng **Groq AI (Llama 3.1)**. Tốc độ phản hồi sẽ cực kỳ nhanh!"}
    ]

from agent import ask_agent
from lite_engine import ask_lite
from langchain_core.messages import HumanMessage, AIMessage

# --- 5. SIDEBAR: DASHBOARD ---
with st.sidebar:
    st.markdown("<h2 style='color:#10b981; font-family:Orbitron;'>DASHBOARD</h2>", unsafe_allow_html=True)
    
    if os.path.exists(EXPENSE_FILE):
        try:
            df = pd.read_csv(EXPENSE_FILE)
            if not df.empty:
                # Force conversion and handle errors
                df['Amount'] = pd.to_numeric(df['Amount'], errors='coerce').fillna(0)
                total_spent = int(df['Amount'].sum())
                st.markdown(f"""
                    <div class="stats-card">
                        <h3>Total Expenditure</h3>
                        <p>{total_spent:,} <span style='font-size:1rem'>VND</span></p>
                    </div>
                """, unsafe_allow_html=True)
                
                st.divider()
                summary = df.groupby('Category')['Amount'].sum().reset_index()
                fig = px.pie(summary, values='Amount', names='Category', template="plotly_dark", color_discrete_sequence=px.colors.sequential.Emrld)
                fig.update_layout(margin=dict(t=0, b=0, l=0, r=0), showlegend=False)
                st.plotly_chart(fig, width="stretch")
            else:
                st.info("Chưa có dữ liệu để vẽ biểu đồ.")
        except Exception as e:
            st.error(f"Lỗi đọc dữ liệu: {e}")
    else:
        st.info("Chưa có dữ liệu chi tiêu. Hãy nhập thử: `Ăn sáng 30k`")

    st.divider()
    st.markdown("### 🧠 Bộ não xử lý")
    
    # Check if API Key exists
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        st.warning("⚠️ Chưa cấu hình GROQ_API_KEY. Chế độ Lite đã được kích hoạt tự động.")
        engine_mode = "Lite Regex (No Key)"
        st.session_state.engine = engine_mode
    else:
        engine_mode = st.radio(
            "Chọn Engine:",
            ["Groq AI (Premium)", "Lite Regex (No Key)"],
            index=0 if "engine" not in st.session_state or st.session_state.engine == "Groq AI (Premium)" else 1,
            help="AI Premium cần Internet và API Key. Lite chạy Offline 100%."
        )
        st.session_state.engine = engine_mode

    st.info(f"⚡ Đang sử dụng {st.session_state.engine}")
    
    if st.button("🧼 Xóa lịch sử chat", width="stretch"):
        st.session_state.messages = [
            {"role": "assistant", "content": "Chào mừng bạn đến với **Finance Smart Manager**! ⚡ Hệ thống đang chạy bằng **Groq Llama 3.1**."}
        ]
        if os.path.exists(HISTORY_FILE): os.remove(HISTORY_FILE)
        st.rerun()

    if st.button("🗑️ Xóa toàn bộ dữ liệu", type="secondary", width="stretch"):
        for f in [EXPENSE_FILE, DEBT_FILE, HISTORY_FILE]:
            if os.path.exists(f): os.remove(f)
        st.success("Đã reset!")
        st.rerun()

# --- 6. MAIN INTERFACE ---
st.markdown("<h1 class='main-title'>FINANCE SMART</h1>", unsafe_allow_html=True)
st.markdown("<p style='text-align:center; color:#94a3b8;'>Premium Smart Tracking</p>", unsafe_allow_html=True)

# Tabs for Chat and Data History
tab_chat, tab_data = st.tabs(["💬 Trợ lý Chat", "📜 Lịch sử giao dịch"])

with tab_data:
    st.markdown("### 📊 Chi tiết giao dịch")
    if os.path.exists(EXPENSE_FILE):
        df_hist = pd.read_csv(EXPENSE_FILE)
        if not df_hist.empty:
            # Display dataframe sorted by date newest first
            st.dataframe(df_hist.sort_values(by='Date', ascending=False), width="stretch", hide_index=True)
            
            # Download button
            csv_data = df_hist.to_csv(index=False).encode('utf-8')
            st.download_button(
                label="📥 Tải về file CSV",
                data=csv_data,
                file_name=f"spending_{datetime.now().strftime('%Y%m%d')}.csv",
                mime="text/csv",
                width="stretch"
            )
        else:
            st.info("Chưa có dữ liệu giao dịch.")
    else:
        st.info("Chưa tìm thấy file dữ liệu.")

with tab_chat:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            st.markdown(message["content"])
            if "image" in message: st.image(message["image"])

if prompt := st.chat_input("Nhập chi tiêu (vd: ăn trưa 50k)..."):
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"): st.markdown(prompt)

    with st.chat_message("assistant"):
        # --- LANGGRAPH AGENT CALL ---
        # Convert streamlit history to LangChain messages
        lc_history = []
        for m in st.session_state.messages[:-1]:
            if m["role"] == "user":
                lc_history.append(HumanMessage(content=m["content"]))
            elif m["role"] == "assistant":
                lc_history.append(AIMessage(content=m["content"]))
        
        try:
            with st.spinner("🤖 AI đang suy nghĩ..."):
                if st.session_state.engine == "Lite Regex (No Key)":
                    full_response, _ = ask_lite(prompt)
                else:
                    full_response, _ = ask_agent(prompt, lc_history)
        except Exception as e:
            if "GROQ_API_KEY" in str(e) or "401" in str(e):
                full_response = "❌ **Lỗi API Key:** Bạn chưa nhập key hoặc key đã hết hạn. Hãy chuyển sang **Lite Mode** ở cột bên trái để tiếp tục dùng miễn phí!"
            else:
                full_response = f"❌ **Lỗi:** {str(e)}\n\n*Gợi ý: Thử chuyển sang Lite Mode nếu mạng yếu.*"

        st.markdown(full_response)
        
        final_msg = {"role": "assistant", "content": full_response}
        # Check if chart was requested to display image
        low_prompt = prompt.lower()
        if any(w in low_prompt for w in ["biểu đồ", "chart", "vẽ"]):
            chart_path = "spending_chart.png"
            if os.path.exists(chart_path):
                st.image(chart_path)
                final_msg["image"] = chart_path
            
        st.session_state.messages.append(final_msg)
        save_history()
        
        # Rerun to update the sidebar and history tab
        st.rerun()
