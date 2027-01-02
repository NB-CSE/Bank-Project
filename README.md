# Bank Management Portal

[![CI Verification](https://github.com/NB-CSE/Bank-Project/actions/workflows/ci.yml/badge.svg)](https://github.com/NB-CSE/Bank-Project/actions/workflows/ci.yml)

A modern, full-featured Bank Management Portal featuring a **Live GitHub Pages Web App (`index.html`)**, a **100% Python Streamlit Dashboard (`app.py`)**, and an **Interactive CLI (`main.py`)**, backed by thread-safe JSON storage (`hello.py` + `data.json`).

👉 **Live Web Portal (GitHub Pages):** **[https://nb-cse.github.io/Bank-Project/](https://nb-cse.github.io/Bank-Project/)**  
👉 **Streamlit Cloud Deploy:** **[Deploy `app.py` on Streamlit Community Cloud](https://share.streamlit.io/deploy?repository=NB-CSE/Bank-Project&branch=main&mainModule=app.py)**

---

## Creative & Core Features
- **Interactive Virtual Debit Card**: Toggle account number reveal/mask, copy account ID, and view account tier (`Savings` / `Current` / `Salary`).
- **Quick Demo Accounts**: 1-click sign-in for `1234` (`PIN: 1234`), `17eL0k@` (`PIN: 1342`), and `x2N@G46` (`PIN: 2345`), with one-click demo reset.
- **Live Cashflow Visualization**: SVG analytics + Streamlit bar charts comparing Credits vs. Debits.
- **Deposits, Withdrawals & Utility Bill Pay**: Quick amount chips and category billing (Electricity, Mobile Recharge, Broadband, House Rent, Credit Card).
- **Atomic Account-to-Account Transfers**: Live recipient lookup & verification badge, self-transfer guard, and simultaneous passbook ledger entries.
- **Passbook Search, Digital Receipts & CSV Export**: Filter transactions, open printable transaction receipts, and download statements as CSV.
- **FD Maturity Planner**: Quarterly-compounded Fixed Deposit returns estimator built right into the dashboard.
- **Profile & Security Settings**: Update name, email, or 4-digit PIN, or close an account with PIN confirmation.

---

## Run Locally

### 1. Streamlit Web App
```bash
pip install -r requirements.txt
streamlit run app.py
```

### 2. Interactive CLI
```bash
python main.py
```

### 3. Automated Tests
```bash
python -m unittest discover -s tests -v
```
