"""Core Library service class coordinating books, patrons, and borrowing records."""

from __future__ import annotations

from datetime import datetime

from .exceptions import (
    AlreadyBorrowedError,
    BookNotFoundError,
    BookUnavailableError,
    DuplicateEntryError,
    PatronNotFoundError,
)
from .models import Book, BorrowRecord, Patron, build_borrow_record


class Library:
    """Manages library books, registered patrons, and borrowing transactions."""

    def __init__(self, name: str = "Central Library") -> None:
        cleaned_name = name.strip()
        if not cleaned_name:
            raise ValueError("Library name cannot be empty.")
        self.name = cleaned_name
        self._books: dict[str, Book] = {}
        self._patrons: dict[str, Patron] = {}
        self._records: list[BorrowRecord] = []
        self._record_counter = 0

    def add_book(
        self, book_id: str, title: str, author: str, copies: int = 1
    ) -> Book:
        """Add a new book to the library catalog."""
        normalized_id = book_id.strip()
        if normalized_id in self._books:
            raise DuplicateEntryError(
                f"Book with ID '{normalized_id}' already exists."
            )
        book = Book(
            book_id=normalized_id,
            title=title,
            author=author,
            total_copies=copies,
        )
        self._books[book.book_id] = book
        return book

    def add_book_copies(self, book_id: str, count: int) -> Book:
        """Add additional copies to an existing book in the catalog."""
        book = self.get_book(book_id)
        book.add_copies(count)
        return book

    def register_patron(
        self, patron_id: str, name: str, email: str = ""
    ) -> Patron:
        """Register a new patron in the library system."""
        normalized_id = patron_id.strip()
        if normalized_id in self._patrons:
            raise DuplicateEntryError(
                f"Patron with ID '{normalized_id}' is already registered."
            )
        patron = Patron(patron_id=normalized_id, name=name, email=email)
        self._patrons[patron.patron_id] = patron
        return patron

    def get_book(self, book_id: str) -> Book:
        """Retrieve a book by ID or raise BookNotFoundError."""
        normalized_id = book_id.strip()
        book = self._books.get(normalized_id)
        if book is None:
            raise BookNotFoundError(f"Book '{normalized_id}' was not found.")
        return book

    def get_patron(self, patron_id: str) -> Patron:
        """Retrieve a registered patron by ID or raise PatronNotFoundError."""
        normalized_id = patron_id.strip()
        patron = self._patrons.get(normalized_id)
        if patron is None:
            raise PatronNotFoundError(f"Patron '{normalized_id}' is not registered.")
        return patron

    def issue_book(
        self,
        patron_id: str,
        book_id: str,
        loan_days: int = 14,
        issued_at: datetime | None = None,
    ) -> BorrowRecord:
        """Issue an available copy of a book to a registered patron."""
        patron = self.get_patron(patron_id)
        book = self.get_book(book_id)

        if patron.has_borrowed(book.book_id):
            raise AlreadyBorrowedError(
                f"Patron '{patron.patron_id}' already holds a copy of '{book.title}'."
            )
        if not book.is_available:
            raise BookUnavailableError(
                f"Book '{book.title}' ({book.book_id}) currently has no available copies."
            )

        self._record_counter += 1
        record_id = f"BR-{self._record_counter:04d}"
        record = build_borrow_record(
            record_id=record_id,
            book_id=book.book_id,
            patron_id=patron.patron_id,
            loan_days=loan_days,
            issued_at=issued_at,
        )

        # Update book availability first; record_issue has already been pre-checked.
        book.issue_copy()
        patron.record_issue(record)
        self._records.append(record)
        return record

    def return_book(
        self,
        patron_id: str,
        book_id: str,
        returned_at: datetime | None = None,
    ) -> BorrowRecord:
        """Accept a returned book from a patron and restore book availability."""
        patron = self.get_patron(patron_id)
        book = self.get_book(book_id)

        record = patron.record_return(book.book_id, returned_at=returned_at)
        book.accept_return()
        return record

    def check_availability(self, book_id: str) -> int:
        """Return the number of currently available copies for book_id."""
        return self.get_book(book_id).available_copies or 0

    def list_all_books(self) -> list[Book]:
        """Return all books in the catalog."""
        return list(self._books.values())

    def list_available_books(self) -> list[Book]:
        """Return only books with at least one available copy."""
        return [book for book in self._books.values() if book.is_available]

    def list_patrons(self) -> list[Patron]:
        """Return all registered patrons."""
        return list(self._patrons.values())

    def search_books(self, query: str) -> list[Book]:
        """Search books case-insensitively by ID, title, or author."""
        needle = query.strip().lower()
        if not needle:
            return self.list_all_books()
        return [
            book
            for book in self._books.values()
            if needle in book.book_id.lower()
            or needle in book.title.lower()
            or needle in book.author.lower()
        ]

    def get_patron_records(
        self, patron_id: str, active_only: bool = False
    ) -> list[BorrowRecord]:
        """Return borrowing records for a patron (all or only currently active)."""
        patron = self.get_patron(patron_id)
        if active_only:
            return list(patron.active_loans.values())
        return list(patron.borrowing_history)

    def get_all_records(self, active_only: bool = False) -> list[BorrowRecord]:
        """Return all borrowing records in the library (all or only active)."""
        if active_only:
            return [record for record in self._records if not record.is_returned]
        return list(self._records)
