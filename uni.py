import json
import random
import string
from pathlib import Path


class Bank:
    database = Path(__file__).resolve().parent / "data.json"

    @classmethod
    def load_data(cls):
        if not Path(cls.database).exists():
            return []
        try:
            with open(cls.database, "r", encoding="utf-8") as fs:
                raw = fs.read().strip()
                if not raw:
                    return []
                data = json.loads(raw)
                return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            return []

    @classmethod
    def save_data(cls, data):
        with open(cls.database, "w", encoding="utf-8") as fs:
            json.dump(data, fs, indent=4)

    @staticmethod
    def _is_valid_pin(pin):
        pin_str = str(pin).strip()
        return pin_str.isdigit() and len(pin_str) == 4

    @staticmethod
    def _is_valid_email(email):
        email = email.strip()
        if not email or " " in email or email.count("@") != 1:
            return False
        local, domain = email.split("@")
        if not local or "." not in domain:
            return False
        if domain.startswith(".") or domain.endswith("."):
            return False
        return True

    @staticmethod
    def _matches(user, acc_no, pin):
        return (
            user.get("accountNo.") == str(acc_no).strip()
            and str(user.get("pin")) == str(pin).strip()
        )

    @classmethod
    def generate_account_number(cls, existing=None):
        taken = {u.get("accountNo.") for u in (existing or [])}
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
        name = str(name).strip()
        email = str(email).strip()
        pin_str = str(pin).strip()

        if not name:
            return None, "Name cannot be empty"
        if age < 18:
            return None, "Age must be 18 or older"
        if not cls._is_valid_email(email):
            return None, "Please enter a valid email address"
        if not cls._is_valid_pin(pin_str):
            return None, "PIN must be exactly 4 digits"

        data = cls.load_data()
        acc_no = cls.generate_account_number(data)
        user = {
            "name": name,
            "age": int(age),
            "email": email,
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
            return False, "Invalid account number or PIN"

        data = cls.load_data()
        for user in data:
            if cls._matches(user, acc_no, pin):
                if 0 < amount <= 10000:
                    user["balance"] += amount
                    cls.save_data(data)
                    return True, f"Deposit successful. New balance: {user['balance']}"
                return False, "Amount must be between 1 and 10000"
        return False, "Invalid account number or PIN"

    @classmethod
    def withdraw(cls, acc_no, pin, amount):
        if not str(acc_no).strip() or not cls._is_valid_pin(pin):
            return False, "Invalid account number or PIN"

        data = cls.load_data()
        for user in data:
            if cls._matches(user, acc_no, pin):
                if amount <= 0:
                    return False, "Amount must be greater than 0"
                if user["balance"] >= amount:
                    user["balance"] -= amount
                    cls.save_data(data)
                    return True, f"Withdrawal successful. Remaining balance: {user['balance']}"
                return False, "Insufficient balance"
        return False, "Invalid account number or PIN"

    @classmethod
    def update_user(cls, acc_no, pin, name=None, email=None, new_pin=None):
        if not str(acc_no).strip() or not cls._is_valid_pin(pin):
            return False, "Invalid account number or PIN"

        name = name.strip() if name else ""
        email = email.strip() if email else ""
        new_pin_str = str(new_pin).strip() if new_pin is not None else ""

        if not (name or email or new_pin_str):
            return False, "Enter at least one field to update"
        if email and not cls._is_valid_email(email):
            return False, "Please enter a valid email address"
        if new_pin_str and not cls._is_valid_pin(new_pin_str):
            return False, "New PIN must be exactly 4 digits"

        data = cls.load_data()
        for user in data:
            if cls._matches(user, acc_no, pin):
                if name:
                    user["name"] = name
                if email:
                    user["email"] = email
                if new_pin_str:
                    user["pin"] = new_pin_str
                cls.save_data(data)
                return True, "User details updated"
        return False, "Invalid account number or PIN"

    @classmethod
    def delete_user(cls, acc_no, pin):
        if not str(acc_no).strip() or not cls._is_valid_pin(pin):
            return False, "Invalid account number or PIN"

        data = cls.load_data()
        for i, user in enumerate(data):
            if cls._matches(user, acc_no, pin):
                data.pop(i)
                cls.save_data(data)
                return True, "Account deleted"
        return False, "Invalid account number or PIN"
