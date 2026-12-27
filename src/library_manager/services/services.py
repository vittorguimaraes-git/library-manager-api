from datetime import date

from email_validator import EmailNotValidError, validate_email

from library_manager.database.db import Database
from library_manager.exceptions import (AnoInvalido, DataInvalida,
                                        EmailInvalido, EmprestimoInvalido,
                                        EmprestimoNaoEncontrado, IdInvalido,
                                        LivroInvalido, LivroJaEmprestado,
                                        LivroNaoEncontrado, NomeInvalido,
                                        TabelaInvalida, UsuarioInvalido,
                                        UsuarioNaoEncontrado)
from library_manager.models.models import Emprestimo, Livro, Usuario
from library_manager.utils.utils import processar_data, validar_nome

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
        Retorna True em sucesso e lança uma exceção específica se os dados
        forem inválidos.
        """

        if not isinstance(nome, str) or not isinstance(email, str):
            raise UsuarioInvalido("Nome e e-mail devem ser strings.")

        if not nome.strip() or not email.strip():
            raise UsuarioInvalido("Preencha todos os campos.")

        if len(nome.strip()) < 5:
            raise NomeInvalido("O nome deve ter pelo menos 5 caracteres.")

        try:
            validate_email(email, check_deliverability=False)
        except EmailNotValidError as erro:
            raise EmailInvalido("O e-mail informado é inválido.") from erro

        if not validar_nome(nome):
            raise NomeInvalido("O nome contém caracteres inválidos.")

        self.database.inserir_usuario(nome, email)

        return True

    def cadastrar_livro(self, titulo: object, autor: object, ano: object) -> bool:
        """Cadastra livro com título e autor não vazios e ano inteiro positivo.

        Retorna True em sucesso e lança uma exceção específica se os dados
        forem inválidos.
        """

        if not isinstance(titulo, str) or not isinstance(autor, str):
            raise LivroInvalido("Título e autor devem ser strings.")

        if not isinstance(ano, int) or isinstance(ano, bool):
            raise AnoInvalido("O ano deve ser um número inteiro.")

        if not autor.strip() or not titulo.strip():
            raise LivroInvalido("Preencha todos os campos.")

        if ano <= 0:
            raise AnoInvalido("O ano deve ser maior que zero.")

        self.database.inserir_livro(titulo, autor, ano)

        return True

    def registrar_emprestimo(
        self, email_usuario: object, titulo_livro: object, data: object
    ) -> bool:
        """Registra empréstimo com e-mail, título e data não vazios.

        Os campos devem ser textos e a data deve estar no formato DD/MM/AAAA.
        Lança uma exceção específica se os dados forem inválidos, se usuário
        ou livro não existirem, ou se o livro já estiver emprestado.
        """
        if (
            not isinstance(email_usuario, str)
            or not isinstance(titulo_livro, str)
            or not isinstance(data, str)
        ):
            raise EmprestimoInvalido("E-mail, título e data devem ser textos.")

        if (
            not email_usuario.strip()
            or not titulo_livro.strip()
            or not data.strip()
        ):
            raise EmprestimoInvalido("Preencha todos os campos.")

        try:
            validate_email(email_usuario.strip(), check_deliverability=False)
        except EmailNotValidError as erro:
            raise EmailInvalido("O e-mail informado é inválido.") from erro

        data_processada = processar_data(data.strip())
        if data_processada is None:
            raise DataInvalida("Informe uma data válida no formato DD/MM/AAAA.")

        usuario = self.database.buscar_usuario(email_usuario.strip())
        if usuario is None:
            raise UsuarioNaoEncontrado("O usuário informado não foi encontrado.")

        livro = self.database.buscar_livro(titulo_livro.strip())
        if livro is None:
            raise LivroNaoEncontrado("O livro informado não foi encontrado.")

        if self.database.buscar_emprestimo_ativo(livro.id) is not None:
            raise LivroJaEmprestado("O livro já possui um empréstimo ativo.")

        self.database.inserir_emprestimo(
            usuario.id, livro.id, data_processada.isoformat()
        )

        return True

    def registrar_devolucao(
        self, id_livro: object, data_devolucao: object
    ) -> bool:
        """Registra a devolução do empréstimo ativo do livro informado.

        O ID deve ser um inteiro positivo (booleanos não são aceitos) e a data
        deve ser um texto válido no formato DD/MM/AAAA, não anterior à data do
        empréstimo. Lança uma exceção específica se os dados forem inválidos
        ou não houver empréstimo ativo.
        """

        if not isinstance(id_livro, int) or isinstance(id_livro, bool):
            raise IdInvalido("ID deve ser um inteiro.")

        if id_livro <= 0:
            raise IdInvalido("O ID deve ser maior que zero.")

        if not isinstance(data_devolucao, str) or not data_devolucao.strip():
            raise DataInvalida("Informe a data da devolução.")
        data_processada = processar_data(data_devolucao.strip())

        if data_processada is None:
            raise DataInvalida("Informe uma data válida no formato DD/MM/AAAA.")

        data_emprestimo = self.database.buscar_emprestimo_ativo(id_livro)

        if data_emprestimo is None:
            raise EmprestimoNaoEncontrado(
                "Não há empréstimo ativo para esse livro."
            )

        data_emprestimo_processada = date.fromisoformat(
            data_emprestimo.emprestado_em
        )
        if data_processada < data_emprestimo_processada:
            raise DataInvalida(
                "A devolução não pode ser anterior à data do empréstimo."
            )

        if not self.database.retirar_emprestimo(
            data_emprestimo.id, data_processada.isoformat()
        ):
            raise EmprestimoNaoEncontrado(
                "Não há empréstimo ativo para esse livro."
            )
        return True

    def buscar_usuario(self, email: object):
        if not isinstance(email, str) or not email.strip():
            raise EmailInvalido("Informe um endereço de e-mail válido.")

        try:
            validate_email(email.strip(), check_deliverability=False)
        except EmailNotValidError as erro:
            raise EmailInvalido("O e-mail informado é inválido.") from erro
        return self.database.buscar_usuario(email)

    def buscar_livro(self, titulo: object):
        if not isinstance(titulo, str) or not titulo.strip():
            raise LivroInvalido("Informe um título válido.")
        return self.database.buscar_livro(titulo.strip())

    def buscar_emprestimo_ativo(self, id_livro: object):
        if (
            isinstance(id_livro, bool)
            or not isinstance(id_livro, int)
            or id_livro <= 0
        ):
            raise IdInvalido("O ID do livro deve ser um inteiro positivo.")
        return self.database.buscar_emprestimo_ativo(id_livro)

    def buscar(
        self, tabela: object
    ) -> list[Usuario] | list[Livro] | list[Emprestimo]:
        if not isinstance(tabela, str):
            raise TabelaInvalida("O nome da tabela deve ser um texto.")

        tabela = tabela.strip().lower()
        if tabela not in {"livros", "emprestimos", "usuarios"}:
            raise TabelaInvalida(f"A tabela '{tabela}' não é permitida.")

        registros = self.database.buscar(tabela)
        if registros is False:
            raise TabelaInvalida(f"A tabela '{tabela}' não é permitida.")
        return registros








