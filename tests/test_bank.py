import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from hello import Bank
import main as bank_cli


INITIAL_SEED = [
    {
        "name": "Akarsh Sharma",
        "age": 23,
        "email": "akarsh@gmail.com",
        "pin": "1234",
        "accountNo.": "1234",
        "account_type": "Savings",
        "balance": 2500,
        "transactions": [
            {
                "id": "TXN20261230090000A1B2",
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
        "name": "Harsh Patel",
        "age": 24,
        "email": "harsh@gmail.com",
        "pin": "1342",
        "accountNo.": "17eL0k@",
        "account_type": "Savings",
        "balance": 1000,
        "transactions": [
            {
                "id": "TXN20261230090000C3D4",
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
    def test_create_account_and_fd_calculator(self):
        user, msg = Bank.create_account("", 22, "a@b.com", "1234")
        self.assertIsNone(user)
        self.assertIn("Name", msg)

        user, msg = Bank.create_account("Naresh", 17, "a@b.com", "1234")
        self.assertIsNone(user)
        self.assertIn("18", msg)

        user, msg = Bank.create_account("Naresh", 22, "naresh@example.com", "0123", 1000, "Current")
        self.assertIsNotNone(user)
        self.assertEqual(user["account_type"], "Current")
        self.assertEqual(user["balance"], 1000)
        self.assertIsNotNone(Bank.find_user(user["accountNo."], "0123"))

        maturity, interest = Bank.calculate_fd_maturity(50000, 7.2, 5)
        self.assertGreater(maturity, 50000)
        self.assertAlmostEqual(maturity - 50000, interest, places=2)

    def test_deposit_withdraw_and_transfer(self):
        ok, _ = Bank.deposit("1234", "1234", 500, note="Bonus")
        self.assertTrue(ok)
        self.assertEqual(Bank.find_user("1234", "1234")["balance"], 3000)

        ok, _ = Bank.withdraw("1234", "1234", -50)
        self.assertFalse(ok)

        ok, _ = Bank.transfer("1234", "1234", "17eL0k@", 700, note="Split")
        self.assertTrue(ok)
        sender = Bank.find_user("1234", "1234")
        recipient = Bank.find_user("17eL0k@", "1342")
        self.assertEqual(sender["balance"], 2300)
        self.assertEqual(recipient["balance"], 1700)
        self.assertNotEqual(sender["transactions"][-1]["id"], recipient["transactions"][-1]["id"])


class TestStreamlitApp(TempDatabaseMixin, unittest.TestCase):
    def test_full_streamlit_portal_flow(self):
        app_path = str(Path(__file__).resolve().parent.parent / "app.py")
        at = AppTest.from_file(app_path, default_timeout=15).run()
        self.assertEqual(len(at.exception), 0)

        at.button(key="demo_1234").click().run()
        self.assertEqual(len(at.exception), 0)
        self.assertIn("Akarsh Sharma", at.title[0].value)

        at.number_input[0].set_value(500)
        at.button[0].click().run()
        self.assertEqual(len(at.exception), 0)
        self.assertEqual(Bank.find_user("1234", "1234")["balance"], 3000)

        at.number_input[1].set_value(200)
        at.button[1].click().run()
        self.assertEqual(len(at.exception), 0)
        self.assertEqual(Bank.find_user("1234", "1234")["balance"], 2800)

        at.text_input(key="transfer_to_acc").set_value("17eL0k@").run()
        self.assertTrue(any("Harsh Patel" in s.value for s in at.success))
        at.number_input[2].set_value(300)
        at.button[2].click().run()
        self.assertEqual(len(at.exception), 0)
        self.assertEqual(Bank.find_user("1234", "1234")["balance"], 2500)
        self.assertEqual(Bank.find_user("17eL0k@", "1342")["balance"], 1300)


class TestBankCLI(TempDatabaseMixin, unittest.TestCase):
    def test_cli_flow_and_eof_safety(self):
        with patch("builtins.input", side_effect=["4", "1234", "1234", "9"]):
            with patch("sys.stdout", new_callable=io.StringIO) as out:
                bank_cli.main()
                self.assertIn("Akarsh Sharma", out.getvalue())

        with patch("builtins.input", side_effect=EOFError):
            with patch("sys.stdout", new_callable=io.StringIO) as out:
                bank_cli.main()
                self.assertIn("Exiting", out.getvalue())


if __name__ == "__main__":
    unittest.main()
