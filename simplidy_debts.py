import heapq

# --- PHẦN 1: CẤU TRÚC DỮ LIỆU ĐẦU VÀO TỐI ƯU ---
# Input nên là một List các Tuples: (Người trả, Người nhận, Số tiền)
# Ví dụ: transactions = [('Alice', 'Bob', 100), ('Bob', 'Charlie', 50)]

def calculate_net_balance(transactions):
    """
    Giai đoạn 1: Tính toán Net Balance (Số dư ròng)
    Độ phức tạp: O(E) - E là số lượng giao dịch
    Input: Danh sách giao dịch [(debtor, creditor, amount), ...]
    Output: Hash Map { 'User': amount }
    """
    balance_map = {}
    
    for debtor, creditor, amount in transactions:        
        balance_map[debtor] = balance_map.get(debtor, 0) - amount # Người trả bị trừ tiền        
        balance_map[creditor] = balance_map.get(creditor, 0) + amount # Người nhận được cộng tiền
        
    return balance_map

def build_heaps(balance_map):
    """
    Giai đoạn 2: Xây dựng Heaps (Phân loại User)
    Độ phức tạp: O(N) - N là số lượng người dùng
    Input: Hash Map balance
    Output: (min_heap_debtors, max_heap_creditors)
    """
    debtors = []   # Min-Heap cho người nợ (giá trị âm)
    creditors = [] # Max-Heap cho chủ nợ (giá trị dương)
    
    for person, amount in balance_map.items():
        if amount == 0:
            continue # Settled: Đã hòa vốn, bỏ qua
            
        if amount < 0:            
            heapq.heappush(debtors, (amount, person)) # Nhóm Debtor: Giữ nguyên giá trị âm để dùng Min-Heap
        else:
            # Nhóm Creditor: Python mặc định là Min-Heap.
            # Để lấy ra người có số dư dương lớn nhất (Max-Heap),
            # ta lưu giá trị đối (số âm) của họ vào Heap.
            heapq.heappush(creditors, (-amount, person))
            
    return debtors, creditors

def greedy_simplify(debtors, creditors):
    """
    Giai đoạn 3: Vòng lặp Tham lam (Greedy Loop)
    Độ phức tạp: O(N log N)
    Input: 2 Heaps
    Output: Danh sách giao dịch tối ưu
    """
    optimized_transactions = []
    
    # Chạy khi cả 2 danh sách đều còn người
    while debtors and creditors:
        # 1. Lấy ra người nợ nhiều nhất (D_max) và chủ nợ lớn nhất (C_max)
        debt_val, debtor = heapq.heappop(debtors)
        credit_val_neg, creditor = heapq.heappop(creditors)
        
        # Chuyển lại giá trị dương để tính toán
        credit_val = -credit_val_neg
        
        # 2. Tính số tiền giao dịch = min(|D_max|, C_max)
        amount = min(-debt_val, credit_val)
        
        # Làm tròn 2 chữ số thập phân (để tránh lỗi floating point 0.00000001)
        amount = round(amount, 2)
        
        # 3. Ghi nhận giao dịch
        optimized_transactions.append({
            "from_user": debtor,
            "to_user": creditor,
            "amount": amount
        })
        
        # 4. Cập nhật số dư còn lại
        remaining_debt = debt_val + amount      # Vẫn là số âm hoặc về 0
        remaining_credit = credit_val - amount  # Vẫn là số dương hoặc về 0
        
        # Làm tròn để so sánh với 0 chính xác hơn
        remaining_debt = round(remaining_debt, 2)
        remaining_credit = round(remaining_credit, 2)
        
        # 5. Nếu chưa trả hết nợ (khác 0), đẩy lại vào Heap
        if remaining_debt < 0:
            heapq.heappush(debtors, (remaining_debt, debtor))
            
        # Nếu chưa nhận đủ tiền (khác 0), đẩy lại vào Heap
        if remaining_credit > 0:
            heapq.heappush(creditors, (-remaining_credit, creditor))
            
    return optimized_transactions

# --- CHƯƠNG TRÌNH CHÍNH (MAIN) ---
if __name__ == "__main__":
    # Dữ liệu đầu vào (Input): Danh sách Tuple (Optimal Data Structure)
    # Kịch bản: A nợ B 100, B nợ C 100, D nợ A 30
    # Kỳ vọng: D trả C 30, A trả C 70 (B thoát, A giảm nợ)
    raw_transactions = [
        ("Gabe", "Bob", 30),
        ("Gabe", "David", 10),
        ("Fred", "Bob", 10),
        ("Fred", "Charlie", 30),
        ("Fred", "David", 10),
        ("Fred", "Ema", 10),
        ("Bob", "Charlie", 40),
        ("Charlie", "David", 20),
        ("David", "Ema", 50)
    ]
    
    print("1. Tính toán Net Balance")
    balances = calculate_net_balance(raw_transactions)
    print("Net Balance:", balances)
    
    print("\n2. Xây dựng Heaps")
    debtor_heap, creditor_heap = build_heaps(balances)
    print(f"Debtors (Heap): {debtor_heap}")
    print(f"Creditors (Heap): {creditor_heap} (Lưu ý: Creditors lưu số âm để giả lập Max Heap)")
    
    print("\n3. Kết quả cuối cùng")
    final_result = greedy_simplify(debtor_heap, creditor_heap)
    
    for txn in final_result:
        print(txn)