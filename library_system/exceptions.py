"""Custom exceptions for the Library Management System."""


class LibraryError(Exception):
    """Base exception for all library domain errors."""


class DuplicateEntryError(LibraryError):
    """Raised when attempting to add a book or patron with an existing ID."""


class BookNotFoundError(LibraryError):
    """Raised when a requested book ID does not exist in the library."""


class PatronNotFoundError(LibraryError):
    """Raised when a requested patron ID is not registered in the library."""


class BookUnavailableError(LibraryError):
    """Raised when no copies of a requested book are currently available."""


class AlreadyBorrowedError(LibraryError):
    """Raised when a patron tries to borrow a book they already hold."""


class LoanNotFoundError(LibraryError):
    """Raised when attempting to return a book not currently borrowed by the patron."""
