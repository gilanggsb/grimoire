"""Catalog operations for books."""


class Catalog:
    def __init__(self):
        self._books = {}

    def add(self, book_id, title, copies=1):
        if copies < 1:
            raise ValueError("copies must be positive")
        self._books[book_id] = {
            "title": title,
            "copies": copies,
            "available": copies,
        }

    def get(self, book_id):
        try:
            return dict(self._books[book_id])
        except KeyError:
            raise KeyError("unknown book")

    def reserve_copy(self, book_id):
        book = self._books[book_id]
        if book["available"] == 0:
            raise ValueError("book is unavailable")
        book["available"] -= 1

    def return_copy(self, book_id):
        book = self._books[book_id]
        if book["available"] == book["copies"]:
            raise ValueError("all copies are already returned")
        book["available"] += 1
