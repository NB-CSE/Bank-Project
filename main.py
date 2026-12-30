from hello import Bank as BankService


class Bank:
    """Interactive CLI frontend backed by hello.Bank."""

    database = BankService.database

    @staticmethod
    def _prompt_credentials():
        accnumber = input("please tell your account number ").strip()
        pin = input("please tell your pin aswell ").strip()
        return accnumber, pin

    @staticmethod
    def _prompt_int(prompt, error_msg):
        try:
            return int(input(prompt))
        except ValueError:
            print(error_msg)
            return None

    def Createaccount(self):
        name = input("Tell your name :- ").strip()
        age = self._prompt_int("tell your age :- ", "please enter a valid age")
        if age is None:
            return

        email = input("tell your email :- ").strip()
        pin = input("tell your 4 number pin :- ").strip()

        user, msg = BankService.create_account(name, age, email, pin)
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
        if not BankService.find_user(accnumber, pin):
            print("no such user found")
            return

        print("you cannot change the age, account number, balance")
        print("Fill the details for change or leave it empty if no change")

        new_name = input("please tell new name or press enter : ").strip()
        new_email = input("please tell your new Email or press enter to skip : ").strip()
        new_pin = input("enter new Pin or press enter to skip: ").strip()

        _, msg = BankService.update_user(accnumber, pin, new_name, new_email, new_pin)
        print(msg)

    def Delete(self):
        accnumber, pin = self._prompt_credentials()
        if not BankService.find_user(accnumber, pin):
            print("sorry no such data exist")
            return

        check = input("press y if you actually want to delete the account or press n: ").strip()
        if check.lower() == "n":
            print("bypassed")
        elif check.lower() == "y":
            _, msg = BankService.delete_user(accnumber, pin)
            print(msg)
        else:
            print("invalid choice")

    def transfermoney(self):
        accnumber, pin = self._prompt_credentials()
        if not BankService.find_user(accnumber, pin):
            print("sorry no data found")
            return

        to_acc = input("please tell recipient account number ").strip()
        amount = self._prompt_int("how much you want to transfer ", "please enter a valid amount")
        if amount is None:
            return

        _, msg = BankService.transfer(accnumber, pin, to_acc, amount)
        print(msg)

    def showtransactions(self):
        accnumber, pin = self._prompt_credentials()
        txns, msg = BankService.get_transactions(accnumber, pin)
        if msg != "OK":
            print(msg)
            return
        if not txns:
            print("no transactions yet")
            return
        for tx in txns:
            print(f"{tx['timestamp']} | {tx['type']} | {tx['amount']} | balance: {tx['balance_after']} | {tx['note']}")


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

        try:
            check = int(input("tell your response :- "))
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
