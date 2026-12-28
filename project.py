import json
import random
import string
from pathlib import Path


class Bank:
    database = Path(__file__).resolve().parent / "data.json"
    data = []

    @classmethod
    def _load(cls):
        if not Path(cls.database).exists():
            cls.data = []
            return
        try:
            with open(cls.database, "r", encoding="utf-8") as fs:
                raw = fs.read().strip()
                loaded = json.loads(raw) if raw else []
                cls.data = loaded if isinstance(loaded, list) else []
        except Exception as err:
            print(f"an exception occured as {err}")
            cls.data = []

    @classmethod
    def __update(cls):
        with open(cls.database, "w", encoding="utf-8") as fs:
            json.dump(cls.data, fs, indent=4)

    @classmethod
    def __accountgenerate(cls):
        taken = {u.get("accountNo.") for u in cls.data}
        while True:
            alpha = random.choices(string.ascii_letters, k=3)
            num = random.choices(string.digits, k=3)
            spchar = random.choices("!@#$%^&*", k=1)
            chars = alpha + num + spchar
            random.shuffle(chars)
            acc_no = "".join(chars)
            if acc_no not in taken:
                return acc_no

    @classmethod
    def _find_user(cls, accnumber, pin):
        cls._load()
        accnumber = accnumber.strip()
        pin = pin.strip()
        for user in cls.data:
            if user.get("accountNo.") == accnumber and str(user.get("pin")) == pin:
                return user
        return None

    @staticmethod
    def _valid_pin(pin):
        return pin.isdigit() and len(pin) == 4

    @staticmethod
    def _valid_email(email):
        if not email or " " in email or email.count("@") != 1:
            return False
        local, domain = email.split("@")
        return bool(local) and "." in domain and not domain.startswith(".") and not domain.endswith(".")

    def Createaccount(self):
        self._load()
        name = input("Tell your name :- ").strip()
        try:
            age = int(input("tell your age :- "))
        except ValueError:
            print("please enter a valid age")
            return

        email = input("tell your email :- ").strip()
        pin = input("tell your 4 number pin :- ").strip()

        if not name or age < 18 or not self._valid_email(email) or not self._valid_pin(pin):
            print("sorry you cannot create your account")
            return

        info = {
            "name": name,
            "age": age,
            "email": email,
            "pin": pin,
            "accountNo.": Bank.__accountgenerate(),
            "balance": 0,
        }
        print("account has been created successfully")
        for key, value in info.items():
            if key != "pin":
                print(f"{key} : {value}")
        print("please note down your account number")

        Bank.data.append(info)
        Bank.__update()

    def depositmoney(self):
        accnumber = input("please tell your account number ")
        pin = input("please tell your pin aswell ")

        user = self._find_user(accnumber, pin)
        if not user:
            print("sorry no data found")
            return

        try:
            amount = int(input("how much you want to deposit "))
        except ValueError:
            print("please enter a valid amount")
            return

        if amount > 10000 or amount <= 0:
            print("sorry you can deposit between 1 and 10000")
        else:
            user["balance"] += amount
            Bank.__update()
            print("Amount deposited successfully")

    def withdrawmoney(self):
        accnumber = input("please tell your account number ")
        pin = input("please tell your pin aswell ")

        user = self._find_user(accnumber, pin)
        if not user:
            print("sorry no data found")
            return

        try:
            amount = int(input("how much you want to withdraw "))
        except ValueError:
            print("please enter a valid amount")
            return

        if amount <= 0:
            print("amount must be greater than 0")
        elif user["balance"] < amount:
            print("sorry you dont have that much money")
        else:
            user["balance"] -= amount
            Bank.__update()
            print("Amount withdrew successfully")

    def showdetails(self):
        accnumber = input("please tell your account number ")
        pin = input("please tell your pin aswell ")

        user = self._find_user(accnumber, pin)
        if not user:
            print("sorry no data found")
            return

        print("your information:")
        for key, value in user.items():
            if key != "pin":
                print(f"{key} : {value}")

    def updatedetails(self):
        accnumber = input("please tell your account number ")
        pin = input("please tell your pin aswell ")

        user = self._find_user(accnumber, pin)
        if not user:
            print("no such user found")
            return

        print("you cannot change the age, account number, balance")
        print("Fill the details for change or leave it empty if no change")

        new_name = input("please tell new name or press enter : ").strip()
        new_email = input("please tell your new Email or press enter to skip : ").strip()
        new_pin = input("enter new Pin or press enter to skip: ").strip()

        if new_email and not self._valid_email(new_email):
            print("invalid email format")
            return
        if new_pin and not self._valid_pin(new_pin):
            print("PIN must be 4 digits")
            return

        if new_name:
            user["name"] = new_name
        if new_email:
            user["email"] = new_email
        if new_pin:
            user["pin"] = new_pin

        Bank.__update()
        print("details updated successfully")

    def Delete(self):
        accnumber = input("please tell your account number ")
        pin = input("please tell your pin aswell ")

        user = self._find_user(accnumber, pin)
        if not user:
            print("sorry no such data exist")
            return

        check = input("press y if you actually want to delete the account or press n: ").strip()
        if check.lower() == "n":
            print("bypassed")
        elif check.lower() == "y":
            Bank.data.remove(user)
            Bank.__update()
            print("account deleted successfully")
        else:
            print("invalid choice")


def main():
    user = Bank()
    while True:
        print("\npress 1 for creating an account")
        print("press 2 for depositing money in the bank")
        print("press 3 for withdrawing money")
        print("press 4 for details")
        print("press 5 for updating details")
        print("press 6 for deleting your account")
        print("press 7 to exit")

        try:
            check = int(input("tell your response :- "))
        except ValueError:
            print("please enter a number between 1 and 7")
            continue

        if check == 1:
            user.Createaccount()
        elif check == 2:
            user.depositmoney()
        elif check == 3:
            user.withdrawmoney()
        elif check == 4:
            user.showdetails()
        elif check == 5:
            user.updatedetails()
        elif check == 6:
            user.Delete()
        elif check == 7:
            break
        else:
            print("invalid option")


if __name__ == "__main__":
    main()
