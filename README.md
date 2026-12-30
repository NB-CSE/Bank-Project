# Bank Project

A full-featured Bank Management Portal built with Python and Streamlit (`app.py`), plus an interactive CLI (`main.py`), backed by thread-safe JSON storage (`data.json`).

## Features
- Account creation with validation and automatic session sign-in
- Quick Demo accounts (`1234` / PIN `1234`, `17eL0k@` / PIN `1342`) for instant testing
- Deposit, withdrawal, and account-to-account money transfer with recipient verification
- Live passbook transaction history with downloadable CSV statements
- Profile/PIN updates and confirmed account deletion

## Run Locally

```bash
pip install -r requirements.txt
streamlit run app.py
```

For the CLI version:

```bash
python main.py
```

## Deploy on Streamlit Community Cloud

[Deploy directly on Streamlit Community Cloud](https://share.streamlit.io/deploy?repository=NB-CSE/Bank-Project&branch=main&mainModule=app.py)
