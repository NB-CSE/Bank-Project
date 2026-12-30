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
        accnumber = cls._safe_input("please tell your account number ")
        if accnumber is None:
            return None, None
        pin = cls._safe_input("please tell your pin aswell ")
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
        name = self._safe_input("Tell your name :- ")
        if name is None:
            return
        age = self._prompt_int("tell your age :- ", "please enter a valid age")
        if age is None:
            return

        email = self._safe_input("tell your email :- ")
        if email is None:
            return
        pin = self._safe_input("tell your 4 number pin :- ")
        if pin is None:
            return

        user, msg = BankService.create_account(name.strip(), age, email.strip(), pin.strip())
        if not user:
            print(msg)
            return

        print("account has been created successfully")
        for key, value in user.items():
            if key not in ("pin", "transactions"):
                print(f"{key} : {value}")
        print("please note down your account number")

    def depositmoney(self):
        accnumber, pin = self._prompt_credentials()
        if accnumber is None:
            return
        if not BankService.find_user(accnumber, pin):
            print("sorry no data found")
            return

        amount = self._prompt_int("how much you want to deposit ", "please enter a valid amount")
        if amount is None:
            return

        _, msg = BankService.deposit(accnumber, pin, amount)
        print(msg)

    def withdrawmoney(self):
        accnumber, pin = self._prompt_credentials()
        if accnumber is None:
            return
        if not BankService.find_user(accnumber, pin):
            print("sorry no data found")
            return

        amount = self._prompt_int("how much you want to withdraw ", "please enter a valid amount")
        if amount is None:
            return

        _, msg = BankService.withdraw(accnumber, pin, amount)
        print(msg)

    def showdetails(self):
        accnumber, pin = self._prompt_credentials()
        if accnumber is None:
            return
        user = BankService.find_user(accnumber, pin)
        if not user:
            print("sorry no data found")
            return

        print("your information:")
        for key, value in user.items():
            if key not in ("pin", "transactions"):
                print(f"{key} : {value}")

    def updatedetails(self):
        accnumber, pin = self._prompt_credentials()
        if accnumber is None:
            return
        if not BankService.find_user(accnumber, pin):
            print("no such user found")
            return

        print("you cannot change the age, account number, balance")
        print("Fill the details for change or leave it empty if no change")

        new_name = self._safe_input("please tell new name or press enter : ")
        if new_name is None:
            return
        new_email = self._safe_input("please tell your new Email or press enter to skip : ")
        if new_email is None:
            return
        new_pin = self._safe_input("enter new Pin or press enter to skip: ")
        if new_pin is None:
            return

        _, msg = BankService.update_user(accnumber, pin, new_name.strip(), new_email.strip(), new_pin.strip())
        print(msg)

    def Delete(self):
        accnumber, pin = self._prompt_credentials()
        if accnumber is None:
            return
        if not BankService.find_user(accnumber, pin):
            print("sorry no such data exist")
            return

        check = self._safe_input("press y if you actually want to delete the account or press n: ")
        if check is None:
            return
        check = check.strip()
        if check.lower() == "n":
            print("bypassed")
        elif check.lower() == "y":
            _, msg = BankService.delete_user(accnumber, pin)
            print(msg)
        else:
            print("invalid choice")

    def transfermoney(self):
        accnumber, pin = self._prompt_credentials()
        if accnumber is None:
            return
        if not BankService.find_user(accnumber, pin):
            print("sorry no data found")
            return

        to_acc = self._safe_input("please tell recipient account number ")
        if to_acc is None:
            return
        amount = self._prompt_int("how much you want to transfer ", "please enter a valid amount")
        if amount is None:
            return

        _, msg = BankService.transfer(accnumber, pin, to_acc.strip(), amount)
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
            print("no transactions yet")
            return
        for tx in txns:
            print(
                f"{tx.get('timestamp', '')} | {tx.get('type', '')} | "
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
        print("\npress 1 for creating an account")
        print("press 2 for depositing money in the bank")
        print("press 3 for withdrawing money")
        print("press 4 for details")
        print("press 5 for updating details")
        print("press 6 for deleting your account")
        print("press 7 for transferring money")
        print("press 8 for transaction history")
        print("press 9 to exit")

        raw = user._safe_input("tell your response :- ")
        if raw is None:
            print("\nExiting.")
            break
        try:
            check = int(raw.strip())
        except ValueError:
            print("please enter a number between 1 and 9")
            continue

        if check == 9:
            break
        action = actions.get(check)
        if action:
            action()
        else:
            print("invalid option")


if __name__ == "__main__":
    main()
