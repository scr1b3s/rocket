from faker import Faker
import random
import json
import os
from classes_utils import Contact, Phonebook

FAKE = Faker("pt_BR")
PHONEBOOK_DATA = "phonebook_data.json"


def generate_mock_data(num: int = 5):
	contact_list = []

	for _ in range(num):
		name = f"{FAKE.first_name()} {FAKE.last_name()}"
		cellphone = FAKE.cellphone_number()
		email = FAKE.free_email()
		favorite = bool(random.getrandbits(1))

		contact = Contact(
			name=name, cellphone=cellphone, email=email, favorite=favorite
		)

		contact_list.append(contact)

	return contact_list


def generate_text_file(data_length: int = 10) -> None:
	if os.path.exists(PHONEBOOK_DATA):
		print("Phonebook Data already exists, skipping...")
		return None

	contacts_data_raw = generate_mock_data(data_length)
	phone = Phonebook(contacts_data_raw)

	contacts_data = []
	for entry in phone.__getattribute__("contacts"):
		print(f"Appending: {vars(entry)}")
		contacts_data.append(vars(entry))

	with open("phonebook_data.json", "w", encoding='utf8') as f:
		json.dump(contacts_data, f, indent=4, ensure_ascii=False)


if __name__ == "__main__":
	generate_text_file()
