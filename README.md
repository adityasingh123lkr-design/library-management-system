# Library Management System

An object-oriented **Library Management System** implemented in Python that maintains books and library patrons, supports adding books, registering patrons, issuing books, and accepting returned books, and efficiently tracks book availability and patron borrowing records.

## Problem Statement

> The system should maintain information about books and library patrons. It must provide functionalities to add new books, register patrons, issue books to patrons, and accept returned books. The program should efficiently track the availability of books and the borrowing records of patrons using appropriate classes and objects.

## Class Design

- **`Book`** (`library_system/models.py`): Stores `book_id`, `title`, `author`, `total_copies`, and `available_copies`, exposing `is_available`, `borrowed_copies`, `issue_copy()`, `accept_return()`, and `add_copies()`.
- **`BorrowRecord`** (`library_system/models.py`): Represents a single loan transaction (`record_id`, `book_id`, `patron_id`, `issued_at`, `due_date`, `returned_at`) with `is_returned`, `is_overdue()`, and `mark_returned()`.
- **`Patron`** (`library_system/models.py`): Stores `patron_id`, `name`, `email`, an $O(1)$ `active_loans` dictionary keyed by `book_id`, and a chronological `borrowing_history` list.
- **`Library`** (`library_system/library.py`): Coordinates books (`dict[str, Book]`), patrons (`dict[str, Patron]`), and borrowing records (`list[BorrowRecord]`) with $O(1)$ lookups for `add_book`, `register_patron`, `issue_book`, `return_book`, `check_availability`, and `get_patron_records`, plus `search_books` and listing helpers.
- **Custom Exceptions** (`library_system/exceptions.py`): `LibraryError`, `DuplicateEntryError`, `BookNotFoundError`, `PatronNotFoundError`, `BookUnavailableError`, `AlreadyBorrowedError`, and `LoanNotFoundError`.

## Project Structure

```text
library-management-system/
├── library_system/
│   ├── __init__.py
│   ├── exceptions.py
│   ├── library.py
│   └── models.py
├── tests/
│   └── test_library.py
├── main.py
├── .gitignore
└── README.md
```

## Running the Program

### Interactive CLI
```bash
python main.py
```

### Non-Interactive Demo
```bash
python main.py --demo
```

## Running Unit Tests
```bash
python -m unittest discover -s tests -v
```
