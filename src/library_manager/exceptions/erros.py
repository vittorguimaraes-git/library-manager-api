"""Exceções específicas do projeto."""


class ErroGerenciadorBiblioteca(Exception):
    """Classe base das exceções lançadas pelo gerenciador da biblioteca."""


class UsuarioInvalido(ErroGerenciadorBiblioteca):
    """Indica dados de usuário inválidos."""

class UsuarioJaCadastrado(ErroGerenciadorBiblioteca):
    """Indica que já existe um usuário cadastrado com o e-mail."""
    pass

class EmailInvalido(UsuarioInvalido):
    """Indica um endereço de e-mail inválido."""


class NomeInvalido(UsuarioInvalido):
    """Indica um nome inválido."""


class UsuarioNaoEncontrado(ErroGerenciadorBiblioteca):
    """Indica que o usuário informado não foi encontrado."""


class LivroInvalido(ErroGerenciadorBiblioteca):
    """Indica dados de livro inválidos."""


class AnoInvalido(LivroInvalido):
    """Indica um ano de publicação inválido."""


class LivroNaoEncontrado(ErroGerenciadorBiblioteca):
    """Indica que o livro informado não foi encontrado."""


class LivroJaEmprestado(ErroGerenciadorBiblioteca):
    """Indica que o livro já possui um empréstimo ativo."""


class EmprestimoInvalido(ErroGerenciadorBiblioteca):
    """Indica dados de empréstimo inválidos."""


class EmprestimoNaoEncontrado(EmprestimoInvalido):
    """Indica que não há empréstimo ativo correspondente."""


class DataInvalida(EmprestimoInvalido):
    """Indica uma data inválida para empréstimo ou devolução."""


class IdInvalido(ErroGerenciadorBiblioteca):
    """Indica um identificador inválido."""


class TabelaInvalida(ErroGerenciadorBiblioteca):
    """Indica que o nome da tabela não é permitido."""
