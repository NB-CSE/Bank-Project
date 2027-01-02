import csv
import io
import streamlit as st
from hello import Bank

st.set_page_config(page_title="Bank Management Portal", page_icon="🏦", layout="centered")

DEMO_CREDENTIALS = [
    ("1234", "1234", "Akarsh Sharma (Savings)"),
    ("17eL0k@", "1342", "Harsh Patel (Savings)"),
    ("x2N@G46", "2345", "Akarsh Vyas (Current)"),
]

BILL_CATEGORIES = ["Electricity Bill", "Mobile Recharge", "Broadband / Wi-Fi", "House Rent", "Credit Card Bill"]


def set_flash(level, message):
    st.session_state["flash"] = (level, message)


def show_flash():
    flash = st.session_state.pop("flash", None)
    if flash:
        level, msg = flash
        getattr(st, level, st.info)(msg)


def transactions_to_csv(transactions):
    buf = io.StringIO()
    writer = csv.DictWriter(
        buf,
        fieldnames=["id", "timestamp", "type", "amount", "balance_after", "counterparty", "note"],
    )
    writer.writeheader()
    for tx in transactions:
        writer.writerow(
            {
                "id": tx.get("id", ""),
                "timestamp": tx.get("timestamp", ""),
                "type": tx.get("type", ""),
                "amount": tx.get("amount", 0),
                "balance_after": tx.get("balance_after", 0),
                "counterparty": tx.get("counterparty", ""),
                "note": tx.get("note", ""),
            }
        )
    return buf.getvalue()


def render_auth_screen():
    st.title("🏦 Bank Management Portal")
    st.caption(
        "Digital banking dashboard with instant demo accounts, live transfers, utility bill payments, "
        "FD maturity planner, and CSV passbook statements."
    )
    show_flash()

    sign_in_tab, create_tab, demo_tab = st.tabs(["Sign In", "Create Account", "Quick Demo"])

    with sign_in_tab:
        with st.form("sign_in_form"):
            acc_no = st.text_input("Account Number", placeholder="e.g. BK123456 or 1234")
            pin = st.text_input("4-digit PIN", type="password", max_chars=4)
            submitted = st.form_submit_button("Sign In", type="primary", width="stretch")

        if submitted:
            if not acc_no.strip() or not pin.strip():
                st.warning("Enter both your Account Number and 4-digit PIN.")
            else:
                user = Bank.find_user(acc_no, pin)
                if user:
                    st.session_state["auth"] = {"acc_no": user["accountNo."], "pin": pin.strip()}
                    set_flash("success", f"Welcome back, {user['name']}!")
                    st.rerun()
                else:
                    st.error("Invalid Account Number or PIN.")

    with create_tab:
        with st.form("create_account_form"):
            name = st.text_input("Full Name")
            c1, c2 = st.columns(2)
            with c1:
                age = st.number_input("Age", min_value=0, max_value=120, value=18, step=1)
            with c2:
                acc_type = st.selectbox("Account Type", Bank.ACCOUNT_TYPES)
            email = st.text_input("Email Address")
            c3, c4 = st.columns(2)
            with c3:
                pin = st.text_input("Choose 4-digit PIN", type="password", max_chars=4)
            with c4:
                initial_deposit = st.number_input(
                    "Opening Deposit (₹)", min_value=0, max_value=10000, value=500, step=100
                )
            created = st.form_submit_button("Open Bank Account", type="primary", width="stretch")

        if created:
            if not name.strip() or not email.strip() or not pin.strip():
                st.warning("Please fill in your name, email, and 4-digit PIN.")
            else:
                user, msg = Bank.create_account(name, int(age), email, pin, int(initial_deposit), acc_type)
                if user:
                    st.session_state["auth"] = {"acc_no": user["accountNo."], "pin": pin.strip()}
                    st.session_state["new_account_banner"] = user["accountNo."]
                    set_flash("success", f"{msg}! Save your new Account Number: {user['accountNo.']}")
                    st.rerun()
                else:
                    st.error(msg)

    with demo_tab:
        st.write("Try all features instantly with pre-loaded demo accounts (live transfers work across all of them):")
        available = [(acc, pin, label) for acc, pin, label in DEMO_CREDENTIALS if Bank.find_user(acc, pin)]
        if not available:
            st.info("No default demo accounts remain in data.json. Open the Create Account tab to register a new account.")
        else:
            for acc, pin, label in available:
                col_info, col_btn = st.columns([3, 1])
                with col_info:
                    st.markdown(f"**{label}**  \nAccount: `{acc}` • PIN: `{pin}`")
                with col_btn:
                    if st.button("Use Demo", key=f"demo_{acc}", width="stretch"):
                        st.session_state["auth"] = {"acc_no": acc, "pin": pin}
                        set_flash("info", f"Signed into {label}.")
                        st.rerun()


def render_dashboard(user, auth):
    acc_no = user["accountNo."]
    pin = auth["pin"]

    if st.session_state.pop("clear_transfer_to", False):
        st.session_state["transfer_to_acc"] = ""

    with st.sidebar:
        st.subheader("Signed In")
        st.markdown(f"**{user['name']}** (`{user.get('account_type', 'Savings')}`)")
        st.caption(f"Account No: `{acc_no}`")
        st.metric("Available Balance", f"₹{user['balance']:,}")
        if st.button("Sign Out", width="stretch"):
            st.session_state.pop("auth", None)
            st.session_state.pop("new_account_banner", None)
            st.session_state.pop("transfer_to_acc", None)
            set_flash("info", "Signed out successfully.")
            st.rerun()
        st.divider()
        st.caption("Tip: Transfer funds to `17eL0k@`, `1234`, or `x2N@G46` to test live transfers.")

    st.title(f"🏦 Welcome, {user['name']}")
    show_flash()

    new_acc = st.session_state.pop("new_account_banner", None)
    if new_acc:
        st.info("Your account is ready. Copy and keep your Account Number safe for future logins:")
        st.code(new_acc, language=None)

    txns, _ = Bank.get_transactions(acc_no, pin)
    total_in = sum(t.get("amount", 0) for t in txns if t.get("type") in ("deposit", "transfer_in"))
    total_out = sum(t.get("amount", 0) for t in txns if t.get("type") in ("withdraw", "transfer_out"))

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Current Balance", f"₹{user['balance']:,}")
    c2.metric("Total Credits", f"₹{total_in:,}")
    c3.metric("Total Debits", f"₹{total_out:,}")
    c4.metric("Transactions", f"{len(txns)}")

    overview_tab, deposit_tab, withdraw_tab, transfer_tab, fd_tab, settings_tab = st.tabs(
        ["Overview & Passbook", "Deposit", "Withdraw & Bills", "Transfer", "FD Planner", "Account Settings"]
    )

    with overview_tab:
        st.subheader("Digital Card & Profile")
        col_a, col_b = st.columns(2)
        with col_a:
            st.write(f"**Holder Name:** {user['name']}")
            st.write(f"**Account Type:** {user.get('account_type', 'Savings')}")
            st.write(f"**Email:** {user['email']}")
            st.write(f"**Age:** {user['age']}")
        with col_b:
            st.write("**Virtual Card / Account Number:**")
            st.code(acc_no, language=None)
            if user.get("created_at"):
                st.caption(f"Opened: {user['created_at']}")

        if txns:
            st.subheader("Cashflow Breakdown")
            st.bar_chart({"Credits (₹)": [total_in], "Debits (₹)": [total_out]})

        st.subheader("Passbook / Transaction History")
        if txns:
            search_q = st.text_input("Filter passbook", placeholder="Search note, type, ref ID...").strip().lower()
            filtered = [
                t
                for t in txns
                if not search_q
                or search_q in t.get("type", "").lower()
                or search_q in t.get("note", "").lower()
                or search_q in t.get("counterparty", "").lower()
                or search_q in t.get("id", "").lower()
            ]
            if filtered:
                display_rows = [
                    {
                        "Timestamp": t.get("timestamp", ""),
                        "Type": t.get("type", "").replace("_", " ").title(),
                        "Amount (₹)": t.get("amount", 0),
                        "Balance After (₹)": t.get("balance_after", 0),
                        "Details": t.get("note", "") or t.get("counterparty", ""),
                        "Ref ID": t.get("id", ""),
                    }
                    for t in filtered
                ]
                st.dataframe(display_rows, width="stretch", hide_index=True)
            else:
                st.info("No transactions matched your search.")
            st.download_button(
                "Download Statement (CSV)",
                data=transactions_to_csv(txns),
                file_name=f"statement_{acc_no}.csv",
                mime="text/csv",
            )
        else:
            st.info("No transactions recorded yet. Try depositing or transferring funds.")

    with deposit_tab:
        st.subheader("Deposit Money")
        st.caption("Limit: ₹1 to ₹10,000 per deposit.")
        with st.form("deposit_form"):
            amount = st.number_input("Deposit Amount (₹)", min_value=1, max_value=10000, value=500, step=100)
            note = st.text_input("Note (Optional)", placeholder="e.g. Monthly savings")
            dep_submit = st.form_submit_button("Deposit Funds", type="primary")

        if dep_submit:
            ok, msg = Bank.deposit(acc_no, pin, int(amount), note=note)
            if ok:
                set_flash("success", msg)
                st.rerun()
            else:
                st.error(msg)

    with withdraw_tab:
        st.subheader("Withdraw Money & Pay Bills")
        st.caption(f"Available Balance: ₹{user['balance']:,}")
        default_wd = min(100, max(1, int(user["balance"])))
        with st.form("withdraw_form"):
            mode = st.selectbox("Payment Mode", ["Cash Withdrawal"] + BILL_CATEGORIES)
            amount = st.number_input("Amount (₹)", min_value=1, value=default_wd, step=50)
            note = st.text_input("Note / Consumer ID (Optional)", placeholder="e.g. ATM cash or Bill ref")
            wd_submit = st.form_submit_button("Complete Payment", type="primary")

        if wd_submit:
            final_note = note.strip() or mode
            if mode != "Cash Withdrawal" and note.strip():
                final_note = f"{mode}: {note.strip()}"
            ok, msg = Bank.withdraw(acc_no, pin, int(amount), note=final_note)
            if ok:
                set_flash("success", msg)
                st.rerun()
            else:
                st.error(msg)

    with transfer_tab:
        st.subheader("Transfer Money")
        st.caption(f"Available Balance: ₹{user['balance']:,}")
        to_acc = st.text_input(
            "Recipient Account Number",
            placeholder="e.g. 17eL0k@ or BK123456",
            key="transfer_to_acc",
        )
        if to_acc.strip():
            if to_acc.strip() == acc_no:
                st.warning("You cannot transfer money to your own account.")
            else:
                recipient = Bank.get_recipient_preview(to_acc)
                if recipient:
                    st.success(
                        f"Verified Recipient: **{recipient['name']}** (`{recipient['accountNo.']}` • {recipient['account_type']})"
                    )
                else:
                    st.error("Recipient account number not found.")

        default_tx = min(100, max(1, int(user["balance"])))
        with st.form("transfer_form"):
            tx_amount = st.number_input("Transfer Amount (₹)", min_value=1, value=default_tx, step=50)
            tx_note = st.text_input("Remark (Optional)", placeholder="e.g. Rent split")
            tr_submit = st.form_submit_button("Send Money", type="primary")

        if tr_submit:
            if not to_acc.strip():
                st.warning("Enter a recipient account number above.")
            else:
                ok, msg = Bank.transfer(acc_no, pin, to_acc, int(tx_amount), note=tx_note)
                if ok:
                    st.session_state["clear_transfer_to"] = True
                    set_flash("success", msg)
                    st.rerun()
                else:
                    st.error(msg)

    with fd_tab:
        st.subheader("Fixed Deposit (FD) Maturity Planner")
        st.caption("Estimate quarterly-compounded returns on your savings.")
        fc1, fc2, fc3 = st.columns(3)
        with fc1:
            fd_p = st.number_input("Investment (₹)", min_value=1000, max_value=10000000, value=50000, step=5000)
        with fc2:
            fd_r = st.number_input("Interest Rate (% p.a.)", min_value=0.0, max_value=20.0, value=7.2, step=0.1)
        with fc3:
            fd_y = st.number_input("Tenure (Years)", min_value=1, max_value=30, value=5, step=1)

        maturity, interest = Bank.calculate_fd_maturity(fd_p, fd_r, fd_y)
        m1, m2, m3 = st.columns(3)
        m1.metric("Invested Principal", f"₹{fd_p:,.2f}")
        m2.metric("Interest Earned", f"₹{interest:,.2f}")
        m3.metric("Maturity Value", f"₹{maturity:,.2f}")

    with settings_tab:
        st.subheader("Update Profile & Security")
        with st.form("update_profile_form"):
            new_name = st.text_input("New Name (Optional)", placeholder=user["name"])
            new_email = st.text_input("New Email (Optional)", placeholder=user["email"])
            new_pin = st.text_input("New 4-digit PIN (Optional)", type="password", max_chars=4)
            upd_submit = st.form_submit_button("Save Changes", type="primary")

        if upd_submit:
            ok, msg = Bank.update_user(acc_no, pin, new_name, new_email, new_pin)
            if ok:
                if new_pin.strip():
                    st.session_state["auth"]["pin"] = new_pin.strip()
                set_flash("success", msg)
                st.rerun()
            else:
                st.error(msg)

        st.divider()
        st.subheader("Danger Zone — Close Account")
        with st.form("delete_account_form"):
            confirm_pin = st.text_input("Confirm Current 4-digit PIN", type="password", max_chars=4)
            confirm_box = st.checkbox("I permanently want to delete this account and all its transaction history")
            del_submit = st.form_submit_button("Delete My Account")

        if del_submit:
            if not confirm_pin.strip():
                st.warning("Enter your current PIN to confirm.")
            elif confirm_pin.strip() != pin:
                st.error("Current PIN does not match.")
            elif not confirm_box:
                st.warning("Please check the confirmation box first.")
            else:
                ok, msg = Bank.delete_user(acc_no, pin)
                if ok:
                    st.session_state.pop("auth", None)
                    st.session_state.pop("transfer_to_acc", None)
                    set_flash("info", msg)
                    st.rerun()
                else:
                    st.error(msg)


def main():
    auth = st.session_state.get("auth")
    if auth:
        user = Bank.find_user(auth.get("acc_no", ""), auth.get("pin", ""))
        if user:
            render_dashboard(user, auth)
            return
        st.session_state.pop("auth", None)

    render_auth_screen()


if __name__ == "__main__":
    main()
