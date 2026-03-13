from collections import UserDict
from datetime import datetime, timedelta, date


class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)


class Name(Field):
    pass


class Phone(Field):
    def __init__(self, phone):
        if not (phone.isdigit() and len(phone) == 10):
            raise ValueError("Phone number must contain 10 numbers.")
        super().__init__(phone)


class Birthday(Field):
    def __init__(self, value):
        try:
            datetime.strptime(value, "%d.%m.%Y")
            super().__init__(value)
        except ValueError:
            raise ValueError("Invalid date format. Use DD.MM.YYYY")


class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_birthday(self, date_str):
        obj_birthday = Birthday(date_str)
        self.birthday = obj_birthday

    def add_phone(self, phone):
        self.phones.append(Phone(phone))

    def remove_phone(self, phone_number):
        for phone in self.phones:
            if phone.value == phone_number:
                self.phones.remove(phone)
                return

    def edit_phone(self, old_phone, new_phone):
        for numb, phone in enumerate(self.phones):
            if phone.value == old_phone:
                self.phones[numb] = Phone(new_phone)
                return
        raise ValueError(f"Phone number {old_phone} is not found.")

    def find_phone(self, phone_number):
        for phone in self.phones:
            if phone.value == phone_number:
                return phone
        return None

    def __str__(self):
        phones_str = "; ".join(p.value for p in self.phones)
        if self.birthday:
            bday_str = self.birthday.value
        else:
            bday_str = "not set"
        return f"Contact name: {self.name.value}, phones: {phones_str}, birthday: {bday_str}."


class AddressBook(UserDict):
    def add_record(self, record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

    def delete(self, name):
        if name in self.data:
            del self.data[name]

    def __str__(self):
        if not self.data:
            return "Address book is empty."
        return "\n".join(str(record) for record in self.data.values())

    def get_upcoming_birthdays(self):
        today = date.today()
        upcoming_birthdays = []
        for record in self.data.values():
            if record.birthday:
                birth_date = datetime.strptime(record.birthday.value, "%d.%m.%Y").date()
                try:
                    birthday_this_year = birth_date.replace(year=today.year)
                except ValueError:
                    birthday_this_year = date(today.year, 2, 28)
                if birthday_this_year < today:
                    birthday_this_year = birthday_this_year.replace(year=today.year + 1)
                difference_days = (birthday_this_year - today).days
                if 0 <= difference_days <= 7:
                    congratulation_dt = birthday_this_year
                    if congratulation_dt.weekday() == 5:
                        congratulation_dt += timedelta(days=2)
                    if congratulation_dt.weekday() == 6:
                        congratulation_dt += timedelta(days=1)
                    upcoming_birthdays.append(
                        {
                            "name": record.name.value,
                            "birthday": congratulation_dt.strftime("%d.%m.%Y"),
                        }
                    )
        return upcoming_birthdays


def parse_input(user_input):
    cmd, *args = user_input.split()
    cmd = cmd.strip().lower()
    return cmd, *args


def input_error(func):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            return str(e)
        except IndexError:
            return "Not enough arguments provided."
        except TypeError:
            return "Invalid command arguments."
        except KeyError:
            return "Contact not found."

    return inner


@input_error
def add_contact(args, book):
    name, phone = args
    record = book.find(name)
    if not record:
        new_record = Record(name)
        new_record.add_phone(phone)
        book.add_record(new_record)
        return "Contact added."
    else:
        record.add_phone(phone)
        return "Phone added to existing contact."


@input_error
def change_contact(args, book):
    name, old_phone, new_phone = args
    record = book.find(name)
    if not record:
        return "Contact not found."
    else:
        record.edit_phone(old_phone, new_phone)
        return "Contact updated."


@input_error
def show_phone(args, book):
    name = args[0]
    record = book.find(name)
    if not record:
        return "Contact not found."
    phones_list = []
    for p in record.phones:
        phones_list.append(p.value)
    return "; ".join(phones_list)


@input_error
def show_all(book):
    all_users_visibility = []
    if not book:
        return "No contacts."
    for record in book.values():
        all_users_visibility.append(str(record))
    return "\n".join(all_users_visibility)


@input_error
def add_birthday(args, book):
    name, birthday_str = args
    record = book.find(name)
    if not record:
        return "Contact not found."
    else:
        record.add_birthday(birthday_str)
        return "Birthday information added."


@input_error
def show_birthday(args, book):
    name = args[0]
    record = book.find(name)
    if not record:
        return "Contact not found."

    if record.birthday:
        return f"{name}'s birthday: {record.birthday.value}."
    return "Birthday not set for this contact."


@input_error
def birthdays(args, book):
    upcoming_birthdays = book.get_upcoming_birthdays()
    if not upcoming_birthdays:
        return "No upcoming birthdays in the next 7 days."
    else:
        result_lst = []
        for entry in upcoming_birthdays:
            result_lst.append(f"{entry['name']}: {entry['birthday']}.")
        return "\n".join(result_lst)


def main():
    print("Welcome to the assistant bot!")
    book = AddressBook()
    while True:
        user_input = input("Enter a command: ")
        if not user_input.split():
            continue
        command, *args = parse_input(user_input)

        if command in ["close", "exit"]:
            print("Good bye!")
            break
        elif command == "add":
            result_add_contact = add_contact(args, book)
            print(result_add_contact)
        elif command == "change":
            result_change_cont = change_contact(args, book)
            print(result_change_cont)
        elif command == "phone":
            result_show_ph = show_phone(args, book)
            print(result_show_ph)
        elif command == "all":
            result_show_all = show_all(book)
            print(result_show_all)
        elif command == "birthdays":
            result_show_bd = birthdays(args, book)
            print(result_show_bd)
        elif command == "add-birthday":
            result_ad_bd = add_birthday(args, book)
            print(result_ad_bd)
        elif command == "show-birthday":
            result_sh_bd = show_birthday(args, book)
            print(result_sh_bd)

        elif command == "hello":
            print("How can I help you?")
        else:
            print("Invalid command.")


if __name__ == "__main__":
    main()
