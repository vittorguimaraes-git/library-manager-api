class User:
    """Representa um usuário cadastrado na biblioteca."""

    def __init__(self, id_user: int, user: str, email: str):
        self._id_user = id_user
        self._user = user
        self._email = email

    @property
    def id(self):
        return self._id_user

    @property
    def user(self):
        return self._user

    @property
    def email(self):
        return self._email


class Book:
    """Representa um livro no acervo da biblioteca."""

    def __init__(
        self, id_book: int, title: str, author: str, publication_year: int
    ):
        self._id_book = id_book
        self._title = title
        self._author = author
        self._publication_year = publication_year

    @property
    def id(self):
        return self._id_book

    @property
    def title(self):
        return self._title

    @property
    def author(self):
        return self._author

    @property
    def publication_year(self):
        return self._publication_year


class Loan:
    """Representa o empréstimo de um livro para um usuário."""

    def __init__(
        self, id_loan: int, user_id: int, book_id: int, borrowed_at: str, returned_at: str | None = None
    ):
        self._id = id_loan
        self._user_id = user_id
        self._book_id = book_id
        self._borrowed_at = borrowed_at
        self._returned_at = returned_at

    @property
    def user_id(self):
        return self._user_id

    @property
    def book_id(self):
        return self._book_id

    @property
    def borrowed_at(self):
        return self._borrowed_at

    @property
    def returned_at(self):
        return self._returned_at

    @property
    def id(self):
        return self._id