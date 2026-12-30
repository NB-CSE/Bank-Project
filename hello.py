import json
import random
import string
import threading
from pathlib import Path


class Bank:
    """Backend service for managing bank accounts persisted in data.json."""

    database = Path(__file__).resolve().parent / "data.json"
    _lock = threading.RLock()

    @classmethod
    def load_data(cls):
        with cls._lock:
            path = Path(cls.database)
            if not path.exists():
                return []
            try:
                with open(path, "r", encoding="utf-8") as fs:
                    raw = fs.read().strip()
                    if not raw:
                        return []
                    data = json.loads(raw)
                    return [u for u in data if isinstance(u, dict)] if isinstance(data, list) else []
            except (json.JSONDecodeError, OSError):
                return []

    @classmethod
    def save_data(cls, data):
        with cls._lock:
            path = Path(cls.database)
            path.parent.mkdir(parents=True, exist_ok=True)
            tmp_path = path.with_suffix(".json.tmp")
            try:
                with open(tmp_path, "w", encoding="utf-8") as fs:
                    json.dump(data, fs, indent=4)
                tmp_path.replace(path)
            except OSError:
                with open(path, "w", encoding="utf-8") as fs:
                    json.dump(data, fs, indent=4)

    @staticmethod
    def _is_valid_pin(pin):
        if isinstance(pin, bool) or pin is None:
            return False
        pin_str = str(pin).strip()
        return pin_str.isascii() and pin_str.isdigit() and len(pin_str) == 4

    @staticmethod
    def _is_valid_email(email):
        if not isinstance(email, str):
            return False
        email = email.strip()
        if not email or any(ch.isspace() for ch in email) or email.count("@") != 1:
            return False
        local, domain = email.split("@")
        if not local or "." not in domain:
            return False
        return all(part for part in domain.split("."))

    @staticmethod
    def _parse_whole_number(value):
        if isinstance(value, bool) or value is None:
            return None
        if isinstance(value, float) and not value.is_integer():
            return None
        try:
            return int(value)
        except (TypeError, ValueError):
            return None

    @staticmethod
    def _matches(user, acc_no, pin):
        return (
            isinstance(user, dict)
            and user.get("accountNo.") == str(acc_no).strip()
            and str(user.get("pin")).strip() == str(pin).strip()
        )

    @classmethod
    def generate_account_number(cls, existing=None):
        taken = {u.get("accountNo.") for u in (existing or []) if isinstance(u, dict)}
        while True:
            chars = (
                random.choices(string.ascii_letters, k=3)
                + random.choices(string.digits, k=3)
                + random.choices("!@#$%^&*", k=1)
            )
            random.shuffle(chars)
            acc_no = "".join(chars)
            if acc_no not in taken:
                return acc_no

    @classmethod
    def create_account(cls, name, age, email, pin):
        name_str = name.strip() if isinstance(name, str) else ""
        email_str = email.strip() if isinstance(email, str) else ""
        pin_str = "" if isinstance(pin, bool) or pin is None else str(pin).strip()
        age_int = cls._parse_whole_number(age)

        if not name_str:
            return None, "Name cannot be empty"
        if age_int is None or age_int < 18 or age_int > 120:
            return None, "Age must be between 18 and 120"
        if not cls._is_valid_email(email_str):
            return None, "Please enter a valid email address"
        if not cls._is_valid_pin(pin_str):
            return None, "PIN must be exactly 4 digits"

        with cls._lock:
            data = cls.load_data()
            acc_no = cls.generate_account_number(data)
            user = {
                "name": name_str,
                "age": age_int,
                "email": email_str,
                "pin": pin_str,
                "accountNo.": acc_no,
                "balance": 0,
            }
            data.append(user)
            cls.save_data(data)
            return user, "Account created successfully"

    @classmethod
    def find_user(cls, acc_no, pin):
        if not str(acc_no).strip() or not cls._is_valid_pin(pin):
            return None
        for user in cls.load_data():
            if cls._matches(user, acc_no, pin):
                return user
        return None

    @classmethod
    def deposit(cls, acc_no, pin, amount):
        if not str(acc_no).strip() or not cls._is_valid_pin(pin):
            return False, "Invalid account or PIN"

        amount_int = cls._parse_whole_number(amount)
        with cls._lock:
            data = cls.load_data()
            for user in data:
                if cls._matches(user, acc_no, pin):
                    if amount_int is not None and 0 < amount_int <= 10000:
                        user["balance"] += amount_int
                        cls.save_data(data)
                        return True, f"Deposit successful. New balance: ₹{user['balance']:,}"
                    return False, "Amount must be between 1 and 10000"
        return False, "Invalid account or PIN"

    @classmethod
    def withdraw(cls, acc_no, pin, amount):
        if not str(acc_no).strip() or not cls._is_valid_pin(pin):
            return False, "Invalid account or PIN"

        amount_int = cls._parse_whole_number(amount)
        with cls._lock:
            data = cls.load_data()
            for user in data:
                if cls._matches(user, acc_no, pin):
                    if amount_int is None or amount_int <= 0:
                        return False, "Amount must be greater than 0"
                    if user["balance"] >= amount_int:
                        user["balance"] -= amount_int
                        cls.save_data(data)
                        return True, f"Withdrawal successful. Remaining balance: ₹{user['balance']:,}"
                    return False, "Insufficient balance"
        return False, "Invalid account or PIN"

    @classmethod
    def update_user(cls, acc_no, pin, name=None, email=None, new_pin=None):
        if not str(acc_no).strip() or not cls._is_valid_pin(pin):
            return False, "Invalid account or PIN"

        name_str = name.strip() if isinstance(name, str) else ""
        email_str = email.strip() if isinstance(email, str) else ""
        new_pin_raw = "" if new_pin is None or isinstance(new_pin, bool) else str(new_pin)
        new_pin_str = new_pin_raw.strip()

        if not (name_str or email_str or new_pin_raw):
            return False, "Enter at least one field to update"
        if email_str and not cls._is_valid_email(email_str):
            return False, "Please enter a valid email address"
        if new_pin_raw and not cls._is_valid_pin(new_pin_raw):
            return False, "New PIN must be exactly 4 digits"

        with cls._lock:
            data = cls.load_data()
            for user in data:
                if cls._matches(user, acc_no, pin):
                    if name_str:
                        user["name"] = name_str
                    if email_str:
                        user["email"] = email_str
                    if new_pin_str:
                        user["pin"] = new_pin_str
                    cls.save_data(data)
                    return True, "User details updated"
        return False, "User not found"

    @classmethod
    def delete_user(cls, acc_no, pin):
        if not str(acc_no).strip() or not cls._is_valid_pin(pin):
            return False, "Invalid account or PIN"

        with cls._lock:
            data = cls.load_data()
            for i, user in enumerate(data):
                if cls._matches(user, acc_no, pin):
                    data.pop(i)
                    cls.save_data(data)
                    return True, "Account deleted"
        return False, "Account not found"
