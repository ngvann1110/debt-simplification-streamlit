import streamlit as st
import heapq
import pandas as pd

# ===============================
# LOGIC GỐC (GIỮ NGUYÊN)
# ===============================


def calculate_net_balance(transactions):
    balance_map = {}
    for debtor, creditor, amount in transactions:
        balance_map[debtor] = balance_map.get(debtor, 0) - amount
        balance_map[creditor] = balance_map.get(creditor, 0) + amount
    return balance_map


def build_heaps(balance_map):
    debtors = []
    creditors = []

    for person, amount in balance_map.items():
        if amount == 0:
            continue
        if amount < 0:
            heapq.heappush(debtors, (amount, person))
        else:
            heapq.heappush(creditors, (-amount, person))

    return debtors, creditors


def greedy_simplify(debtors, creditors):
    optimized_transactions = []

    while debtors and creditors:
        debt_val, debtor = heapq.heappop(debtors)
        credit_val_neg, creditor = heapq.heappop(creditors)

        credit_val = -credit_val_neg
        amount = round(min(-debt_val, credit_val), 2)

        optimized_transactions.append({
            "From": debtor,
            "To": creditor,
            "Amount": amount
        })

        remaining_debt = round(debt_val + amount, 2)
        remaining_credit = round(credit_val - amount, 2)

        if remaining_debt < 0:
            heapq.heappush(debtors, (remaining_debt, debtor))
        if remaining_credit > 0:
            heapq.heappush(creditors, (-remaining_credit, creditor))

    return optimized_transactions


# ===============================
# STREAMLIT UI (ĐÃ RÚT GỌN)
# ===============================

st.set_page_config(page_title="Debt Simplification", layout="centered")
st.title("💸 Debt Simplification")

st.markdown(
    """
    **Nhập danh sách giao dịch** *(Người trả → Người nhận → Số tiền)*  
    Hệ thống sẽ **tự động tối ưu số lượng giao dịch cần thực hiện**.
    """
)

# -------- INPUT --------
st.subheader("📥 Nhập dữ liệu giao dịch")

transactions = []
n = st.number_input("Số giao dịch", min_value=1, max_value=50, value=3)

for i in range(n):
    col1, col2, col3 = st.columns(3)
    with col1:
        debtor = st.text_input(f"Người trả #{i+1}", key=f"d{i}")
    with col2:
        creditor = st.text_input(f"Người nhận #{i+1}", key=f"c{i}")
    with col3:
        amount = st.number_input(
            f"Số tiền #{i+1}", min_value=0.0, step=1.0, key=f"a{i}"
        )

    if debtor and creditor and amount > 0:
        transactions.append((debtor, creditor, amount))

# -------- PROCESS --------
if st.button("🚀 Chạy thuật toán"):

    if not transactions:
        st.error("❌ Chưa có giao dịch hợp lệ")
    else:
        balances = calculate_net_balance(transactions)
        debtors, creditors = build_heaps(balances)
        result = greedy_simplify(debtors, creditors)

        st.subheader("📤 Giao dịch tối ưu")
        if result:
            result_df = pd.DataFrame(result)
            st.success(
                f"✅ Tối ưu từ {len(transactions)} → {len(result)} giao dịch"
            )
            st.dataframe(result_df, use_container_width=True)
        else:
            st.warning("Không có giao dịch cần tối ưu")

# -------- FOOTER --------
st.markdown("---")
st.caption("NHÓM 1: NÔNG ĐỨC HOÀNG - NGUYỄN THỊ VÂN - PHAN THỊ THU PHƯỢNG")
st.caption("© 2025 All rights reserved.")
