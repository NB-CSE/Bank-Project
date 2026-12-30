# Bank Management System

[![CI Verification](https://github.com/NB-CSE/Bank-Project/actions/workflows/ci.yml/badge.svg)](https://github.com/NB-CSE/Bank-Project/actions/workflows/ci.yml)

Bank Management application copied from [`AkarshVyas/Bank-Management`](https://github.com/AkarshVyas/Bank-Management) with bug fixes, input validation, automated tests, and both **GitHub Pages** and **Streamlit** deployments.

👉 **Live Web App (GitHub Pages):** **[https://nb-cse.github.io/Bank-Project/](https://nb-cse.github.io/Bank-Project/)**

---

## Features
- **Create Account**: Name, age (18–120), valid email, and 4-digit PIN validation (supports leading zeros) with unique generated account numbers.
- **Deposit & Withdraw**: Safe numeric parsing, ₹1–₹10,000 deposit limits, positive withdrawal checks, and balance protection.
- **Show Details**: View account profile cleanly without exposing PINs.
- **Update Info & Delete Account**: Validate new email/PIN updates cleanly and remove closed accounts.
- **3 Interfaces**:
  - **Static Web App (`index.html`)**: Runs directly on GitHub Pages backed by `data.json` + `localStorage`.
  - **Streamlit App (`app.py`)**: Interactive Python web dashboard (`streamlit run app.py`).
  - **CLI App (`main.py`)**: Interactive terminal menu (`python main.py`).

## Demo Accounts (`data.json`)
| Name | Account No | PIN | Initial Balance |
|---|---|---|---:|
| akarsh | `1234` | `1234` | ₹0 |
| harsh patel | `17eL0k@` | `1342` | ₹1,000 |
| Akarsh vyas | `x2N@G46` | `2345` | ₹0 |

---

## Run Locally

### Streamlit Dashboard
```bash
pip install -r requirements.txt
streamlit run app.py
```

### Interactive CLI
```bash
python main.py
```

### Tests
```bash
python -m unittest discover -s tests -v
```

---

## Deploy on Streamlit Community Cloud
[Deploy directly on Streamlit Community Cloud](https://share.streamlit.io/deploy?repository=NB-CSE/Bank-Project&branch=main&mainModule=app.py)
