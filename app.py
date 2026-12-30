import streamlit as st
from hello import Bank

st.set_page_config(page_title="Simple Bank App", page_icon="🏦", layout="centered")
st.title("🏦 Welcome to Streamlit Bank")

menu = st.sidebar.selectbox(
    "Choose Action",
    ["Create Account", "Deposit", "Withdraw", "Show Details", "Update Info", "Delete Account"],
)

with st.sidebar:
    st.divider()
    st.caption("Demo Accounts:")
    st.caption("• `1234` (PIN: `1234`)")
    st.caption("• `17eL0k@` (PIN: `1342`)")
    st.caption("• `x2N@G46` (PIN: `2345`)")


def _validate_credentials(acc_no, pin):
    if not acc_no.strip() or not pin.strip():
        st.warning("Please enter both Account Number and 4-digit PIN.")
        return False
    if not Bank._is_valid_pin(pin):
        st.error("PIN must be exactly 4 digits.")
        return False
    return True


if menu == "Create Account":
    st.subheader("Create New Account")
    name = st.text_input("Your Name")
    age = st.number_input("Your Age", min_value=0, max_value=120, value=18, step=1)
    email = st.text_input("Your Email")
    pin = st.text_input("4-digit PIN", type="password", max_chars=4)

    if st.button("Create", type="primary"):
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
    amount = st.number_input("Amount", min_value=1, max_value=10000, value=500, step=100)

    if st.button("Deposit", type="primary"):
        if _validate_credentials(acc_no, pin):
            success, msg = Bank.deposit(acc_no, pin, int(amount))
            st.success(msg) if success else st.error(msg)

elif menu == "Withdraw":
    st.subheader("Withdraw Money")
    acc_no = st.text_input("Account Number")
    pin = st.text_input("PIN", type="password", max_chars=4)
    amount = st.number_input("Amount", min_value=1, value=100, step=50)

    if st.button("Withdraw", type="primary"):
        if _validate_credentials(acc_no, pin):
            success, msg = Bank.withdraw(acc_no, pin, int(amount))
            st.success(msg) if success else st.error(msg)

elif menu == "Show Details":
    st.subheader("Account Details")
    acc_no = st.text_input("Account Number")
    pin = st.text_input("PIN", type="password", max_chars=4)

    if st.button("Show", type="primary"):
        if _validate_credentials(acc_no, pin):
            user = Bank.find_user(acc_no, pin)
            if user:
                safe_user = {k: v for k, v in user.items() if k != "pin"}
                st.json(safe_user)
            else:
                st.error("No account found")

elif menu == "Update Info":
    st.subheader("Update Your Info")
    acc_no = st.text_input("Account Number")
    pin = st.text_input("Current PIN", type="password", max_chars=4)

    name = st.text_input("New Name (Optional)")
    email = st.text_input("New Email (Optional)")
    new_pin = st.text_input("New PIN (Optional)", type="password", max_chars=4)

    if st.button("Update", type="primary"):
        if _validate_credentials(acc_no, pin):
            success, msg = Bank.update_user(acc_no, pin, name, email, new_pin)
            st.success(msg) if success else st.error(msg)

elif menu == "Delete Account":
    st.subheader("Delete Account")
    acc_no = st.text_input("Account Number")
    pin = st.text_input("PIN", type="password", max_chars=4)

    if st.button("Delete", type="primary"):
        if _validate_credentials(acc_no, pin):
            success, msg = Bank.delete_user(acc_no, pin)
            st.success(msg) if success else st.error(msg)
