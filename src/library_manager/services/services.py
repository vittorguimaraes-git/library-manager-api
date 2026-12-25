from datetime import date

from email_validator import validate_email

from library_manager.database.db import Database
from library_manager.utils.utils import processar_data, validar_nome, mostrar_tabela

"""
Aplicação das regras de negócios da aplicação
"""


class Services:
    """Regras de negócio"""

    def __init__(self, database: Database | None = None):
        """Inicializa serviços com banco fornecido ou uma instância padrão."""
        self.database = database if database is not None else Database()

    def criar_banco(self) -> bool:
        """Cria as tabelas necessárias no banco e retorna True."""
        self.database.criar_tabelas()
        return True

    def cadastrar_usuario(self, nome: object, email: object) -> bool:
        """Cadastra usuário se nome e e-mail forem textos válidos.

        O nome não pode estar vazio, deve ter ao menos cinco caracteres e não
        pode conter números ou caracteres especiais. O e-mail deve ser válido.
        Retorna False quando alguma validação falha; caso contrário, persiste
        o usuário e retorna True.
        """
        try:
            if not isinstance(nome, str) or not isinstance(email, str):
                raise TypeError

            if not nome.strip() or not email.strip():
                raise ValueError

            elif len(nome) < 5:
                raise ValueError

            if not validate_email(email, check_deliverability=False):
                raise ValueError

            if not validar_nome(nome):
                raise ValueError

        except ValueError, TypeError:
            return False

        self.database.inserir_usuario(nome, email)

        return True

    def cadastrar_livro(self, titulo: object, autor: object, ano: object) -> bool:
        """Cadastra livro com título e autor não vazios e ano inteiro positivo.

        Retorna False quando algum campo tem tipo inválido, está vazio ou o ano
        não é positivo; caso contrário, persiste o livro e retorna True.
        """
        try:
            if not isinstance(titulo, str) or not isinstance(autor, str):
                raise TypeError

            if not isinstance(ano, int) or isinstance(ano, bool):
                raise TypeError

            if not autor.strip() or not titulo.strip() or not ano:
                raise ValueError
            if ano <= 0:
                raise ValueError
        except ValueError, TypeError:
            return False

        self.database.inserir_livro(titulo, autor, ano)

        return True

    def registrar_emprestimo(
        self, email_usuario: object, titulo_livro: object, data: object
    ) -> bool:
        """Registra empréstimo com e-mail, título e data não vazios.

        Os campos devem ser textos e a data deve estar no formato DD/MM/AAAA.
        A camada de banco também valida se usuário e livro existem e se o livro
        não possui empréstimo ativo. Retorna True em sucesso e False se uma
        validação impedir o empréstimo.
        """
        try:
            if (
                not isinstance(email_usuario, str)
                or not isinstance(titulo_livro, str)
                or not isinstance(data, str)
            ):
                raise TypeError

            if (
                not email_usuario.strip()
                or not titulo_livro.strip()
                or not data.strip()
            ):
                raise ValueError

            if processar_data(data.strip()) is None:
                raise ValueError

        except ValueError, TypeError:
            return False

        return self.database.inserir_emprestimo(email_usuario, titulo_livro, data)

    def registrar_devolucao(
        self, id_livro: object, data_devolucao: object
    ) -> bool:
        """Registra a devolução do empréstimo ativo do livro informado.

        O ID deve ser um inteiro positivo (booleanos não são aceitos) e a data
        deve ser um texto válido no formato DD/MM/AAAA, não anterior à data do
        empréstimo. Retorna False se os dados forem inválidos ou não houver
        empréstimo ativo; caso contrário, retorna o resultado da persistência.
        """
        try:
            if not isinstance(id_livro, int) or isinstance(id_livro, bool):
                raise TypeError

            if not isinstance(data_devolucao, str):
                raise TypeError

            if not id_livro or not data_devolucao:
                raise ValueError

            if id_livro <= 0:
                raise ValueError

            data_processada = processar_data(data_devolucao.strip())

            if data_processada is None:
                raise ValueError

            data_emprestimo = self.database.buscar_emprestimo_ativo(id_livro)

            if data_emprestimo is None:
                raise ValueError

            data_emprestimo_processada = date.fromisoformat(
                data_emprestimo.emprestado_em
            )
            if data_processada < data_emprestimo_processada:
                raise ValueError

        except ValueError, TypeError:
            return False
        return self.database.retirar_emprestimo(id_livro, data_devolucao)

    def buscar_usuario(self, email: object):
        try:
            if not isinstance(email, str):
                raise ValueError

            if not validate_email(email.strip(), check_deliverability=False):
                raise ValueError

        except ValueError:
            return False
        return self.database.buscar_usuario(email)

    def buscar_livro(self, titulo: object):
        try:
            if not isinstance(titulo, str):
                raise ValueError
        except ValueError:
            return False
        return self.database.buscar_livro(titulo.strip())

    def buscar_emprestimo_ativo(self, id_livro: object):
        try:
            if isinstance(id_livro, bool):
                raise TypeError
            if not isinstance(id_livro, int):
                raise ValueError
            if id_livro <= 0:
                raise ValueError
        except (ValueError, TypeError):
            return False
        return self.database.buscar_emprestimo_ativo(id_livro)

    def buscar(self, tabela: object):
        try:
            if not isinstance(tabela, str):
                raise ValueError('Tabela precisa ser uma string.')
            if tabela not in ["livros", "emprestimos", "usuarios"]:
                raise ValueError(f"Não existe a tabela '{tabela}'.")
        except ValueError as e:
            print(f"Erro: {e}")
            return False

        return mostrar_tabela(self.database, tabela.strip().lower())








