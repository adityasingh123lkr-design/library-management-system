# Library Management System — Advanced Python Assignment 01

An Object-Oriented Programming (OOP) Library Management System in Python built according to the **Advanced Python Assignment 01** specification.

## Problem Statement

> Design and implement a Library Management System using Object-Oriented Programming (OOP) concepts in Python. The system should maintain information about books and library patrons. It must provide functionalities to add new books, register patrons, issue books to patrons, and accept returned books. The program should efficiently track the availability of books and the borrowing records of patrons using appropriate classes and objects.

## OOP Class Design

- **`Book`** (`library_system/models.py`):
  - Attributes: `title: str`, `author: str`, `available: bool` (defaults to `True`)
  - Method: `display()` — prints title, author, and `"Available"` / `"Borrowed"` status
- **`Patron`** (`library_system/models.py`):
  - Attributes: `name: str`, `borrowed_books: list[Book]`
  - Method: `display()` — prints patron name and borrowed book titles
- **`Library`** (`library_system/library.py`):
  - Attributes: `books: list[Book]`, `patrons: list[Patron]`
  - Methods:
    - `add_book(title, author)`
    - `register_patron(name)`
    - `borrow_book(patron_name, book_title)`
    - `return_book(patron_name, book_title)`
    - `show_books()`
    - `show_patrons()`

## Project Structure

```text
library-management-system/
├── library_system/
│   ├── __init__.py
│   ├── library.py
│   └── models.py
├── tests/
│   └── test_library.py
├── main.py
├── .gitignore
└── README.md
```

## Running the Program

### Run the Assignment Driver Code
```bash
python main.py
```

### Run the Interactive Flowchart Menu
```bash
python main.py --interactive
```

## Running Unit Tests
```bash
python -m unittest discover -s tests -v
```
