class User:
    """Representa um usuário cadastrado na biblioteca."""

    def __init__(self, user: str, email: str):
        self._id =None
        self._user = user
        self._email = email

    @property
    def user(self):
        return self._user

    @property
    def email(self):
        return self._email


class Book:
    """Representa um livro no acervo da biblioteca."""

    def __init__(
        self, title: str, author: str, publication_year: int
    ):
        self._id = None
        self._title = title
        self._author = author
        self._publication_year = publication_year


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
        self, user_id: int, book_id: int, borrowed_at: str, returned_at: str | None = None
    ):
        self._id = None
        self._user_id = user_id
        self._book_id = book_id
        self._borrowed_at = borrowed_at
        self._returned_at = returned_at


    @property
    def borrowed_at(self):
        return self._borrowed_at

    @property
    def returned_at(self):
        return self._returned_at

    @property
    def id(self):
        return self._id

    @id.setter
    def id(self, value):
        self._id = value