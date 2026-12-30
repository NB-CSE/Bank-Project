import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

import app as bank_app
from hello import Bank
import main as bank_cli


INITIAL_SEED = [
    {
        "name": "akarsh",
        "age": 23,
        "email": "akarsh@gmail.com",
        "pin": 1234,
        "accountNo.": "1234",
        "balance": 2500,
        "transactions": [
            {
                "id": "TXN20261230000001",
                "type": "deposit",
                "amount": 2500,
                "balance_after": 2500,
                "timestamp": "2026-12-30 09:00:00",
                "note": "Opening demo balance",
                "counterparty": "",
            }
        ],
    },
    {
        "name": "harsh patel",
        "age": 24,
        "email": "harsh@gmail.com",
        "pin": 1342,
        "accountNo.": "17eL0k@",
        "balance": 1000,
        "transactions": [
            {
                "id": "TXN20261230000002",
                "type": "deposit",
                "amount": 1000,
                "balance_after": 1000,
                "timestamp": "2026-12-30 09:00:00",
                "note": "Opening demo balance",
                "counterparty": "",
            }
        ],
    },
]


class TempDatabaseMixin:
    def setUp(self):
        super().setUp()
        self._tmp_dir = tempfile.TemporaryDirectory()
        self._orig_db = Bank.database
        self._orig_cli_db = bank_cli.Bank.database
        self.db_path = Path(self._tmp_dir.name) / "data.json"
        self.db_path.write_text(json.dumps(INITIAL_SEED, indent=4), encoding="utf-8")
        Bank.database = self.db_path
        bank_cli.Bank.database = self.db_path

    def tearDown(self):
        Bank.database = self._orig_db
        bank_cli.Bank.database = self._orig_cli_db
        self._tmp_dir.cleanup()
        super().tearDown()


class TestBankBackend(TempDatabaseMixin, unittest.TestCase):
    def test_create_account_validation(self):
        user, msg = Bank.create_account("", 20, "a@b.com", "1234")
        self.assertIsNone(user)
        self.assertIn("Name", msg)

        user, msg = Bank.create_account("Naresh", 17, "a@b.com", "1234")
        self.assertIsNone(user)
        self.assertIn("18", msg)

        user, msg = Bank.create_account("Naresh", 125, "a@b.com", "1234")
        self.assertIsNone(user)
        self.assertIn("120", msg)

        user, msg = Bank.create_account("Naresh", 22, "bad-email", "1234")
        self.assertIsNone(user)
        self.assertIn("email", msg.lower())

        user, msg = Bank.create_account("Naresh", 22, "naresh@example.com", "12ab")
        self.assertIsNone(user)
        self.assertIn("4 digits", msg)

        user, msg = Bank.create_account("Naresh", 22, "naresh@example.com", "0123", 500)
        self.assertIsNotNone(user)
        self.assertTrue(user["accountNo."].startswith("BK"))
        self.assertEqual(user["balance"], 500)
        self.assertEqual(len(user["transactions"]), 1)

    def test_deposit_withdraw_limits(self):
        ok, _ = Bank.deposit("1234", "1234", 10001)
        self.assertFalse(ok)

        ok, _ = Bank.deposit("1234", "1234", 500, note="Salary")
        self.assertTrue(ok)
        self.assertEqual(Bank.find_user("1234", "1234")["balance"], 3000)

        ok, msg = Bank.withdraw("1234", "1234", 5000)
        self.assertFalse(ok)
        self.assertIn("Insufficient", msg)

        ok, _ = Bank.withdraw("1234", "1234", 750, note="ATM")
        self.assertTrue(ok)
        self.assertEqual(Bank.find_user("1234", "1234")["balance"], 2250)

    def test_transfer_atomic_and_unique_txn_ids(self):
        ok, msg = Bank.transfer("1234", "1234", "1234", 100)
        self.assertFalse(ok)
        self.assertIn("same account", msg.lower())

        ok, msg = Bank.transfer("1234", "1234", "UNKNOWN", 100)
        self.assertFalse(ok)
        self.assertIn("not found", msg.lower())

        ok, _ = Bank.transfer("1234", "1234", "17eL0k@", 600, note="Rent")
        self.assertTrue(ok)

        sender = Bank.find_user("1234", "1234")
        recipient = Bank.find_user("17eL0k@", "1342")
        self.assertEqual(sender["balance"], 1900)
        self.assertEqual(recipient["balance"], 1600)
        self.assertNotEqual(sender["transactions"][-1]["id"], recipient["transactions"][-1]["id"])

    def test_update_and_delete(self):
        ok, _ = Bank.update_user("1234", "1234", name="Akarsh K", new_pin="9999")
        self.assertTrue(ok)
        self.assertIsNone(Bank.find_user("1234", "1234"))
        user = Bank.find_user("1234", "9999")
        self.assertEqual(user["name"], "Akarsh K")

        ok, _ = Bank.delete_user("1234", "9999")
        self.assertTrue(ok)
        self.assertIsNone(Bank.find_user("1234", "9999"))


class TestStreamlitApp(TempDatabaseMixin, unittest.TestCase):
    def test_full_streamlit_user_flow(self):
        app_path = str(Path(__file__).resolve().parent.parent / "app.py")
        at = AppTest.from_file(app_path).run()
        self.assertEqual(len(at.exception), 0)

        # Quick demo sign-in
        at.button(key="demo_1234").click().run()
        self.assertEqual(len(at.exception), 0)
        self.assertIn("akarsh", at.title[0].value)

        # Deposit ₹500
        at.number_input[0].set_value(500)
        at.button[0].click().run()
        self.assertEqual(len(at.exception), 0)
        self.assertEqual(Bank.find_user("1234", "1234")["balance"], 3000)

        # Withdraw ₹200
        at.number_input[1].set_value(200)
        at.button[1].click().run()
        self.assertEqual(len(at.exception), 0)
        self.assertEqual(Bank.find_user("1234", "1234")["balance"], 2800)

        # Transfer ₹300 to 17eL0k@
        at.text_input(key="transfer_to_acc").set_value("17eL0k@").run()
        self.assertTrue(any("harsh patel" in s.value for s in at.success))
        at.number_input[2].set_value(300)
        at.button[2].click().run()
        self.assertEqual(len(at.exception), 0)
        self.assertEqual(Bank.find_user("1234", "1234")["balance"], 2500)
        self.assertEqual(Bank.find_user("17eL0k@", "1342")["balance"], 1300)
        self.assertEqual(at.text_input(key="transfer_to_acc").value, "")

        # Sign out
        at.button[5].click().run()
        self.assertEqual(len(at.exception), 0)
        self.assertIn("Bank Management Portal", at.title[0].value)


class TestBankCLI(TempDatabaseMixin, unittest.TestCase):
    def test_cli_eof_safe_and_flow(self):
        with patch("builtins.input", side_effect=["4", "1234", "1234", "9"]):
            with patch("sys.stdout", new_callable=io.StringIO) as out:
                bank_cli.main()
                output = out.getvalue()
        self.assertIn("akarsh", output)

        # Simulate sudden EOF
        with patch("builtins.input", side_effect=EOFError):
            with patch("sys.stdout", new_callable=io.StringIO) as out:
                bank_cli.main()
                self.assertIn("Exiting", out.getvalue())


if __name__ == "__main__":
    unittest.main()
