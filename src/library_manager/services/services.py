from email_validator import validate_email
from library_manager import Book, User, Loan
from library_manager.utils.utils import validar_nome

"""
Aplicação das regras de negócios da aplicação
"""


class ServicesUser:
    """Regras de negócio do usuário"""

    @classmethod
    def criar_usuario(cls, nome, email):
        try:
            if not nome.strip() or not email.strip():
                raise ValueError

            elif len(nome) < 5:
                raise ValueError

            if not validate_email(email):
                raise ValueError

            if not validar_nome(nome):
                raise ValueError

        except ValueError:
            return None

        return User(nome,email)


class ServicesBook:
    ...


class ServicesLoan:
    ...
