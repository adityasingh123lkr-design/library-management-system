"""Library class managing books, patrons, borrowing, and returning."""

from .models import Book, Patron


class Library:
    """Manages library books, registered patrons, and borrowing operations."""

    def __init__(self) -> None:
        self.books: list[Book] = []
        self.patrons: list[Patron] = []

    def add_book(self, title: str, author: str) -> None:
        """Create and add a new book to the library."""
        book = Book(title, author)
        self.books.append(book)
        print(f"Book '{title}' added successfully.")

    def register_patron(self, name: str) -> None:
        """Register a new patron in the library."""
        patron = Patron(name)
        self.patrons.append(patron)
        print(f"Patron '{name}' registered successfully.")

    def borrow_book(self, patron_name: str, book_title: str) -> None:
        """Issue an available book to a registered patron."""
        patron = next((p for p in self.patrons if p.name == patron_name), None)
        book = next((b for b in self.books if b.title == book_title), None)

        if patron and book:
            if book.available:
                book.available = False
                patron.borrowed_books.append(book)
                print(f"{patron_name} borrowed '{book_title}'.")
            else:
                print("Book is already borrowed.")
        else:
            print("Patron or book not found.")

    def return_book(self, patron_name: str, book_title: str) -> None:
        """Accept a returned book from a patron and mark it available."""
        patron = next((p for p in self.patrons if p.name == patron_name), None)

        if patron:
            for book in patron.borrowed_books:
                if book.title == book_title:
                    book.available = True
                    patron.borrowed_books.remove(book)
                    print(f"{patron_name} returned '{book_title}'.")
                    return
            print("Book not borrowed by this patron.")
        else:
            print("Patron not found.")

    def show_books(self) -> None:
        """Display all books in the library."""
        print("\nLibrary Books:")
        for book in self.books:
            book.display()

    def show_patrons(self) -> None:
        """Display all registered patrons and their borrowed books."""
        print("\nRegistered Patrons:")
        for patron in self.patrons:
            patron.display()
