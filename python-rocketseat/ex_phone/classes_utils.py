import uuid
import json
import os
import copy

PHONEBOOK_DATA_PATH = 'phonebok_data.json'

class SessionManager:
	def __init__(self):
		self.original_state = None
		self.has_changed = False

	def create_backup(self, back_subject, back_attr):
		self.original_state = copy.deepcopy(getattr(back_subject, back_attr))
		self.has_changed = False
	
	def restore_backup(self, back_subject, back_attr):
		if self.original_state:
			setattr(back_subject, back_attr, self.original_state)

class Contact:
	def __init__(
		self,
		name: str,
		cellphone: str,
		email: str,
		favorite: bool = False,
		id: str = None,
	):
		self.id = str(uuid.uuid4()) if id is None else id
		self.name = name
		self.cellphone = cellphone
		self.email = email
		self.favorite = favorite

	def update_attribute(self, attr_name, new_value) -> None:
		if hasattr(self, attr_name):
			setattr(self, attr_name, new_value)
		else:
			raise ValueError(f"Contact has no attribute {attr_name}")


class Phonebook:
	def __init__(self):
		print(f"Initiating Phonebook...")
		self.contacts = []

		if os.path.exists(PHONEBOOK_DATA_PATH):
			print(f"Phonebook Data found, attempting to initiate Phonebook...")
			phonebook_data = None
			
			with open('phonebook_data.json', 'r', encoding = 'utf8') as current_data:
				phonebook_data = json.load(current_data)
			
			len_phonebook = len(phonebook_data)
			if len_phonebook == 0:
				print("No recoverable data found.")
			else:
				phonebook_data = Phonebook.consistency_check(phonebook_data)
				
				if len(phonebook_data) > 0:
					for contact in phonebook_data:
						self.contacts.append(
							Contact(
								contact['name'],
								contact['cellphone'],
								contact['email'],
								contact['favorite'],
								contact['id']
							)
						)
				else:
					print(f"No recoverable data found out of {len(len_phonebook)}")
					answer = input("Delete file? ")
					if answer.lower() in ['y', 'yes']:
						os.remove(PHONEBOOK_DATA_PATH)

		print(f"Phonebook initiated successfully!")
		
	@staticmethod
	def save_state(contacts_list: list):
		contacts_data = []

		for entry in contacts_list:
			contacts_data.append(vars(entry))

		with open("phonebook_data.json", "w", encoding='utf8') as f:
			json.dump(contacts_data, f, indent=4, ensure_ascii=False)

	@staticmethod
	def consistency_check(phone_data: list):
		ret_data = []
		len_data = len(phone_data)

		required_keys = set(vars(Contact("", "", "")).keys())
		for entry in phone_data.copy():
			if not required_keys.issubset(entry.keys()):
				phone_data.remove(entry)
			else:
				ret_data.append(entry)

		if len(ret_data) != len_data:
			Phonebook.save_state(ret_data)

		print(f"Was able to retrieve {len(ret_data)} out of {len(len_data)} entries...")
		return ret_data

	def create_contact(self, contact_data: dict) -> bool:
		print(f"Creating new contact with following data: ")
		for key, value in contact_data.items():
			print(f"{key}: {value}")

		contact = Contact(
			name = contact_data['name'],
			cellphone = contact_data['cellphone'],
			email = contact_data['email'],
			favorite = contact_data['favorite']
		)

		self.contacts.append(contact)

	def read_contact(self, contact_attr = None, contact_value = None) -> Contact:
		if contact_attr is None:
			self.print_contacts()
		elif contact_attr == 'favorite':
			self.print_favorites()
		else:
			for entry in self.contacts:
				if contact_value.lower() in getattr(entry, contact_attr).lower():
					for key, value in vars(entry):
						print(f"{key}: {value}")

	def print_contacts(self):
		for contact in self.contacts:
			for key, value in vars(contact).items():
				print(f"{key}: {value}")

			print()
			
	def print_favorites(self):
		for contact in self.contacts:
			if contact.favorite == True:
				for key, value in vars(contact).items():
					print(f"{key}: {value}")

			print()

	def update_contact(self, contact_attr, search_param, new_value, favorite = None) -> None:
		affected_contacts = []

		for contact in self.contacts:
			if getattr(contact, contact_attr).lower() == search_param.lower():
				affected_contacts.append(contact)
		
		print("Changes will affect the following contact(s):")
		for contact in affected_contacts:
			for key, value in vars(contact).items():
				print(f"\t{key}: {value}")
			print()

		choice = input("Wish to change (y/n)? ")
		if choice.lower() in ['yes', 'y']:
			if favorite:
				for entry in affected_contacts:
					print(f"\t- {getattr(entry, 'favorite')} alterado para {not getattr(entry, 'favorite')}")
					entry.update_attribute('favorite', not getattr(entry, 'favorite'))
			else:
				for entry in affected_contacts:
					print(f"\t- {getattr(entry, contact_attr)} alterado para {new_value}")
					entry.update_attribute(contact_attr, new_value)

	def delete_contact(self, contact_attr, search_param) -> bool:
		affected_contacts = []

		for contact in self.contacts:
			if getattr(contact, contact_attr).lower() == search_param.lower():
				affected_contacts.append(contact)
		
		print("Changes will affect the following contact(s):")
		for contact in affected_contacts:
			for key, value in vars(contact).items():
				print(f"\t{key}: {value}")
			print()

		choice = input("Wish to delete (y/n)? ")
		if choice.lower() in ['yes', 'y']:
			for contact_to_delete in affected_contacts:
				self.contacts.remove(contact_to_delete)
