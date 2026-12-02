"""Unit tests for the Library Management System."""

from datetime import datetime, timedelta
import unittest

from library_system import (
    AlreadyBorrowedError,
    BookNotFoundError,
    BookUnavailableError,
    DuplicateEntryError,
    Library,
    LoanNotFoundError,
    PatronNotFoundError,
)


class TestLibraryManagementSystem(unittest.TestCase):
    def setUp(self) -> None:
        self.library = Library("Test Library")
        self.library.add_book("B1", "Clean Code", "Robert C. Martin", copies=2)
        self.library.add_book("B2", "Refactoring", "Martin Fowler", copies=1)
        self.library.register_patron("P1", "Alice", "alice@example.com")
        self.library.register_patron("P2", "Bob", "bob@example.com")

    def test_add_book_and_duplicate_rejected(self) -> None:
        book = self.library.get_book("B1")
        self.assertEqual(book.title, "Clean Code")
        self.assertEqual(book.total_copies, 2)
        self.assertEqual(book.available_copies, 2)
        self.assertTrue(book.is_available)

        with self.assertRaises(DuplicateEntryError):
            self.library.add_book("B1", "Duplicate", "Someone", copies=1)

    def test_add_book_copies(self) -> None:
        book = self.library.add_book_copies("B2", 2)
        self.assertEqual(book.total_copies, 3)
        self.assertEqual(book.available_copies, 3)

    def test_register_patron_and_duplicate_rejected(self) -> None:
        patron = self.library.get_patron("P1")
        self.assertEqual(patron.name, "Alice")
        self.assertEqual(patron.active_loan_count, 0)

        with self.assertRaises(DuplicateEntryError):
            self.library.register_patron("P1", "Alice Clone")

    def test_issue_and_return_updates_availability_and_records(self) -> None:
        issue_time = datetime(2026, 1, 1, 10, 0)
        record = self.library.issue_book("P1", "B1", loan_days=7, issued_at=issue_time)

        self.assertEqual(self.library.check_availability("B1"), 1)
        self.assertEqual(self.library.get_book("B1").borrowed_copies, 1)
        self.assertFalse(record.is_returned)
        self.assertEqual(record.due_date, issue_time + timedelta(days=7))
        self.assertTrue(self.library.get_patron("P1").has_borrowed("B1"))

        active_records = self.library.get_patron_records("P1", active_only=True)
        self.assertEqual(len(active_records), 1)
        self.assertEqual(active_records[0].record_id, record.record_id)

        return_time = datetime(2026, 1, 5, 15, 30)
        returned = self.library.return_book("P1", "B1", returned_at=return_time)
        self.assertTrue(returned.is_returned)
        self.assertEqual(returned.returned_at, return_time)
        self.assertFalse(returned.is_overdue())
        self.assertEqual(self.library.check_availability("B1"), 2)
        self.assertFalse(self.library.get_patron("P1").has_borrowed("B1"))
        self.assertEqual(self.library.get_patron_records("P1", active_only=True), [])
        self.assertEqual(len(self.library.get_patron_records("P1", active_only=False)), 1)

    def test_patron_can_reborrow_after_returning(self) -> None:
        self.library.issue_book("P1", "B2")
        self.library.return_book("P1", "B2")
        second_record = self.library.issue_book("P1", "B2")

        self.assertFalse(second_record.is_returned)
        self.assertEqual(len(self.library.get_patron_records("P1")), 2)
        self.assertEqual(len(self.library.get_patron_records("P1", active_only=True)), 1)

    def test_issue_unavailable_book_raises(self) -> None:
        self.library.issue_book("P1", "B2")
        self.assertEqual(self.library.check_availability("B2"), 0)
        self.assertNotIn(self.library.get_book("B2"), self.library.list_available_books())

        with self.assertRaises(BookUnavailableError):
            self.library.issue_book("P2", "B2")

    def test_issue_same_book_twice_to_same_patron_raises(self) -> None:
        self.library.issue_book("P1", "B1")
        with self.assertRaises(AlreadyBorrowedError):
            self.library.issue_book("P1", "B1")

    def test_return_without_active_loan_raises(self) -> None:
        with self.assertRaises(LoanNotFoundError):
            self.library.return_book("P1", "B1")

    def test_unknown_book_or_patron_raises(self) -> None:
        with self.assertRaises(PatronNotFoundError):
            self.library.issue_book("P999", "B1")
        with self.assertRaises(BookNotFoundError):
            self.library.issue_book("P1", "B999")

    def test_overdue_detection_and_search(self) -> None:
        issue_time = datetime(2026, 1, 1, 9, 0)
        record = self.library.issue_book("P1", "B1", loan_days=5, issued_at=issue_time)
        self.assertFalse(record.is_overdue(as_of=datetime(2026, 1, 6, 9, 0)))
        self.assertTrue(record.is_overdue(as_of=datetime(2026, 1, 6, 9, 1)))

        matches = self.library.search_books("fowler")
        self.assertEqual([b.book_id for b in matches], ["B2"])

    def test_validation_errors(self) -> None:
        with self.assertRaises(ValueError):
            self.library.add_book("", "No ID", "Author")
        with self.assertRaises(ValueError):
            self.library.add_book("B3", "Zero Copies", "Author", copies=0)
        with self.assertRaises(ValueError):
            self.library.register_patron("P3", "   ")


if __name__ == "__main__":
    unittest.main()
