import pandas as pd
import os
import re
from datetime import datetime
import matplotlib.pyplot as plt

EXPENSE_FILE = "spending.csv"
DEBT_FILE = "debts.csv"

def record_expense(amount, category: str, note: str):
    # Sanitize amount (handle cases where it might be a string with 'k', 'n', etc.)
    if isinstance(amount, str):
        amount = amount.lower().replace(",", "")
        if 'k' in amount or 'n' in amount:
            amount = float(re.sub(r'[kn]', '', amount)) * 1000
        elif 'tr' in amount or 'm' in amount:
            amount = float(re.sub(r'[trm]', '', amount)) * 1000000
        else:
            amount = float(re.sub(r'[^\d.]', '', amount))
    
    amount = int(amount)
    date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    new_data = pd.DataFrame([[date, amount, category, note]], columns=["Date", "Amount", "Category", "Note"])
    new_data.to_csv(EXPENSE_FILE, mode='a', header=not os.path.exists(EXPENSE_FILE), index=False)
    return f"Đã ghi nhận chi tiêu: {amount:,}đ vào mục '{category}'."

def record_debt(person: str, amount, d_type: str, note: str):
    # Sanitize amount
    if isinstance(amount, str):
        amount = amount.lower().replace(",", "")
        if 'k' in amount or 'n' in amount:
            amount = float(re.sub(r'[kn]', '', amount)) * 1000
        elif 'tr' in amount or 'm' in amount:
            amount = float(re.sub(r'[trm]', '', amount)) * 1000000
        else:
            amount = float(re.sub(r'[^\d.]', '', amount))
            
    amount = int(amount)
    date = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    new_data = pd.DataFrame([[date, person, amount, d_type, note]], columns=["Date", "Person", "Amount", "Type", "Note"])
    new_data.to_csv(DEBT_FILE, mode='a', header=not os.path.exists(DEBT_FILE), index=False)
    
    # Handle both English and Vietnamese tags
    d_type_lower = str(d_type).lower()
    if d_type_lower in ["lend", "cho vay", "vay", "vay mượn"]:
        action = "cho vay"
    else:
        action = "nợ"
        
    return f"Đã ghi nhận: Bạn {action} {person} số tiền {amount:,}đ."

def generate_finance_report():
    if not os.path.exists(EXPENSE_FILE): return "🚫 Bạn chưa có dữ liệu chi tiêu nào."
    df = pd.read_csv(EXPENSE_FILE)
    if df.empty: return "📭 Dữ liệu chi tiêu hiện đang trống."
    
    # Ensure numeric
    df['Amount'] = pd.to_numeric(df['Amount'], errors='coerce').fillna(0)
    total = int(df['Amount'].sum())
    summary = df.groupby('Category')['Amount'].sum()
    report = "### 📊 BÁO CÁO CHI TIÊU\n\n"
    report += f"**💰 Tổng chi:** `{total:,}` **VNĐ**\n\n"
    report += "| Hạng mục | Số tiền | Tỷ trọng |\n| :--- | :--- | :--- |\n"
    for cat, val in summary.items():
        percent = (val/total)*100
        report += f"| {cat} | {val:,}đ | {percent:.1f}% |\n"
    return report

def create_spending_chart():
    if not os.path.exists(EXPENSE_FILE): return "Không có dữ liệu vẽ biểu đồ."
    df = pd.read_csv(EXPENSE_FILE)
    if df.empty: return "Dữ liệu trống."
    
    # Ensure numeric
    df['Amount'] = pd.to_numeric(df['Amount'], errors='coerce').fillna(0)
    summary = df.groupby('Category')['Amount'].sum()
    plt.figure(figsize=(10, 6))
    plt.clf() # Clear current figure
    plt.pie(summary, labels=summary.index, autopct='%1.1f%%', startangle=140)
    plt.title("Phân bổ chi tiêu")
    plt.axis('equal')
    chart_path = "spending_chart.png"
    plt.savefig(chart_path)
    plt.close()
    return f"Đã tạo biểu đồ thành công!"
def delete_last_transaction():
    if not os.path.exists(EXPENSE_FILE): return "🚫 Không có dữ liệu để xóa."
    df = pd.read_csv(EXPENSE_FILE)
    if df.empty: return "📭 Dữ liệu hiện đang trống."
    
    last_row = df.iloc[-1]
    df = df.drop(df.index[-1])
    df.to_csv(EXPENSE_FILE, index=False)
    
    try:
        amt = int(pd.to_numeric(last_row['Amount'], errors='coerce'))
        return f"🗑️ Đã xóa giao dịch gần nhất: {amt:,}đ ({last_row['Note']})."
    except:
        return f"🗑️ Đã xóa giao dịch gần nhất (Note: {last_row['Note']})."
