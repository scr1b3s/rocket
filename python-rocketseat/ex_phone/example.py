import argparse
from classes_utils import Phonebook, SessionManager
from typing import Union
import sys

EXIT_COMMANDS = ["quit", "exit", "close"]
VALID_COMMANDS = ["add", "view", "edit", "del", "delete", "fav"]


def interactive_mode(parser: argparse.ArgumentParser):
	while True:
		command = input("Enter command (or 'quit', 'exit', or 'close' to exit): ")
		if command.lower() in EXIT_COMMANDS:
			break
		elif command.lower() in VALID_COMMANDS:
			parse_commands(parser, command.lower())
		else:
			parser.print_help()

def add(phonebook: Phonebook, args: Union[argparse.Namespace, None] = None) -> None:
    if args:
        contact_data = {
            'name': args.name,
            'cellphone': args.cellphone,
            'email': args.email,
            'favorite': args.favorite == 'true'
        }
    else:
        name = input("Enter contact name: ")
        cellphone = input("Enter phone: ")
        email = input("Enter email: ")
        favorite = input("Is favorite? (y/n): ").lower() in ['y', 'yes']
        
        contact_data = {
            'name': name,
            'cellphone': cellphone,
            'email': email,
            'favorite': favorite
        }
    
    phonebook.create_contact(contact_data)

def edit(phonebook: Phonebook, args: Union[argparse.Namespace, None] = None) -> None:
    if args and args.contact_attr and args.attr_value and args.new_value:
        phonebook.update_contact(args.contact_attr, args.attr_value, args.new_value)
    else:
        contact_attr = input("Which attribute to edit? (name/cellphone/email): ")
        attr_value = input("Current value to search for: ")
        new_value = input("New value: ")
        phonebook.update_contact(contact_attr, attr_value, new_value)

def delete(phonebook: Phonebook, args: Union[argparse.Namespace, None] = None) -> None:
    if args and args.contact_attr and args.search_param:
        phonebook.delete_contact(args.contact_attr, args.search_param)
    else:
        contact_attr = input("Search by which attribute? (name/cellphone/email): ")
        search_param = input("Value to search for deletion: ")
        phonebook.delete_contact(contact_attr, search_param)

def view(phonebook: Phonebook, args: Union[argparse.Namespace, None] = None) -> None:
    if args and args.contact_attr:
        phonebook.read_contact(args.contact_attr, args.attr_value)
    else:
        choice = input("View all contacts or filter? (all/filter): ")
        if choice.lower() == 'filter':
            contact_attr = input("Filter by which attribute? (name/cellphone/email/favorite): ")
            if contact_attr == 'favorite':
                phonebook.read_contact('favorite')
            else:
                attr_value = input(f"Value to search for in {contact_attr}: ")
                phonebook.read_contact(contact_attr, attr_value)
        else:
            phonebook.read_contact()

def fav(phonebook: Phonebook, args: Union[argparse.Namespace, None] = None) -> None:
    if args and args.contact_attr and args.attr_value:
        phonebook.update_contact(args.contact_attr, args.attr_value, None, favorite=True)
    else:
        contact_attr = input("Search by which attribute? (name/cellphone/email): ")
        attr_value = input("Value to search for toggle: ")
        phonebook.update_contact(contact_attr, attr_value, None, favorite=True)

def parse_commands(parser: argparse.ArgumentParser, command: str = None, args: argparse.Namespace = None):
	phonebook = Phonebook()

	if command in ['add', 'edit', 'del', 'fav']:
		bkp = SessionManager()
		bkp.create_backup(phonebook, 'contacts')

	if command is None:
		interactive_mode(parser)
	elif command == "add":
		add(phonebook, args)
	elif command == "view":
		view(phonebook, args)
	elif command == "edit":
		edit(phonebook, args)
	elif command == "del":
		delete(phonebook, args)
	elif command == "fav":
		fav(phonebook, args)
	else:
		parser.print_help()
	
	# Perguntar sobre salvar apenas para comandos que modificam dados
	if command in ['add', 'edit', 'del', 'fav']:
		choice = input("Wish to save? (y/n): ")
		if choice.lower() in ['y', 'yes']:
			Phonebook.save_state(phonebook.contacts)
		else:
			bkp.restore_backup(phonebook, 'contacts')

def main():
	parser = argparse.ArgumentParser(
		description="Simple contact list implementation, stores the contacts info in a .txt file that is created if it doesn't exists."
	)

	sub = parser.add_subparsers(dest="command", help="Available commands")

	# Base arguments:
	add_parser = sub.add_parser(
		"add", 
		help = "Adds a new Contact to the List."
	)
	add_parser.add_argument(
		'name',
		nargs='?',
		help = "Contact name (optional - prompts if not provided)."
	)
	add_parser.add_argument(
		'cellphone',
		nargs='?',
		help = "Contact phone number (optional - prompts if not provided)."
	)
	add_parser.add_argument(
		'email',
		nargs='?',
		help = "Contact email address (optional - prompts if not provided)."
	)
	add_parser.add_argument(
		'favorite',
		nargs='?',
		help = "Is contact favorite? true/false (optional - prompts if not provided)"
	)


	view_parser = sub.add_parser(
		"view",
		help = "Views the list of contacts"
	)
	view_parser.add_argument(
		'contact_attr',
		nargs="?",
		help = "Attribute to search by."
	)
	view_parser.add_argument(
		'attr_value',
		nargs="?",
		help = "Value to search for."
	)


	edit_parser = sub.add_parser(
		"edit",
		help = "Edits a contact from the list."
	)
	edit_parser.add_argument(
		'contact_attr',
		nargs='?',
		help = 'Attribute to search by (optional - prompts if not provided).'
	)
	edit_parser.add_argument(
		'attr_value',
		nargs='?',
		help = 'Current value to search for (optional - prompts if not provided).'
	)
	edit_parser.add_argument(
		'new_value',
		nargs='?',
		help = 'New value to update to (optional - prompts if not provided).'
	)
	
	
	del_parser = sub.add_parser(
		"del", 
		help="Deletes a contact from the list."
	)
	del_parser.add_argument(
		'contact_attr',
		nargs='?',
		help = 'Attribute to search by (optional - prompts if not provided).'
	)
	del_parser.add_argument(
		'search_param',
		nargs='?',
		help = 'Value to search for deletion (optional - prompts if not provided).'
	)
	

	fav_parser = sub.add_parser(
		"fav",
		help="Marks/Un-marks a contact as a favorite."
	)
	fav_parser.add_argument(
		'contact_attr',
		nargs='?',
		help='Attribute to search by (optional - prompts if not provided).'
	)
	fav_parser.add_argument(
		'attr_value',
		nargs='?',
		help = 'Value to search for toggle (optional - prompts if not provided).'
	)


	# add  		 == "C": Contact Class => Database. Should be able to edit directly the text file.
	# view 		 == "R": Should it be printed simply? How can we implement the "favorite view"?
	# edit + fav == "U": How should the edit part be implemented? fav also edits a given Contact...
	# del  		 == "D": The deletion part is very important... But it's kind of an chore to think about.

	args = parser.parse_args()
	
	if args.command is None:
		interactive_mode(parser)
	else:
		parse_commands(parser, args.command, args)
		sys.exit(0)


if __name__ == "__main__":
	main()
