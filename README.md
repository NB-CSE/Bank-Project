# Bank Management Project

[![CI Verification](https://github.com/NB-CSE/Bank-Project/actions/workflows/ci.yml/badge.svg)](https://github.com/NB-CSE/Bank-Project/actions/workflows/ci.yml)

100% Python Bank Management application built with Streamlit (`app.py`), CLI (`main.py`), and JSON persistence (`hello.py` + `data.json`), keeping the original Simple Bank App layout and theme while fixing validation, PIN handling, and error crashes.

---

## Run Locally

### Streamlit App
```bash
pip install -r requirements.txt
streamlit run app.py
```

### Interactive CLI
```bash
python main.py
```

### Run Tests
```bash
python -m unittest discover -s tests -v
```

---

## Deploy on Streamlit Community Cloud
[Deploy directly on Streamlit Community Cloud](https://share.streamlit.io/deploy?repository=NB-CSE/Bank-Project&branch=main&mainModule=app.py)
