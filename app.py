import streamlit as st
from uni import Bank

st.set_page_config(page_title="Simple Bank App", layout="centered")
st.title("🏦 Welcome to Streamlit Bank")

menu = st.sidebar.selectbox(
    "Choose Action",
    ["Create Account", "Deposit", "Withdraw", "Show Details", "Update Info", "Delete Account"],
)

if menu == "Create Account":
    st.subheader("Create New Account")
    name = st.text_input("Your Name")
    age = st.number_input("Your Age", min_value=0, value=18, step=1)
    email = st.text_input("Your Email")
    pin = st.text_input("4-digit PIN", type="password", max_chars=4)

    if st.button("Create"):
        if name.strip() and email.strip() and pin.strip():
            user, msg = Bank.create_account(name, int(age), email, pin)
            if user:
                st.success(msg)
                st.info(f"Your Account Number: {user['accountNo.']}")
            else:
                st.error(msg)
        else:
            st.warning("Fill all fields")

elif menu == "Deposit":
    st.subheader("Deposit Money")
    acc_no = st.text_input("Account Number")
    pin = st.text_input("PIN", type="password", max_chars=4)
    amount = st.number_input("Amount", min_value=1, max_value=10000, step=1)

    if st.button("Deposit"):
        if acc_no.strip() and pin.strip():
            success, msg = Bank.deposit(acc_no, pin, int(amount))
            st.success(msg) if success else st.error(msg)
        else:
            st.warning("Enter account number and PIN")

elif menu == "Withdraw":
    st.subheader("Withdraw Money")
    acc_no = st.text_input("Account Number")
    pin = st.text_input("PIN", type="password", max_chars=4)
    amount = st.number_input("Amount", min_value=1, step=1)

    if st.button("Withdraw"):
        if acc_no.strip() and pin.strip():
            success, msg = Bank.withdraw(acc_no, pin, int(amount))
            st.success(msg) if success else st.error(msg)
        else:
            st.warning("Enter account number and PIN")

elif menu == "Show Details":
    st.subheader("Account Details")
    acc_no = st.text_input("Account Number")
    pin = st.text_input("PIN", type="password", max_chars=4)

    if st.button("Show"):
        if acc_no.strip() and pin.strip():
            user = Bank.find_user(acc_no, pin)
            if user:
                details = {k: v for k, v in user.items() if k != "pin"}
                st.json(details)
            else:
                st.error("Invalid account number or PIN")
        else:
            st.warning("Enter account number and PIN")

elif menu == "Update Info":
    st.subheader("Update Your Info")
    acc_no = st.text_input("Account Number")
    pin = st.text_input("Current PIN", type="password", max_chars=4)

    name = st.text_input("New Name (Optional)")
    email = st.text_input("New Email (Optional)")
    new_pin = st.text_input("New PIN (Optional)", type="password", max_chars=4)

    if st.button("Update"):
        if acc_no.strip() and pin.strip():
            success, msg = Bank.update_user(acc_no, pin, name, email, new_pin)
            st.success(msg) if success else st.error(msg)
        else:
            st.warning("Enter account number and current PIN")

elif menu == "Delete Account":
    st.subheader("Delete Account")
    acc_no = st.text_input("Account Number")
    pin = st.text_input("PIN", type="password", max_chars=4)
    confirm = st.checkbox("I confirm I want to delete this account")

    if st.button("Delete"):
        if not acc_no.strip() or not pin.strip():
            st.warning("Enter account number and PIN")
        elif not confirm:
            st.warning("Please confirm account deletion first")
        else:
            success, msg = Bank.delete_user(acc_no, pin)
            st.success(msg) if success else st.error(msg)
