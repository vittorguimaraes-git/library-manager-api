class User:
    """Representa um usuário cadastrado na biblioteca."""

    def __init__(self, name: str, email: str):
        self._id = None
        self._user = name
        self._email = email

    @property
    def user(self):
        return self._user

    @property
    def email(self):
        return self._email

    @property
    def id(self):
        return self._id

    @id.setter
    def id(self, value):
        self._id = value



class Book:
    """Representa um livro no acervo da biblioteca."""

    def __init__(
        self, title: str, author: str, publication_year: int, is_available: bool
    ):
        self._id = None
        self._title = title
        self._author = author
        self._publication_year = publication_year
        self._is_available = is_available

    @property
    def id(self):
        return self._id

    @property
    def title(self):
        return self._title

    @property
    def author(self):
        return self._author

    @property
    def publication_year(self):
        return self._publication_year

    @property
    def is_available(self):
        return self._is_available

    @id.setter
    def id(self, value: int):
        self._id = value

    @is_available.setter
    def is_available(self, value: bool):
        self._is_available = value


class Loan:
    """Representa o empréstimo de um livro para um usuário."""

    def __init__(
        self, user_id: int, book_id: int, borrowed_at, returned_at: str | None = None
    ):
        self._id = None
        self._user_id = user_id
        self._book_id = book_id
        self._borrowed_at = borrowed_at
        self._returned_at = returned_at

    @property
    def id(self):
        return self._id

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
