from typing import Annotated, TypedDict
from langchain_groq import ChatGroq
from langchain_core.messages import BaseMessage, HumanMessage, SystemMessage
from langchain_core.tools import tool
import os
from dotenv import load_dotenv

# Tải biến môi trường (API Key)
load_dotenv()
from langgraph.graph import StateGraph, START, END
from langgraph.graph.message import add_messages
from langgraph.prebuilt import ToolNode
import finance_tools

# --- 1. ĐỊNH NGHĨA CỐNG CỤ (TOOLS) ---
@tool
def record_expense_tool(amount: int, category: str, note: str):
    """Ghi lại chi tiêu mới. 
    'amount': Số tiền PHẢI là số nguyên thuần túy (int) đơn vị VNĐ. KHÔNG bao gồm ký tự 'k', 'n', 'nghìn'. Ví dụ: 50000.
    'category': Chọn 1 trong: [Ăn uống, Mua sắm, Di chuyển, Tiền nhà, Công việc, Sức khỏe, Giải trí, Làm đẹp, Lễ nghĩa, Gia đình].
    'note': Ghi chú nội dung."""
    return finance_tools.record_expense(amount, category, note)

@tool
def record_debt_tool(person: str, amount: int, d_type: str, note: str):
    """Ghi lại nợ/cho vay. 
    'person': Tên người nợ/cho vay.
    'amount': Số tiền (int) đơn vị VNĐ.
    'd_type': 'lend' (nếu mình cho vay) hoặc 'debt' (nếu mình đi nợ).
    'note': Ghi chú thêm."""
    return finance_tools.record_debt(person, amount, d_type, note)

@tool
def generate_report_tool():
    """Tạo báo cáo tổng kết chi tiêu chuyên sâu dưới dạng Markdown."""
    return finance_tools.generate_finance_report()

@tool
def create_chart_tool():
    """Tạo biểu đồ hình tròn phân bổ chi tiêu."""
    return finance_tools.create_spending_chart()

@tool
def delete_last_tool():
    """Xóa bỏ giao dịch ghi chép gần nhất nếu người dùng yêu cầu hoặc nếu có lỗi ghi nhầm."""
    return finance_tools.delete_last_transaction()

tools = [record_expense_tool, record_debt_tool, generate_report_tool, create_chart_tool, delete_last_tool]
tool_node = ToolNode(tools)

# --- 2. CẤU HÌNH MODEL (GROQ) ---
# Sử dụng model llama-3.1-8b-instant của Groq - Cực kỳ nhanh và giới hạn cao hơn
llm = ChatGroq(
    model="llama-3.1-8b-instant", 
    groq_api_key=os.getenv("GROQ_API_KEY"),
    temperature=0
).bind_tools(tools)

# --- 3. XÂY DỰNG ĐỒ THỊ (LANGGRAPH) ---
class State(TypedDict):
    # add_messages giúp cộng dồn lịch sử chat thay vì ghi đè
    messages: Annotated[list[BaseMessage], add_messages]

def call_model(state: State):
    messages = state['messages']
    response = llm.invoke(messages)
    return {"messages": [response]}

def should_continue(state: State):
    last_message = state['messages'][-1]
    if last_message.tool_calls:
        return "tools"
    return END

workflow = StateGraph(State)

workflow.add_node("agent", call_model)
workflow.add_node("tools", tool_node)

workflow.add_edge(START, "agent")
workflow.add_conditional_edges("agent", should_continue, ["tools", END])
workflow.add_edge("tools", "agent")

# Compile graph
graph = workflow.compile()

from langchain_core.messages import SystemMessage

def ask_agent(query: str, chat_history: list = []):
    """
    Hàm giao tiếp với Agent LangGraph
    """
    system_msg = SystemMessage(content="""Bạn là trợ lý quản lý tài chính chuyên nghiệp. Nhiệm vụ của bạn là chuyển đổi ngôn ngữ tự nhiên của người dùng thành các cuộc gọi công cụ (tool calls) chính xác.

QUY TẮC QUAN TRỌNG:
1. LUÔN LUÔN chuyển đổi các hậu tố số lượng sang số nguyên thuần túy VNĐ TRƯỚC khi gọi tool:
   - 'k', 'n', 'nghìn' -> nhân với 1.000 (Ví dụ: 50k -> 50000, 20n -> 20000, 100 nghìn -> 100000)
   - 'm', 'tr', 'triệu' -> nhân với 1.000.000 (Ví dụ: 1tr -> 1000000)
2. 'amount' trong tool calls PHẢI LUÔN là một số nguyên (integer), KHÔNG được chứa bất kỳ chữ cái nào.
3. LUÔN LUÔN phân loại vào danh mục chuẩn: [Ăn uống, Mua sắm, Di chuyển, Tiền nhà, Công việc, Sức khỏe, Giải trí, Làm đẹp, Lễ nghĩa, Gia đình].
4. Khi hỏi về báo cáo hoặc biểu đồ, LUÔN LUÔN gọi tool `generate_report_tool` hoặc `create_chart_tool`. Không bao giờ tự tính toán.

VÍ DỤ:
- Người dùng: "Ăn sáng 30k" -> record_expense_tool(amount=30000, category="Ăn uống", note="Ăn sáng")
- Người dùng: "Đổ xăng 50n" -> record_expense_tool(amount=50000, category="Di chuyển", note="Đổ xăng")
- Người dùng: "Mua tivi 10 triệu" -> record_expense_tool(amount=10000000, category="Mua sắm", note="Mua tivi")""")
    
    # Chuyển đổi lịch sử từ định dạng Streamlit sang Message của LangChain
    inputs = {"messages": [system_msg] + chat_history + [HumanMessage(content=query)]}
    config = {"configurable": {"thread_id": "1"}}
    
    output = graph.invoke(inputs, config)
    final_message = output["messages"][-1]
    
    return final_message.content, output["messages"]

if __name__ == "__main__":
    # Test nhanh
    res, history = ask_agent("Mình vừa ăn phở 50k")
    print(f"AI: {res}")
