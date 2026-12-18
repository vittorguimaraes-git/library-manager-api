from email_validator import validate_email
from warnings import warn
from library_manager.models.models import Book, User, Loan
from library_manager.utils.utils import validar_nome, processar_data
from library_manager.database.db import Database

# Trocar a criação de uma classe pelas classes de inserimento ao banco

"""
Aplicação das regras de negócios da aplicação
"""


class Services:
    """Regras de negócio"""
    DB = Database()

    @classmethod
    def criar_banco(cls):
        cls.DB.criar_tabelas()
        return True

    @classmethod
    def cadastrar_usuario(cls, nome, email):
        try:
            if not nome.strip() or not email.strip():
                warn('Preencha todos os campos.')
                raise ValueError

            elif len(nome) < 5:
                warn('O nome deve ter mais de 5 caracteres')
                raise ValueError

            if not validate_email(email):
                warn('O e-mail inserido é inválido')
                raise ValueError

            if not validar_nome(nome):
                raise ValueError

        except ValueError:
            return False

        cls.DB.inserir_usuario(nome, email)

        return True


    @classmethod
    def cadastrar_livro(cls, titulo: str, autor: str, ano: int):
        try:
            tipo_ano = isinstance(ano, int)

            if not autor.strip() or not titulo.strip() or not ano:
                warn('Preencha todos os campos.')
                raise ValueError
            if ano <= 0:
                warn('O ano deve ser maior que 0')
                raise ValueError
            if not tipo_ano:
                warn('O ano deve ser um tipo inteiro')
                raise TypeError
        except (ValueError, TypeError):
            return False

        cls.DB.inserir_livro(titulo, autor, ano)

        return True



    @classmethod
    def registrar_emprestimo(cls, email_usuario: str, titulo_livro: str, data: str):
        try:

            if not email_usuario.strip() or not titulo_livro.strip() or not data.strip():
                warn('Preencha todos os campos.')
                raise ValueError

            if processar_data(data.strip()) is None:
                warn('Data invalida')
                raise ValueError

        except ValueError:
            return False

        return cls.DB.inserir_emprestimo(email_usuario, titulo_livro, data)
