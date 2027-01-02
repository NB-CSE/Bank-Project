from datetime import datetime
import json
import random
import string
import threading
import uuid
from pathlib import Path


class Bank:
    """Thread-safe banking service with JSON persistence, ledger, transfers, and calculators."""

    database = Path(__file__).resolve().parent / "data.json"
    _lock = threading.RLock()
    ACCOUNT_TYPES = ("Savings", "Current", "Salary")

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
                    if not isinstance(data, list):
                        return []
                    cleaned = []
                    for user in data:
                        if not isinstance(user, dict):
                            continue
                        if not isinstance(user.get("transactions"), list):
                            user["transactions"] = []
                        if not isinstance(user.get("balance"), (int, float)) or isinstance(user.get("balance"), bool):
                            user["balance"] = 0
                        if user.get("account_type") not in cls.ACCOUNT_TYPES:
                            user["account_type"] = "Savings"
                        cleaned.append(user)
                    return cleaned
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

    @staticmethod
    def _record_transaction(user, tx_type, amount, note="", counterparty=""):
        txns = user.setdefault("transactions", [])
        suffix = uuid.uuid4().hex[:4].upper()
        tx_id = f"TXN{datetime.now().strftime('%Y%m%d%H%M%S')}{suffix}"
        tx = {
            "id": tx_id,
            "type": tx_type,
            "amount": amount,
            "balance_after": user["balance"],
            "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "note": (note or "").strip(),
            "counterparty": (counterparty or "").strip(),
        }
        txns.append(tx)
        return tx

    @classmethod
    def generate_account_number(cls, existing=None):
        taken = {u.get("accountNo.") for u in (existing or []) if isinstance(u, dict)}
        while True:
            digits = "".join(random.choices(string.digits, k=6))
            acc_no = f"BK{digits}"
            if acc_no not in taken:
                return acc_no

    @classmethod
    def create_account(cls, name, age, email, pin, initial_deposit=0, account_type="Savings"):
        name_str = name.strip() if isinstance(name, str) else ""
        email_str = email.strip() if isinstance(email, str) else ""
        pin_str = "" if isinstance(pin, bool) or pin is None else str(pin).strip()
        age_int = cls._parse_whole_number(age)
        init_int = cls._parse_whole_number(initial_deposit)
        acc_type = account_type if account_type in cls.ACCOUNT_TYPES else "Savings"

        if not name_str:
            return None, "Name cannot be empty"
        if age_int is None or age_int < 18 or age_int > 120:
            return None, "Age must be between 18 and 120"
        if not cls._is_valid_email(email_str):
            return None, "Please enter a valid email address"
        if not cls._is_valid_pin(pin_str):
            return None, "PIN must be exactly 4 digits"
        if init_int is None or init_int < 0 or init_int > 10000:
            return None, "Initial deposit must be between 0 and 10000"

        with cls._lock:
            data = cls.load_data()
            acc_no = cls.generate_account_number(data)
            user = {
                "name": name_str,
                "age": age_int,
                "email": email_str,
                "pin": pin_str,
                "accountNo.": acc_no,
                "account_type": acc_type,
                "balance": init_int,
                "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                "transactions": [],
            }
            if init_int > 0:
                cls._record_transaction(user, "deposit", init_int, note="Opening deposit")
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
    def get_recipient_preview(cls, acc_no):
        target = str(acc_no).strip()
        if not target:
            return None
        for user in cls.load_data():
            if isinstance(user, dict) and user.get("accountNo.") == target:
                return {
                    "accountNo.": user["accountNo."],
                    "name": user.get("name", "Account Holder"),
                    "account_type": user.get("account_type", "Savings"),
                }
        return None

    @classmethod
    def deposit(cls, acc_no, pin, amount, note=""):
        if not str(acc_no).strip() or not cls._is_valid_pin(pin):
            return False, "Invalid account number or PIN"

        amount_int = cls._parse_whole_number(amount)
        with cls._lock:
            data = cls.load_data()
            for user in data:
                if cls._matches(user, acc_no, pin):
                    if amount_int is not None and 0 < amount_int <= 10000:
                        user["balance"] += amount_int
                        cls._record_transaction(user, "deposit", amount_int, note=note or "Cash deposit")
                        cls.save_data(data)
                        return True, f"Deposit successful. New balance: ₹{user['balance']:,}"
                    return False, "Amount must be between 1 and 10000"
        return False, "Invalid account number or PIN"

    @classmethod
    def withdraw(cls, acc_no, pin, amount, note=""):
        if not str(acc_no).strip() or not cls._is_valid_pin(pin):
            return False, "Invalid account number or PIN"

        amount_int = cls._parse_whole_number(amount)
        with cls._lock:
            data = cls.load_data()
            for user in data:
                if cls._matches(user, acc_no, pin):
                    if amount_int is None or amount_int <= 0:
                        return False, "Amount must be greater than 0"
                    if user["balance"] >= amount_int:
                        user["balance"] -= amount_int
                        cls._record_transaction(user, "withdraw", amount_int, note=note or "Cash withdrawal")
                        cls.save_data(data)
                        return True, f"Withdrawal successful. Remaining balance: ₹{user['balance']:,}"
                    return False, "Insufficient balance"
        return False, "Invalid account number or PIN"

    @classmethod
    def transfer(cls, from_acc, pin, to_acc, amount, note=""):
        sender_acc = str(from_acc).strip()
        recipient_acc = str(to_acc).strip()
        if not sender_acc or not cls._is_valid_pin(pin):
            return False, "Invalid account number or PIN"
        if not recipient_acc:
            return False, "Recipient account number is required"
        if sender_acc == recipient_acc:
            return False, "Cannot transfer to the same account"

        amount_int = cls._parse_whole_number(amount)
        with cls._lock:
            data = cls.load_data()
            sender = next((u for u in data if cls._matches(u, sender_acc, pin)), None)
            if not sender:
                return False, "Invalid account number or PIN"
            if amount_int is None or amount_int <= 0:
                return False, "Amount must be greater than 0"

            recipient = next(
                (u for u in data if isinstance(u, dict) and u.get("accountNo.") == recipient_acc),
                None,
            )
            if not recipient:
                return False, "Recipient account not found"
            if sender["balance"] < amount_int:
                return False, "Insufficient balance"

            sender["balance"] -= amount_int
            recipient["balance"] += amount_int
            remark = (note or "").strip() or "Account transfer"
            cls._record_transaction(
                sender,
                "transfer_out",
                amount_int,
                note=f"To {recipient.get('name', recipient_acc)}: {remark}",
                counterparty=recipient_acc,
            )
            cls._record_transaction(
                recipient,
                "transfer_in",
                amount_int,
                note=f"From {sender.get('name', sender_acc)}: {remark}",
                counterparty=sender_acc,
            )
            cls.save_data(data)
            return (
                True,
                f"Transferred ₹{amount_int:,} to {recipient.get('name', recipient_acc)} ({recipient_acc}). Balance: ₹{sender['balance']:,}",
            )

    @classmethod
    def get_transactions(cls, acc_no, pin):
        user = cls.find_user(acc_no, pin)
        if not user:
            return [], "Invalid account number or PIN"
        txns = user.get("transactions", [])
        return list(reversed(txns)), "OK"

    @classmethod
    def update_user(cls, acc_no, pin, name=None, email=None, new_pin=None):
        if not str(acc_no).strip() or not cls._is_valid_pin(pin):
            return False, "Invalid account number or PIN"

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
        return False, "Invalid account number or PIN"

    @classmethod
    def delete_user(cls, acc_no, pin):
        if not str(acc_no).strip() or not cls._is_valid_pin(pin):
            return False, "Invalid account number or PIN"

        with cls._lock:
            data = cls.load_data()
            for i, user in enumerate(data):
                if cls._matches(user, acc_no, pin):
                    data.pop(i)
                    cls.save_data(data)
                    return True, "Account deleted"
        return False, "Invalid account number or PIN"

    @staticmethod
    def calculate_fd_maturity(principal, annual_rate, years):
        """Calculates quarterly-compounded Fixed Deposit maturity value and interest."""
        if principal <= 0 or annual_rate < 0 or years <= 0:
            raise ValueError("Principal and tenure must be positive; rate must be non-negative.")
        if annual_rate == 0:
            return round(float(principal), 2), 0.0
        n = 4.0
        r = annual_rate / 100.0
        maturity = principal * ((1.0 + r / n) ** (n * years))
        interest = maturity - principal
        return round(maturity, 2), round(interest, 2)
