"""Command-line interface and demonstration runner for the Library Management System."""

from __future__ import annotations

import argparse
from typing import Callable

from library_system import Library, LibraryError


def run_demo() -> None:
    """Demonstrate adding books, registering patrons, issuing, and returning books."""
    library = Library("City Central Library")
    print(f"=== {library.name} Demo ===\n")

    print("1. Adding books to catalog...")
    library.add_book("B001", "Clean Code", "Robert C. Martin", copies=2)
    library.add_book("B002", "The Pragmatic Programmer", "Andrew Hunt & David Thomas", copies=1)
    library.add_book("B003", "Design Patterns", "Erich Gamma et al.", copies=3)
    for book in library.list_all_books():
        print(f"   {book}")

    print("\n2. Registering library patrons...")
    library.register_patron("P001", "Aarav Sharma", "aarav@example.com")
    library.register_patron("P002", "Priya Verma", "priya@example.com")
    for patron in library.list_patrons():
        print(f"   {patron}")

    print("\n3. Issuing books to patrons...")
    r1 = library.issue_book("P001", "B001")
    r2 = library.issue_book("P001", "B002")
    r3 = library.issue_book("P002", "B001")
    for record in (r1, r2, r3):
        print(f"   {record}")

    print("\n4. Current book availability:")
    for book in library.list_all_books():
        print(f"   {book}")

    print("\n5. Attempting to issue an unavailable book (B002 to P002)...")
    try:
        library.issue_book("P002", "B002")
    except LibraryError as exc:
        print(f"   Expected error: {exc}")

    print("\n6. Returning a book (P001 returns B002)...")
    returned = library.return_book("P001", "B002")
    print(f"   {returned}")

    print("\n7. Updated availability and P001 borrowing records:")
    print(f"   B002 available copies: {library.check_availability('B002')}")
    for rec in library.get_patron_records("P001"):
        print(f"   {rec}")

    print("\n=== Demo Complete ===")


def _prompt_int(prompt: str, default: int | None = None) -> int:
    raw = input(prompt).strip()
    if not raw and default is not None:
        return default
    return int(raw)


def run_cli() -> None:
    """Run an interactive menu-driven CLI for managing the library."""
    library = Library("City Central Library")

    def handle_add_book() -> None:
        book_id = input("Book ID: ")
        title = input("Title: ")
        author = input("Author: ")
        copies = _prompt_int("Number of copies [1]: ", default=1)
        book = library.add_book(book_id, title, author, copies=copies)
        print(f"Added: {book}")

    def handle_register_patron() -> None:
        patron_id = input("Patron ID: ")
        name = input("Name: ")
        email = input("Email (optional): ")
        patron = library.register_patron(patron_id, name, email=email)
        print(f"Registered: {patron}")

    def handle_issue_book() -> None:
        patron_id = input("Patron ID: ")
        book_id = input("Book ID: ")
        loan_days = _prompt_int("Loan duration in days [14]: ", default=14)
        record = library.issue_book(patron_id, book_id, loan_days=loan_days)
        print(f"Issued: {record}")

    def handle_return_book() -> None:
        patron_id = input("Patron ID: ")
        book_id = input("Book ID: ")
        record = library.return_book(patron_id, book_id)
        print(f"Returned: {record}")

    def handle_list_books() -> None:
        books = library.list_all_books()
        if not books:
            print("No books in the catalog.")
            return
        for book in books:
            print(f"  {book}")

    def handle_list_patrons() -> None:
        patrons = library.list_patrons()
        if not patrons:
            print("No registered patrons.")
            return
        for patron in patrons:
            print(f"  {patron}")

    def handle_patron_records() -> None:
        patron_id = input("Patron ID: ")
        records = library.get_patron_records(patron_id)
        if not records:
            print("No borrowing records found for this patron.")
            return
        for record in records:
            print(f"  {record}")

    def handle_search_books() -> None:
        query = input("Search (ID, title, or author): ")
        matches = library.search_books(query)
        if not matches:
            print("No matching books found.")
            return
        for book in matches:
            print(f"  {book}")

    actions: dict[str, tuple[str, Callable[[], None]]] = {
        "1": ("Add a new book", handle_add_book),
        "2": ("Register a patron", handle_register_patron),
        "3": ("Issue a book to a patron", handle_issue_book),
        "4": ("Accept a returned book", handle_return_book),
        "5": ("List all books & availability", handle_list_books),
        "6": ("List all patrons", handle_list_patrons),
        "7": ("View patron borrowing records", handle_patron_records),
        "8": ("Search books", handle_search_books),
    }

    while True:
        print(f"\n--- {library.name} ---")
        for key, (label, _) in actions.items():
            print(f"  {key}. {label}")
        print("  0. Exit")

        choice = input("Select an option: ").strip()
        if choice == "0":
            print("Goodbye!")
            break
        action = actions.get(choice)
        if action is None:
            print("Invalid option. Please try again.")
            continue
        try:
            action[1]()
        except (LibraryError, ValueError) as exc:
            print(f"Error: {exc}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Library Management System")
    parser.add_argument(
        "--demo",
        action="store_true",
        help="Run a non-interactive demonstration of all library operations",
    )
    args = parser.parse_args()
    if args.demo:
        run_demo()
    else:
        run_cli()


if __name__ == "__main__":
    main()
