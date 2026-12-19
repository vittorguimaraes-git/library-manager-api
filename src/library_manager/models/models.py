class User:
    """Representa um usuário cadastrado na biblioteca."""

    def __init__(self, id_user: int, user: str, email: str):
        """Inicializa usuário com seu identificador, nome e e-mail."""
        self._id_user = id_user
        self._user = user
        self._email = email

    @property
    def id(self):
        """Retorna o identificador do usuário."""
        return self._id_user

    @property
    def user(self):
        """Retorna o nome do usuário."""
        return self._user

    @property
    def email(self):
        """Retorna o e-mail do usuário."""
        return self._email


class Book:
    """Representa um livro no acervo da biblioteca."""

    def __init__(self, id_book: int, title: str, author: str, publication_year: int):
        """Inicializa livro com identificador, título, autor e ano."""
        self._id_book = id_book
        self._title = title
        self._author = author
        self._publication_year = publication_year

    @property
    def id(self):
        """Retorna o identificador do livro."""
        return self._id_book

    @property
    def title(self):
        """Retorna o título do livro."""
        return self._title

    @property
    def author(self):
        """Retorna o autor do livro."""
        return self._author

    @property
    def publication_year(self):
        """Retorna o ano de publicação do livro."""
        return self._publication_year


class Loan:
    """Representa o empréstimo de um livro para um usuário."""

    def __init__(
        self,
        id_loan: int,
        user_id: int,
        book_id: int,
        borrowed_at: str,
        returned_at: str | None = None,
    ):
        """Inicializa empréstimo com dados do usuário, livro e datas."""
        self._id = id_loan
        self._user_id = user_id
        self._book_id = book_id
        self._borrowed_at = borrowed_at
        self._returned_at = returned_at

    @property
    def user_id(self):
        """Retorna o identificador do usuário associado."""
        return self._user_id

    @property
    def book_id(self):
        """Retorna o identificador do livro associado."""
        return self._book_id

    @property
    def borrowed_at(self):
        """Retorna a data em que o livro foi emprestado."""
        return self._borrowed_at

    @property
    def returned_at(self):
        """Retorna a data de devolução ou None se ainda estiver ativo."""
        return self._returned_at

    @property
    def id(self):
        """Retorna o identificador do empréstimo."""
        return self._id
