# Finance AI Pro - Trợ lý Tài chính Cá nhân AI ⚡

[![Streamlit](https://img.shields.io/badge/Streamlit-FF4B4B?style=for-the-badge&logo=streamlit&logoColor=white)](https://streamlit.io/)
[![LangGraph](https://img.shields.io/badge/LangGraph-0f4c75?style=for-the-badge&logo=langchain&logoColor=white)](https://langchain-ai.github.io/langgraph/)
[![Groq](https://img.shields.io/badge/Groq-orange?style=for-the-badge&logo=groq&logoColor=white)](https://groq.com/)

Hệ thống quản lý tài chính sử dụng **LangGraph + Groq AI (Llama 3.3)**. Tốc độ phản hồi nhanh nhất thế giới, thông minh và hỗ trợ tiếng Việt tốt.

## 🚀 Cài đặt nhanh
1. **API Key**: Lấy key tại [Groq Console](https://console.groq.com/) và dán vào file `.env` (`GROQ_API_KEY=gsk_...`)
2. **Cài đặt Python deps**:
   ```bash
   pip install -r requirements.txt
   ```
3. **Chạy ứng dụng**:
   ```bash
   streamlit run app.py
   ```

## 📱 Chạy
| Mode | Lệnh |
|------|------|
| **Web Dashboard** | `streamlit run app.py` (http://localhost:8501) |

## ✨ Tính năng
- [x] **Agent AI Offline**: Sử dụng Llama 3 hiểu ngôn ngữ tự nhiên.
- [x] **Công cụ thông minh**: Tự động gọi tool ghi chi tiêu, nợ nần.
- [x] **Báo cáo & Biểu đồ**: Phân tích dữ liệu ngay lập tức.
- [x] **Bảo mật**: Dữ liệu không bao giờ rời khỏi máy tính của bạn.

## 📁 Files
- `agent.py`: Cấu trúc LangGraph và kết nối Ollama.
- `finance_tools.py`: Các hàm xử lý dữ liệu (CSV/Charts).
- `app.py`: Giao diện Streamlit.

## 🛠️ Trình duyệt đề xuất
Hãy chắc chắn rằng **Ollama** đang chạy ở thanh Taskbar trước khi khởi động ứng dụng.

**Enjoy! 🚀**

