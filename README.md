# Bank Management Portal

[![CI Verification](https://github.com/NB-CSE/Bank-Project/actions/workflows/ci.yml/badge.svg)](https://github.com/NB-CSE/Bank-Project/actions/workflows/ci.yml)

A full-featured Bank Management Portal available as a **Live Web App**, a **Streamlit Dashboard (`app.py`)**, and an **Interactive CLI (`main.py`)**, backed by thread-safe JSON persistence (`hello.py` + `data.json`).

👉 **Live Web Portal (GitHub Pages):** **[https://nb-cse.github.io/Bank-Project/](https://nb-cse.github.io/Bank-Project/)**

---

## Features
- **Account Creation & Auth**: Full validation (age 18–120, email format, 4-digit PIN, optional opening deposit `₹0–₹10,000`) with automatic session sign-in.
- **Quick Demo Accounts**: Instant 1-click login (`1234` / PIN `1234`, `17eL0k@` / PIN `1342`, `x2N@G46` / PIN `2345`).
- **Deposit & Withdrawal**: Whole-number validation, ₹10,000 deposit limit, and balance protection.
- **Account-to-Account Transfers**: Live recipient account lookup & verification, self-transfer guard, and atomic debit/credit passbook entries.
- **Live Passbook & CSV Export**: Searchable transaction history with instant CSV statement downloads.
- **Profile & Security Management**: Update name, email, or PIN, or permanently close an account with PIN confirmation.

---

## Run Locally

### Option 1: Streamlit Web App
```bash
pip install -r requirements.txt
streamlit run app.py
```

### Option 2: Interactive CLI
```bash
python main.py
```

### Option 3: Static Web App (`index.html`)
```bash
python -m http.server 8000
```
Open `http://localhost:8000` in your browser.

---

## Run Tests
```bash
python -m unittest discover -s tests -v
```

---

## Deploy on Streamlit Community Cloud
[Deploy directly on Streamlit Community Cloud](https://share.streamlit.io/deploy?repository=NB-CSE/Bank-Project&branch=main&mainModule=app.py)
