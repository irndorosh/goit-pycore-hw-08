import collections
from datetime import datetime, timedelta


class AddressBookError(Exception):
    pass


class NameFormatError(AddressBookError):
    pass


class PhoneFormatError(AddressBookError):
    pass


class BirthdayFormatError(AddressBookError):
    pass


class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)


class Name(Field):
    def __init__(self, value):
        if not value or len(value.strip()) < 2:
            raise NameFormatError("Name must be at least 2 characters long.")
        super().__init__(value.strip())


class Phone(Field):
    def __init__(self, value):
        if not (value.isdigit() and len(value) == 10):
            raise PhoneFormatError("Phone number must contain 10 digits.")
        super().__init__(value)


class Birthday(Field):
    def __init__(self, value):
        try:
            self.value = datetime.strptime(value, "%d.%m.%Y").date()
        except ValueError:
            raise BirthdayFormatError("Invalid date format. Use DD.MM.YYYY")


class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone):
        self.phones.append(Phone(phone))

    def add_birthday(self, birthday_str):
        self.birthday = Birthday(birthday_str)

    def edit_phone(self, old_phone, new_phone):
        for i, p in enumerate(self.phones):
            if p.value == old_phone:
                self.phones[i] = Phone(new_phone)
                return
        raise ValueError(f"Phone {old_phone} not found.")

    def find_phone(self, phone):
        for p in self.phones:
            if p.value == phone:
                return p
        return None

    def __str__(self):
        bd_str = (
            self.birthday.value.strftime("%d.%m.%Y") if self.birthday else "Not set"
        )
        ph_str = "; ".join(p.value for p in self.phones) if self.phones else "No phones"
        return f"Contact name: {self.name.value:10} | phones: {ph_str:25} | birthday: {bd_str}"


class AddressBook(collections.UserDict):
    def add_record(self, record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

    def get_upcoming_birthdays(self):
        today = datetime.today().date()
        upcoming = []
        for record in self.data.values():
            if not record.birthday:
                continue
            bday = record.birthday.value.replace(year=today.year)
            if bday < today:
                bday = bday.replace(year=today.year + 1)
            if 0 <= (bday - today).days <= 7:
                congrat_date = bday
                if congrat_date.weekday() == 5:
                    congrat_date += timedelta(days=2)
                elif congrat_date.weekday() == 6:
                    congrat_date += timedelta(days=1)
                upcoming.append(
                    {
                        "name": record.name.value,
                        "congratulation_date": congrat_date.strftime("%d.%m.%Y"),
                    }
                )
        return upcoming
