import pickle
from collections import UserDict
from datetime import datetime, timedelta


class Field:
    def __init__(self, value):
        self.value = value

    def __str__(self):
        return str(self.value)


class Name(Field):
    pass


class Phone(Field):
    def __init__(self, value):
        if not self.validate(value):
            raise ValueError("Номер телефону має складатися з 10 цифр")
        super().__init__(value)

    @staticmethod
    def validate(value):
        return value.isdigit() and len(value) == 10


class Birthday(Field):
    def __init__(self, value):
        try:
            self.value = datetime.strptime(value, "%d.%m.%Y")
        except ValueError:
            raise ValueError("Невірний формат дати. Використовуйте ДД.ММ.РРРР")


class Record:
    def __init__(self, name):
        self.name = Name(name)
        self.phones = []
        self.birthday = None

    def add_phone(self, phone):
        self.phones.append(Phone(phone))

    def remove_phone(self, phone):
        self.phones = [p for p in self.phones if p.value != phone]

    def edit_phone(self, old_phone, new_phone):
        for i, phone in enumerate(self.phones):
            if phone.value == old_phone:
                self.phones[i] = Phone(new_phone)
                return
        raise ValueError(f"Телефон {old_phone} не знайдено")

    def find_phone(self, phone):
        for p in self.phones:
            if p.value == phone:
                return p
        return None

    def add_birthday(self, birthday):
        self.birthday = Birthday(birthday)

    def __str__(self):
        phones_str = '; '.join(p.value for p in self.phones)
        birthday_str = f", день народження: {self.birthday.value.strftime('%d.%m.%Y')}" if self.birthday else ""
        return f"Контакт: {self.name.value}, телефони: {phones_str}{birthday_str}"


class AddressBook(UserDict):
    def add_record(self, record):
        self.data[record.name.value] = record

    def find(self, name):
        return self.data.get(name)

    def delete(self, name):
        if name in self.data:
            del self.data[name]

    def get_upcoming_birthdays(self, days=7):
        today = datetime.today().date()
        upcoming = []

        for record in self.data.values():
            if record.birthday:
                birthday_date = record.birthday.value.date()
                birthday_this_year = birthday_date.replace(year=today.year)

                if birthday_this_year < today:
                    birthday_this_year = birthday_date.replace(year=today.year + 1)

                days_until_birthday = (birthday_this_year - today).days

                if 0 <= days_until_birthday <= days:
                    if birthday_this_year.weekday() >= 5:
                        days_to_add = 7 - birthday_this_year.weekday()
                        birthday_this_year += timedelta(days=days_to_add)

                    upcoming.append({
                        "name": record.name.value,
                        "birthday": birthday_this_year.strftime("%d.%m.%Y")
                    })

        return upcoming


def save_data(book, filename="addressbook.pkl"):
    """Зберігає адресну книгу у файл за допомогою pickle"""
    with open(filename, "wb") as f:
        pickle.dump(book, f)


def load_data(filename="addressbook.pkl"):
    """Завантажує адресну книгу з файлу за допомогою pickle"""
    try:
        with open(filename, "rb") as f:
            return pickle.load(f)
    except FileNotFoundError:
        return AddressBook()


def input_error(func):
    def inner(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except ValueError as e:
            return str(e)
        except KeyError:
            return "Контакт не знайдено."
        except IndexError:
            return "Невірний формат команди."
    return inner


def parse_input(user_input):
    cmd, *args = user_input.split()
    cmd = cmd.strip().lower()
    return cmd, args


@input_error
def add_contact(args, book):
    if len(args) < 2:
        return "Будь ласка, вкажіть ім'я та телефон."
    name, phone, *_ = args
    record = book.find(name)
    message = "Контакт оновлено."
    if record is None:
        record = Record(name)
        book.add_record(record)
        message = "Контакт додано."
    record.add_phone(phone)
    return message


@input_error
def change_contact(args, book):
    if len(args) < 3:
        return "Будь ласка, вкажіть ім'я, старий телефон та новий телефон."
    name, old_phone, new_phone = args
    record = book.find(name)
    if record:
        record.edit_phone(old_phone, new_phone)
        return "Контакт оновлено."
    return "Контакт не знайдено."


@input_error
def show_phone(args, book):
    if len(args) < 1:
        return "Будь ласка, вкажіть ім'я."
    name = args[0]
    record = book.find(name)
    if record:
        return str(record)
    return "Контакт не знайдено."


@input_error
def show_all(book):
    if not book.data:
        return "Контакти відсутні."
    return "\n".join(str(record) for record in book.data.values())


@input_error
def add_birthday(args, book):
    if len(args) < 2:
        return "Будь ласка, вкажіть ім'я та дату народження (ДД.ММ.РРРР)."
    name, birthday = args
    record = book.find(name)
    if record:
        record.add_birthday(birthday)
        return "День народження додано."
    return "Контакт не знайдено."


@input_error
def show_birthday(args, book):
    if len(args) < 1:
        return "Будь ласка, вкажіть ім'я."
    name = args[0]
    record = book.find(name)
    if record and record.birthday:
        return f"День народження {name}: {record.birthday.value.strftime('%d.%m.%Y')}"
    elif record:
        return f"У {name} не вказано день народження."
    return "Контакт не знайдено."


@input_error
def birthdays(book):
    upcoming = book.get_upcoming_birthdays()
    if not upcoming:
        return "Немає днів народження на наступний тиждень."
    result = "Дні народження на наступний тиждень:\n"
    result += "\n".join(f"{item['name']}: {item['birthday']}" for item in upcoming)
    return result


def main():
    book = load_data()
    print("Вітаю! Я ваш помічник з адресною книгою.")

    while True:
        user_input = input("Введіть команду: ").strip()
        
        if not user_input:
            continue
            
        command, args = parse_input(user_input)

        if command in ["close", "exit", "вихід"]:
            save_data(book)
            print("До побачення!")
            break

        elif command in ["hello", "привіт"]:
            print("Чим можу допомогти?")

        elif command in ["add", "додати"]:
            print(add_contact(args, book))

        elif command in ["change", "змінити"]:
            print(change_contact(args, book))

        elif command in ["phone", "телефон"]:
            print(show_phone(args, book))

        elif command in ["all", "всі"]:
            print(show_all(book))

        elif command in ["add-birthday", "додати-день-народження"]:
            print(add_birthday(args, book))

        elif command in ["show-birthday", "показати-день-народження"]:
            print(show_birthday(args, book))

        elif command in ["birthdays", "дні-народження"]:
            print(birthdays(book))

        else:
            print("Невірна команда.")


if __name__ == "__main__":
    main()
