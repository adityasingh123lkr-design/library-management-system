"""Domain models for books, patrons, and borrowing records."""

from __future__ import annotations

from dataclasses import dataclass, field
from datetime import datetime, timedelta

from .exceptions import (
    AlreadyBorrowedError,
    BookUnavailableError,
    LoanNotFoundError,
)


def _require_non_empty(value: str, field_name: str) -> str:
    """Validate that a string field is non-empty after stripping whitespace."""
    cleaned = value.strip()
    if not cleaned:
        raise ValueError(f"{field_name} cannot be empty.")
    return cleaned


@dataclass
class Book:
    """Represents a book title in the library catalog and tracks its copy availability."""

    book_id: str
    title: str
    author: str
    total_copies: int = 1
    available_copies: int | None = None

    def __post_init__(self) -> None:
        self.book_id = _require_non_empty(self.book_id, "book_id")
        self.title = _require_non_empty(self.title, "title")
        self.author = _require_non_empty(self.author, "author")
        if self.total_copies < 1:
            raise ValueError("total_copies must be at least 1.")
        if self.available_copies is None:
            self.available_copies = self.total_copies
        if not (0 <= self.available_copies <= self.total_copies):
            raise ValueError("available_copies must be between 0 and total_copies.")

    @property
    def is_available(self) -> bool:
        """Return True if at least one copy can be issued."""
        return self.available_copies > 0

    @property
    def borrowed_copies(self) -> int:
        """Return the number of copies currently issued to patrons."""
        return self.total_copies - self.available_copies

    def issue_copy(self) -> None:
        """Decrement available copies when a book is issued."""
        if not self.is_available:
            raise BookUnavailableError(
                f"No available copies of '{self.title}' ({self.book_id})."
            )
        self.available_copies -= 1

    def accept_return(self) -> None:
        """Increment available copies when a borrowed copy is returned."""
        if self.available_copies >= self.total_copies:
            raise ValueError(
                f"All copies of '{self.title}' ({self.book_id}) are already in the library."
            )
        self.available_copies += 1

    def add_copies(self, count: int) -> None:
        """Increase the library's stock for this book."""
        if count < 1:
            raise ValueError("count must be at least 1.")
        self.total_copies += count
        self.available_copies += count

    def __str__(self) -> str:
        return (
            f"[{self.book_id}] {self.title} by {self.author} "
            f"(Available: {self.available_copies}/{self.total_copies})"
        )


@dataclass
class BorrowRecord:
    """Represents a single borrowing transaction between a patron and a book."""

    record_id: str
    book_id: str
    patron_id: str
    issued_at: datetime
    due_date: datetime
    returned_at: datetime | None = None

    @property
    def is_returned(self) -> bool:
        """Return True once the borrowed book has been returned."""
        return self.returned_at is not None

    def is_overdue(self, as_of: datetime | None = None) -> bool:
        """Check whether the loan is overdue relative to returned_at or as_of."""
        reference = self.returned_at or as_of or datetime.now()
        return reference > self.due_date

    def mark_returned(self, returned_at: datetime | None = None) -> None:
        """Record the timestamp when the book was returned."""
        if self.is_returned:
            raise ValueError(f"Borrow record '{self.record_id}' is already returned.")
        self.returned_at = returned_at or datetime.now()

    def __str__(self) -> str:
        status = (
            f"Returned on {self.returned_at:%Y-%m-%d %H:%M}"
            if self.returned_at
            else f"Issued (Due {self.due_date:%Y-%m-%d})"
        )
        return (
            f"Record {self.record_id}: Book {self.book_id} -> Patron {self.patron_id} "
            f"[{status}]"
        )


@dataclass
class Patron:
    """Represents a registered library patron and tracks active and past loans."""

    patron_id: str
    name: str
    email: str = ""
    active_loans: dict[str, BorrowRecord] = field(default_factory=dict)
    borrowing_history: list[BorrowRecord] = field(default_factory=list)

    def __post_init__(self) -> None:
        self.patron_id = _require_non_empty(self.patron_id, "patron_id")
        self.name = _require_non_empty(self.name, "name")
        self.email = self.email.strip()

    def has_borrowed(self, book_id: str) -> bool:
        """Return True if the patron currently holds a copy of book_id."""
        return book_id in self.active_loans

    @property
    def active_loan_count(self) -> int:
        """Return the number of books currently borrowed by this patron."""
        return len(self.active_loans)

    def record_issue(self, record: BorrowRecord) -> None:
        """Attach a new borrow record to the patron's active loans and history."""
        if record.book_id in self.active_loans:
            raise AlreadyBorrowedError(
                f"Patron '{self.patron_id}' already has an active loan for book '{record.book_id}'."
            )
        self.active_loans[record.book_id] = record
        self.borrowing_history.append(record)

    def record_return(
        self, book_id: str, returned_at: datetime | None = None
    ) -> BorrowRecord:
        """Close the patron's active loan for book_id and return the updated record."""
        record = self.active_loans.pop(book_id, None)
        if record is None:
            raise LoanNotFoundError(
                f"Patron '{self.patron_id}' has no active loan for book '{book_id}'."
            )
        record.mark_returned(returned_at)
        return record

    def __str__(self) -> str:
        email_part = f" <{self.email}>" if self.email else ""
        return (
            f"[{self.patron_id}] {self.name}{email_part} "
            f"(Active loans: {self.active_loan_count}, Total borrows: {len(self.borrowing_history)})"
        )


def build_borrow_record(
    record_id: str,
    book_id: str,
    patron_id: str,
    loan_days: int = 14,
    issued_at: datetime | None = None,
) -> BorrowRecord:
    """Create a BorrowRecord with validated loan duration."""
    if loan_days < 1:
        raise ValueError("loan_days must be at least 1.")
    issue_time = issued_at or datetime.now()
    return BorrowRecord(
        record_id=record_id,
        book_id=book_id,
        patron_id=patron_id,
        issued_at=issue_time,
        due_date=issue_time + timedelta(days=loan_days),
    )
