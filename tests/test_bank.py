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
        "name": "akarsh",
        "age": 23,
        "email": "akarsh@gmail.com",
        "pin": 1234,
        "accountNo.": "1234",
        "balance": 0,
    },
    {
        "name": "harsh patel",
        "age": 24,
        "email": "harsh@gmail.com",
        "pin": 1342,
        "accountNo.": "17eL0k@",
        "balance": 1000,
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
    def test_create_account_validation_and_leading_zero_pin(self):
        user, msg = Bank.create_account("", 22, "a@b.com", "1234")
        self.assertIsNone(user)
        self.assertIn("Name", msg)

        user, msg = Bank.create_account("Naresh", 17, "a@b.com", "1234")
        self.assertIsNone(user)
        self.assertIn("18", msg)

        user, msg = Bank.create_account("Naresh", 22, "bad-email", "1234")
        self.assertIsNone(user)
        self.assertIn("email", msg.lower())

        user, msg = Bank.create_account("Naresh", 22, "naresh@example.com", "abc1")
        self.assertIsNone(user)
        self.assertIn("4 digits", msg)

        user, _ = Bank.create_account("Naresh", 22, "naresh@example.com", "0123")
        self.assertIsNotNone(user)
        self.assertEqual(len(user["accountNo."]), 7)
        self.assertIsNotNone(Bank.find_user(user["accountNo."], "0123"))

    def test_deposit_and_withdraw_validation(self):
        ok, _ = Bank.deposit("1234", "1234", 10001)
        self.assertFalse(ok)

        ok, _ = Bank.deposit("1234", "1234", 500)
        self.assertTrue(ok)
        self.assertEqual(Bank.find_user("1234", "1234")["balance"], 500)

        ok, _ = Bank.withdraw("1234", "1234", -50)
        self.assertFalse(ok)

        ok, msg = Bank.withdraw("1234", "1234", 900)
        self.assertFalse(ok)
        self.assertIn("Insufficient", msg)

        ok, _ = Bank.withdraw("1234", "1234", 200)
        self.assertTrue(ok)
        self.assertEqual(Bank.find_user("1234", "1234")["balance"], 300)

    def test_update_and_delete(self):
        ok, msg = Bank.update_user("17eL0k@", "1342", new_pin="bad")
        self.assertFalse(ok)
        self.assertIn("4 digits", msg)

        ok, _ = Bank.update_user("17eL0k@", "1342", name="Harsh P", new_pin="9999")
        self.assertTrue(ok)
        self.assertIsNone(Bank.find_user("17eL0k@", "1342"))
        self.assertEqual(Bank.find_user("17eL0k@", "9999")["name"], "Harsh P")

        ok, _ = Bank.delete_user("17eL0k@", "9999")
        self.assertTrue(ok)
        self.assertIsNone(Bank.find_user("17eL0k@", "9999"))


class TestStreamlitApp(TempDatabaseMixin, unittest.TestCase):
    def test_streamlit_actions_no_crashes(self):
        app_path = str(Path(__file__).resolve().parent.parent / "app.py")
        at = AppTest.from_file(app_path).run()
        self.assertEqual(len(at.exception), 0)

        # Create account with leading zero PIN
        at.text_input[0].set_value("Naresh")
        at.number_input[0].set_value(22)
        at.text_input[1].set_value("naresh@example.com")
        at.text_input[2].set_value("0123")
        at.button[0].click().run()
        self.assertEqual(len(at.exception), 0)
        self.assertTrue(any("created successfully" in s.value for s in at.success))

        # Deposit with invalid PIN should show error, not crash
        at.sidebar.selectbox[0].set_value("Deposit").run()
        at.text_input[0].set_value("1234")
        at.text_input[1].set_value("abcd")
        at.button[0].click().run()
        self.assertEqual(len(at.exception), 0)
        self.assertTrue(any("4 digits" in e.value for e in at.error))

        # Valid deposit
        at.text_input[1].set_value("1234")
        at.number_input[0].set_value(500)
        at.button[0].click().run()
        self.assertEqual(len(at.exception), 0)
        self.assertEqual(Bank.find_user("1234", "1234")["balance"], 500)

        # Withdraw
        at.sidebar.selectbox[0].set_value("Withdraw").run()
        at.text_input[0].set_value("1234")
        at.text_input[1].set_value("1234")
        at.number_input[0].set_value(200)
        at.button[0].click().run()
        self.assertEqual(len(at.exception), 0)
        self.assertEqual(Bank.find_user("1234", "1234")["balance"], 300)

        # Show Details
        at.sidebar.selectbox[0].set_value("Show Details").run()
        at.text_input[0].set_value("1234")
        at.text_input[1].set_value("1234")
        at.button[0].click().run()
        self.assertEqual(len(at.exception), 0)


class TestBankCLI(TempDatabaseMixin, unittest.TestCase):
    def test_cli_non_matching_account_does_not_crash(self):
        with patch("builtins.input", side_effect=["4", "NOPE", "1234", "7"]):
            with patch("sys.stdout", new_callable=io.StringIO) as out:
                bank_cli.main()
                output = out.getvalue()
        self.assertIn("sorry no data found", output)

        with patch("builtins.input", side_effect=EOFError):
            with patch("sys.stdout", new_callable=io.StringIO) as out:
                bank_cli.main()
                self.assertIn("Exiting", out.getvalue())


if __name__ == "__main__":
    unittest.main()
