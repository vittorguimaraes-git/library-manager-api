class Usuario:
    """Representa um usuário cadastrado na biblioteca."""

    def __init__(self, id_usuario: int, nome: str, email: str):
        """Inicializa usuário com seu identificador, nome e e-mail."""
        self._id_usuario = id_usuario
        self._nome = nome
        self._email = email

    @property
    def id(self):
        """Retorna o identificador do usuário."""
        return self._id_usuario

    @property
    def nome(self):
        """Retorna o nome do usuário."""
        return self._nome

    @property
    def email(self):
        """Retorna o e-mail do usuário."""
        return self._email


class Livro:
    """Representa um livro no acervo da biblioteca."""

    def __init__(
        self, id_livro: int, titulo: str, autor: str, ano_publicacao: int
    ):
        """Inicializa livro com identificador, título, autor e ano."""
        self._id_livro = id_livro
        self._titulo = titulo
        self._autor = autor
        self._ano_publicacao = ano_publicacao

    @property
    def id(self):
        """Retorna o identificador do livro."""
        return self._id_livro

    @property
    def titulo(self):
        """Retorna o título do livro."""
        return self._titulo

    @property
    def autor(self):
        """Retorna o autor do livro."""
        return self._autor

    @property
    def ano_publicacao(self):
        """Retorna o ano de publicação do livro."""
        return self._ano_publicacao


class Emprestimo:
    """Representa o empréstimo de um livro para um usuário."""

    def __init__(
        self,
        id_emprestimo: int,
        id_usuario: int,
        id_livro: int,
        emprestado_em: str,
        devolvido_em: str | None = None,
    ):
        """Inicializa empréstimo com dados do usuário, livro e datas."""
        self._id = id_emprestimo
        self._id_usuario = id_usuario
        self._id_livro = id_livro
        self._emprestado_em = emprestado_em
        self._devolvido_em = devolvido_em

    @property
    def id_usuario(self):
        """Retorna o identificador do usuário associado."""
        return self._id_usuario

    @property
    def id_livro(self):
        """Retorna o identificador do livro associado."""
        return self._id_livro

    @property
    def emprestado_em(self):
        """Retorna a data em que o livro foi emprestado."""
        return self._emprestado_em

    @property
    def devolvido_em(self):
        """Retorna a data de devolução ou None se ainda estiver ativo."""
        return self._devolvido_em

    @property
    def id(self):
        """Retorna o identificador do empréstimo."""
        return self._id
