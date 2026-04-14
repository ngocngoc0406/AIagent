import re
import finance_tools

CATEGORIES = {
    "Ăn uống": ["ăn", "uống", "phở", "cơm", "cafe", "cà phê", "bánh", "sáng", "trưa", "tối", "nhậu", "trà"],
    "Mua sắm": ["mua", "sắm", "tivi", "quần", "áo", "giày", "dép", "shopee", "tiki", "lazada"],
    "Di chuyển": ["xăng", "xe", "grab", "bus", "taxi", "vé", "tàu", "máy bay", "đổi"],
    "Tiền nhà": ["nhà", "điện", "nước", "internet", "wifi", "rác", "phòng"],
    "Công việc": ["lương", "thưởng", "dự án", "đối tác", "in", "ấn", "văn phòng"],
    "Sức khỏe": ["thuốc", "bệnh", "khám", "gym", "tập", "bác sĩ", "vitamin"],
    "Giải trí": ["phim", "game", "net", "du lịch", "chill", "hát", "karaoke"],
    "Làm đẹp": ["cắt tóc", "spa", "mỹ phẩm", "skincare", "nails"],
    "Lễ nghĩa": ["cưới", "hỏi", "đám", "tiệc", "biếu", "tặng", "lì xì"],
    "Gia đình": ["sữa", "tả", "bỉm", "con", "vợ", "chồng", "quà"]
}

def ask_lite(text: str):
    """
    Hàm xử lý ngôn ngữ tự nhiên bằng Regex (Không cần API Key)
    """
    text_clean = text.lower()
    
    # 1. Kiểm tra các lệnh công cụ (Report, Chart, Delete)
    if any(kw in text_clean for kw in ["báo cáo", "tổng kết", "report"]):
        return finance_tools.generate_finance_report(), []
    
    if any(kw in text_clean for kw in ["biểu đồ", "chart", "vẽ", "đồ thị"]):
        return finance_tools.create_spending_chart(), []
        
    if any(kw in text_clean for kw in ["xóa", "delete", "undo", "nhầm"]):
        return finance_tools.delete_last_transaction(), []

    # 2. Trích xuất số tiền (Amount)
    # Ví dụ: 50k, 50.000, 1.5 triệu, 2tr
    amount_match = re.search(r'(\d+(?:[\.,]\d+)?)\s*(k|n|nghìn|tr|triệu|m)?', text_clean)
    if not amount_match:
        return "Xin lỗi (Lite Mode), mình không tìm thấy số tiền. Bạn thử nhập: 'Ăn sáng 50k' xem sao.", []
    
    amount_raw = amount_match.group(1).replace(',', '').replace('.', '')
    unit = amount_match.group(2)
    
    try:
        amount = float(amount_raw)
        if unit in ['k', 'n', 'nghìn']:
            amount *= 1000
        elif unit in ['tr', 'triệu', 'm']:
            amount *= 1000000
    except ValueError:
        return "Có lỗi khi xử lý con số. Vui lòng thử lại.", []

    # 3. Kiểm tra nợ nần (Debt)
    if any(kw in text_clean for kw in ["nợ", "vay", "lend", "debt"]):
        is_lend = any(kw in text_clean for kw in ["cho vay", "lend"])
        d_type = "lend" if is_lend else "debt"
        
        # Trích xuất tên người (tạm thời lấy từ cuối câu nếu đơn giản)
        person = "Ai đó"
        words = text.split()
        for i, word in enumerate(words):
            if word.lower() in ["vay", "nợ", "cho"] and i + 1 < len(words):
                cand = words[i+1].strip(",.?!")
                if cand.lower() not in ["tiền", "mình", "ai"]:
                    person = cand
                    break
        
        return finance_tools.record_debt(person, int(amount), d_type, text), []

    # 4. Phân loại danh mục (Category)
    found_category = "Khác"
    for cat, keywords in CATEGORIES.items():
        if any(kw in text_clean for kw in keywords):
            found_category = cat
            break
            
    # 5. Tạo ghi chú (Note) - Lấy phần text còn lại sau khi bỏ số tiền
    note = text_clean.replace(amount_match.group(0), "").strip()
    if not note: 
        note = found_category
    
    # 6. Gọi tool và trả về thông báo
    return finance_tools.record_expense(int(amount), found_category, note), []
