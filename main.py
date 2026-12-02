"""Entry point for the Library Management System (Advanced Python Assignment 01)."""

import argparse

from library_system import Library


def run_driver_code() -> None:
    """Run the driver code specified in the assignment PDF."""
    library = Library()

    # Adding books
    library.add_book("Python Basics", "John Smith")
    library.add_book("Data Structures", "Alice Brown")

    # Registering patrons
    library.register_patron("Rahul")
    library.register_patron("Priya")

    # Borrowing books
    library.borrow_book("Rahul", "Python Basics")

    # Display data
    library.show_books()
    library.show_patrons()

    # Returning books
    library.return_book("Rahul", "Python Basics")

    # Display updated data
    library.show_books()


def run_interactive() -> None:
    """Run the menu-driven flowchart from the assignment PDF."""
    library = Library()

    while True:
        print("\n=== Library Management System ===")
        print("1. Add Book")
        print("2. Register Patron")
        print("3. View Books & Patrons")
        print("4. Borrow Book")
        print("5. Return Book")

        choice = input("Select operation (1-5): ").strip()

        if choice == "1":
            title = input("Enter book title: ").strip()
            author = input("Enter book author: ").strip()
            library.add_book(title, author)
        elif choice == "2":
            name = input("Enter patron name: ").strip()
            library.register_patron(name)
        elif choice == "3":
            library.show_books()
            library.show_patrons()
        elif choice == "4":
            patron_name = input("Enter patron name: ").strip()
            book_title = input("Enter book title: ").strip()
            library.borrow_book(patron_name, book_title)
        elif choice == "5":
            patron_name = input("Enter patron name: ").strip()
            book_title = input("Enter book title: ").strip()
            library.return_book(patron_name, book_title)
        else:
            print("Invalid choice. Please select 1-5.")

        cont = input("\nContinue? (yes/no): ").strip().lower()
        if cont not in ("yes", "y"):
            print("Exiting Library Management System.")
            break


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Library Management System - Advanced Python Assignment 01"
    )
    parser.add_argument(
        "--interactive",
        action="store_true",
        help="Run the interactive menu based on the system flowchart",
    )
    args = parser.parse_args()
    if args.interactive:
        run_interactive()
    else:
        run_driver_code()


if __name__ == "__main__":
    main()
