from hello import Bank as BankService


class Bank:
    """Interactive CLI frontend backed by hello.Bank."""

    database = BankService.database

    @staticmethod
    def _safe_input(prompt):
        try:
            return input(prompt)
        except (EOFError, KeyboardInterrupt):
            return None

    @classmethod
    def _prompt_credentials(cls):
        accnumber = cls._safe_input("Account number: ")
        if accnumber is None:
            return None, None
        pin = cls._safe_input("4-digit PIN: ")
        if pin is None:
            return None, None
        return accnumber.strip(), pin.strip()

    @classmethod
    def _prompt_int(cls, prompt, error_msg):
        raw = cls._safe_input(prompt)
        if raw is None:
            return None
        try:
            return int(raw.strip())
        except ValueError:
            print(error_msg)
            return None

    def Createaccount(self):
        name = self._safe_input("Full name: ")
        if name is None:
            return
        age = self._prompt_int("Age (18-120): ", "Please enter a valid age.")
        if age is None:
            return
        email = self._safe_input("Email address: ")
        if email is None:
            return
        pin = self._safe_input("Choose 4-digit PIN: ")
        if pin is None:
            return
        init_raw = self._safe_input("Opening deposit (0-10000, default 0): ")
        if init_raw is None:
            return
        init_dep = 0
        if init_raw.strip():
            try:
                init_dep = int(init_raw.strip())
            except ValueError:
                print("Invalid opening deposit.")
                return

        user, msg = BankService.create_account(name.strip(), age, email.strip(), pin.strip(), init_dep)
        if not user:
            print(msg)
            return

        print("Account created successfully:")
        for key, value in user.items():
            if key not in ("pin", "transactions"):
                print(f"  {key}: {value}")
        print("Save your Account Number for future sign-ins.")

    def depositmoney(self):
        accnumber, pin = self._prompt_credentials()
        if accnumber is None:
            return
        if not BankService.find_user(accnumber, pin):
            print("Invalid account number or PIN.")
            return

        amount = self._prompt_int("Deposit amount (1-10000): ", "Please enter a valid whole amount.")
        if amount is None:
            return
        note = self._safe_input("Note (optional): ")
        if note is None:
            return

        _, msg = BankService.deposit(accnumber, pin, amount, note=note.strip())
        print(msg)

    def withdrawmoney(self):
        accnumber, pin = self._prompt_credentials()
        if accnumber is None:
            return
        if not BankService.find_user(accnumber, pin):
            print("Invalid account number or PIN.")
            return

        amount = self._prompt_int("Withdrawal amount: ", "Please enter a valid whole amount.")
        if amount is None:
            return
        note = self._safe_input("Note (optional): ")
        if note is None:
            return

        _, msg = BankService.withdraw(accnumber, pin, amount, note=note.strip())
        print(msg)

    def showdetails(self):
        accnumber, pin = self._prompt_credentials()
        if accnumber is None:
            return
        user = BankService.find_user(accnumber, pin)
        if not user:
            print("Invalid account number or PIN.")
            return

        print("\n--- Account Details ---")
        for key, value in user.items():
            if key not in ("pin", "transactions"):
                print(f"  {key}: {value}")

    def updatedetails(self):
        accnumber, pin = self._prompt_credentials()
        if accnumber is None:
            return
        if not BankService.find_user(accnumber, pin):
            print("Invalid account number or PIN.")
            return

        print("Leave any field blank to keep the existing value.")
        new_name = self._safe_input("New name: ")
        if new_name is None:
            return
        new_email = self._safe_input("New email: ")
        if new_email is None:
            return
        new_pin = self._safe_input("New 4-digit PIN: ")
        if new_pin is None:
            return

        _, msg = BankService.update_user(accnumber, pin, new_name.strip(), new_email.strip(), new_pin.strip())
        print(msg)

    def Delete(self):
        accnumber, pin = self._prompt_credentials()
        if accnumber is None:
            return
        if not BankService.find_user(accnumber, pin):
            print("Invalid account number or PIN.")
            return

        check = self._safe_input("Confirm account deletion? (y/n): ")
        if check is None:
            return
        if check.strip().lower() == "y":
            _, msg = BankService.delete_user(accnumber, pin)
            print(msg)
        elif check.strip().lower() == "n":
            print("Deletion cancelled.")
        else:
            print("Invalid choice.")

    def transfermoney(self):
        accnumber, pin = self._prompt_credentials()
        if accnumber is None:
            return
        if not BankService.find_user(accnumber, pin):
            print("Invalid account number or PIN.")
            return

        to_acc = self._safe_input("Recipient account number: ")
        if to_acc is None:
            return
        amount = self._prompt_int("Transfer amount: ", "Please enter a valid whole amount.")
        if amount is None:
            return
        note = self._safe_input("Remark (optional): ")
        if note is None:
            return

        _, msg = BankService.transfer(accnumber, pin, to_acc.strip(), amount, note=note.strip())
        print(msg)

    def showtransactions(self):
        accnumber, pin = self._prompt_credentials()
        if accnumber is None:
            return
        txns, msg = BankService.get_transactions(accnumber, pin)
        if msg != "OK":
            print(msg)
            return
        if not txns:
            print("No transactions recorded yet.")
            return
        print("\n--- Transaction History ---")
        for tx in txns:
            print(
                f"  {tx.get('timestamp', '')} | {tx.get('type', '')} | "
                f"₹{tx.get('amount', 0):,} | balance: ₹{tx.get('balance_after', 0):,} | "
                f"{tx.get('note', '')}"
            )


def main():
    user = Bank()
    actions = {
        1: user.Createaccount,
        2: user.depositmoney,
        3: user.withdrawmoney,
        4: user.showdetails,
        5: user.updatedetails,
        6: user.Delete,
        7: user.transfermoney,
        8: user.showtransactions,
    }
    while True:
        print("\n=== Bank Management CLI ===")
        print("1. Create Account")
        print("2. Deposit Money")
        print("3. Withdraw Money")
        print("4. Account Details")
        print("5. Update Profile / PIN")
        print("6. Delete Account")
        print("7. Transfer Money")
        print("8. Passbook / Transactions")
        print("9. Exit")

        raw = user._safe_input("Choose an option (1-9): ")
        if raw is None:
            print("\nExiting.")
            break
        try:
            check = int(raw.strip())
        except ValueError:
            print("Please enter a number between 1 and 9.")
            continue

        if check == 9:
            break
        action = actions.get(check)
        if action:
            action()
        else:
            print("Invalid option.")


if __name__ == "__main__":
    main()
