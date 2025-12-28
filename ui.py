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
# STREAMLIT UI
# ===============================

st.set_page_config(page_title="Debt Simplification", layout="centered")

st.title("💸 Debt Simplification using Greedy + Heap")
st.markdown(
    """
    **Input:** Danh sách giao dịch *(Người trả → Người nhận → Số tiền)*  
    **Output:** Danh sách giao dịch **tối ưu** (ít giao dịch nhất)
    """
)

# -------- INPUT --------
st.subheader("📥 Nhập dữ liệu giao dịch")

example_data = [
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

use_example = st.checkbox("Dùng dữ liệu mẫu", value=True)

transactions = []

if use_example:
    transactions = example_data
    st.info("Đang dùng dữ liệu mẫu")
else:
    st.write("Nhập từng giao dịch:")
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
        # STEP 1
        balances = calculate_net_balance(transactions)
        balance_df = pd.DataFrame(
            balances.items(), columns=["User", "Net Balance"]
        )

        st.subheader("1️⃣ Net Balance")
        st.dataframe(balance_df, use_container_width=True)

        # STEP 2
        debtors, creditors = build_heaps(balances)

        st.subheader("2️⃣ Heaps")
        col1, col2 = st.columns(2)
        with col1:
            st.write("🟥 Debtors (nợ)")
            st.write(debtors)
        with col2:
            st.write("🟩 Creditors (nhận)")
            st.write(creditors)

        # STEP 3
        result = greedy_simplify(debtors, creditors)

        st.subheader("3️⃣ Giao dịch tối ưu")
        if result:
            result_df = pd.DataFrame(result)
            st.success(
                f"✅ Tối ưu từ {len(transactions)} → {len(result)} giao dịch")
            st.dataframe(result_df, use_container_width=True)
        else:
            st.warning("Không có giao dịch cần tối ưu")

# -------- FOOTER --------
st.markdown("---")
st.caption("Greedy + Heap | Time Complexity: O(N log N)")
