"""Book and Patron classes for Advanced Python Assignment 01."""


class Book:
    """Represents a book in the library with title, author, and availability."""

    def __init__(self, title: str, author: str) -> None:
        self.title = title
        self.author = author
        self.available = True

    def display(self) -> None:
        """Print book details and availability status."""
        status = "Available" if self.available else "Borrowed"
        print(f"Title: {self.title}, Author: {self.author}, Status: {status}")


class Patron:
    """Represents a library patron and tracks their borrowed books."""

    def __init__(self, name: str) -> None:
        self.name = name
        self.borrowed_books: list[Book] = []

    def display(self) -> None:
        """Print patron details and currently borrowed book titles."""
        print(f"Patron: {self.name}")
        if self.borrowed_books:
            print("Borrowed Books:")
            for book in self.borrowed_books:
                print("-", book.title)
        else:
            print("No books borrowed.")
