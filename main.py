import pickle
from classes import (
    AddressBook,
    Record,
    NameFormatError,
    PhoneFormatError,
    BirthdayFormatError,
)


def save_data(book, filename="addressbook.pkl"):
    with open(filename, "wb") as f:
        pickle.dump(book, f)


def load_data(filename="addressbook.pkl"):
    try:
        with open(filename, "rb") as f:
            return pickle.load(f)
    except (FileNotFoundError, EOFError, pickle.UnpicklingError):
        return AddressBook()


def input_error(func):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except (
            ValueError,
            PhoneFormatError,
            BirthdayFormatError,
            NameFormatError,
        ) as e:
            return str(e)
        except KeyError:
            return "Contact not found."
        except IndexError:
            return "Missing arguments. Please provide all necessary data."

    return inner


def parse_input(user_input):
    if not user_input.strip():
        return "", []
    cmd, *args = user_input.split()
    return cmd.strip().lower(), *args


@input_error
def add_contact(args, book):
    name, phone, *_ = args
    record = book.find(name)
    if record is None:
        record = Record(name)
        book.add_record(record)
        msg = "Contact added."
    else:
        msg = "Phone added to existing contact."
    record.add_phone(phone)
    return msg


@input_error
def change_contact(args, book):
    name, old_phone, new_phone = args
    record = book.find(name)
    if record:
        record.edit_phone(old_phone, new_phone)
        return "Phone updated."
    return "Contact not found."


@input_error
def show_phone(args, book):
    record = book.find(args[0])
    return str(record) if record else "Contact not found."


@input_error
def add_birthday(args, book):
    name, bday = args
    record = book.find(name)
    if record:
        record.add_birthday(bday)
        return "Birthday added."
    return "Contact not found."


@input_error
def show_birthday(args, book):
    record = book.find(args[0])
    if record and record.birthday:
        return f"{record.name.value}'s birthday: {record.birthday.value.strftime('%d.%m.%Y')}"
    return "Birthday info not found."


@input_error
def birthdays(args, book):
    upcoming = book.get_upcoming_birthdays()
    if not upcoming:
        return "No birthdays in the next 7 days."
    return "\n".join([f"{u['name']}: {u['congratulation_date']}" for u in upcoming])


def main():
    book = load_data()
    print("Welcome to the assistant bot!")

    commands = {
        "hello": lambda a, b: "How can I help you?",
        "add": add_contact,
        "change": change_contact,
        "phone": show_phone,
        "all": lambda a, b: (
            "\n".join(str(r) for r in b.data.values()) if b.data else "Book is empty."
        ),
        "add-birthday": add_birthday,
        "show-birthday": show_birthday,
        "birthdays": birthdays,
    }

    while True:
        user_input = input("Enter a command: ")
        command, *args = parse_input(user_input)

        if command in ["close", "exit"]:
            save_data(book)
            print("Good bye!")
            break

        handler = commands.get(command)
        if handler:
            print(handler(args, book))
        else:
            print("Invalid command.")


if __name__ == "__main__":
    main()
