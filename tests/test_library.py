"""Unit tests for the Library Management System (Advanced Python Assignment 01)."""

from contextlib import redirect_stdout
import io
import unittest

from library_system import Book, Library, Patron


class TestLibraryAssignment(unittest.TestCase):
    def setUp(self) -> None:
        self.library = Library()
        with redirect_stdout(io.StringIO()):
            self.library.add_book("Python Basics", "John Smith")
            self.library.add_book("Data Structures", "Alice Brown")
            self.library.register_patron("Rahul")
            self.library.register_patron("Priya")

    def test_initial_book_and_patron_state(self) -> None:
        self.assertEqual(len(self.library.books), 2)
        self.assertEqual(len(self.library.patrons), 2)
        self.assertIsInstance(self.library.books[0], Book)
        self.assertIsInstance(self.library.patrons[0], Patron)
        self.assertTrue(self.library.books[0].available)
        self.assertEqual(self.library.patrons[0].borrowed_books, [])

    def test_borrow_and_return_book(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.library.borrow_book("Rahul", "Python Basics")
        self.assertIn("Rahul borrowed 'Python Basics'.", buf.getvalue())

        book = self.library.books[0]
        rahul = self.library.patrons[0]
        self.assertFalse(book.available)
        self.assertEqual(rahul.borrowed_books, [book])

        buf = io.StringIO()
        with redirect_stdout(buf):
            self.library.return_book("Rahul", "Python Basics")
        self.assertIn("Rahul returned 'Python Basics'.", buf.getvalue())
        self.assertTrue(book.available)
        self.assertEqual(rahul.borrowed_books, [])

    def test_borrow_unavailable_book_prints_message(self) -> None:
        with redirect_stdout(io.StringIO()):
            self.library.borrow_book("Rahul", "Python Basics")

        buf = io.StringIO()
        with redirect_stdout(buf):
            self.library.borrow_book("Priya", "Python Basics")
        self.assertIn("Book is already borrowed.", buf.getvalue())

    def test_borrow_not_found_prints_message(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.library.borrow_book("Unknown", "Python Basics")
        self.assertIn("Patron or book not found.", buf.getvalue())

        buf = io.StringIO()
        with redirect_stdout(buf):
            self.library.borrow_book("Rahul", "Unknown Book")
        self.assertIn("Patron or book not found.", buf.getvalue())

    def test_return_book_error_messages(self) -> None:
        buf = io.StringIO()
        with redirect_stdout(buf):
            self.library.return_book("Rahul", "Python Basics")
        self.assertIn("Book not borrowed by this patron.", buf.getvalue())

        buf = io.StringIO()
        with redirect_stdout(buf):
            self.library.return_book("Unknown", "Python Basics")
        self.assertIn("Patron not found.", buf.getvalue())

    def test_display_methods(self) -> None:
        with redirect_stdout(io.StringIO()):
            self.library.borrow_book("Rahul", "Python Basics")

        buf = io.StringIO()
        with redirect_stdout(buf):
            self.library.show_books()
            self.library.show_patrons()
        output = buf.getvalue()
        self.assertIn("Title: Python Basics, Author: John Smith, Status: Borrowed", output)
        self.assertIn("Title: Data Structures, Author: Alice Brown, Status: Available", output)
        self.assertIn("Patron: Rahul", output)
        self.assertIn("- Python Basics", output)
        self.assertIn("Patron: Priya", output)
        self.assertIn("No books borrowed.", output)


if __name__ == "__main__":
    unittest.main()
