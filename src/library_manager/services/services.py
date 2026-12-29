from datetime import date
from sqlite3 import IntegrityError

from email_validator import EmailNotValidError, validate_email

from library_manager.database.db import Database
from library_manager.exceptions import (
    AnoInvalido,
    DataInvalida,
    EmailInvalido,
    EmprestimoInvalido,
    EmprestimoNaoEncontrado,
    IdInvalido,
    LivroInvalido,
    LivroJaEmprestado,
    LivroNaoEncontrado,
    NomeInvalido,
    TabelaInvalida,
    UsuarioInvalido,
    UsuarioJaCadastrado,
    UsuarioNaoEncontrado,
)
from library_manager.models.models import Emprestimo, Livro, Usuario
from library_manager.utils.utils import processar_data, validar_nome, normalizar_email


MAX_ID = 2**63 - 1 # Maior inteiro que o SQLite consegue ler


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

        O nome deve ter ao menos dois caracteres e conter apenas letras,
        espaços, pontos, hífens e apóstrofos. O e-mail deve ser válido e único;
        ele é salvo em minúsculas e sem espaços externos. Retorna True em
        sucesso e lança uma exceção específica se os dados forem inválidos ou
        se o e-mail já estiver cadastrado.
        """

        if not isinstance(nome, str) or not isinstance(email, str):
            raise UsuarioInvalido("Nome e e-mail devem ser strings.")

        if not nome.strip() or not email.strip():
            raise UsuarioInvalido("Preencha todos os campos.")

        if len(nome.strip()) < 2:
            raise NomeInvalido("O nome deve ter pelo menos 2 caracteres.")

        email_normalizado = normalizar_email(email)


        try:
            validate_email(email_normalizado, check_deliverability=False)
        except EmailNotValidError as erro:
            raise EmailInvalido("O e-mail informado é inválido.") from erro

        if not validar_nome(nome):
            raise NomeInvalido("O nome contém caracteres inválidos.")


        try:
            self.database.inserir_usuario(nome, email_normalizado)
        except IntegrityError as erro:
            raise UsuarioJaCadastrado(
                "Já existe um usuário cadastrado com esse e-mail."
            ) from erro
        return True

    def cadastrar_livro(self, titulo: object, autor: object, ano: object) -> bool:
        """Cadastra livro com título e autor não vazios e ano inteiro positivo.

        O ano não pode ser maior que o ano atual. Retorna True em sucesso e
        lança uma exceção específica se os dados forem inválidos.
        """

        if not isinstance(titulo, str) or not isinstance(autor, str):
            raise LivroInvalido("Título e autor devem ser strings.")

        if not isinstance(ano, int) or isinstance(ano, bool):
            raise AnoInvalido("O ano deve ser um número inteiro.")

        if ano > date.today().year:
            raise AnoInvalido("O ano não pode ser maior que o ano atual.")

        if not autor.strip() or not titulo.strip():
            raise LivroInvalido("Preencha todos os campos.")

        if ano <= 0:
            raise AnoInvalido("O ano deve ser maior que zero.")

        self.database.inserir_livro(titulo, autor, ano)

        return True

    def registrar_emprestimo(
        self, email_usuario: object, id_livro: object, data: object
    ) -> bool:
        """Registra um empréstimo usando o e-mail e o ID do exemplar.

        O e-mail é normalizado antes da busca. O ID deve ser um inteiro positivo
        até MAX_ID, e a data deve estar no formato DD/MM/AAAA e não ser futura.
        Retorna True em caso de sucesso e lança uma exceção específica se os
        dados forem inválidos, se o usuário ou exemplar não existirem, ou se o
        exemplar já estiver emprestado.
        """
        if (
                not isinstance(email_usuario, str)
                or not isinstance(id_livro, int)
                or not isinstance(data, str)
        ):
            raise EmprestimoInvalido(
                "E-mail e data devem ser textos e ID deve ser um inteiro."
            )
        if id_livro > MAX_ID:
            raise IdInvalido("ID inválido")

        if (
                isinstance(id_livro, bool)
                or id_livro <= 0
        ):
            raise IdInvalido("ID deve ser um número inteiro.")

        if (
                not email_usuario
                or not id_livro
                or not data
        ):
            raise EmprestimoInvalido("Preencha todos os campos.")

        email_normalizado = normalizar_email(email_usuario)

        try:
            validate_email(email_normalizado, check_deliverability=False)
        except EmailNotValidError as erro:
            raise EmailInvalido("O e-mail informado é inválido.") from erro

        data_processada = processar_data(data)

        if data_processada is None:
            raise DataInvalida("Informe uma data válida no formato DD/MM/AAAA.")

        if data_processada > date.today():
            raise DataInvalida("A data de empréstimo não pode ser maior que a data atual.")

        usuario = self.database.buscar_usuario(email_normalizado)

        if usuario is None:
            raise UsuarioNaoEncontrado("O usuário informado não foi encontrado.")

        livro = self.database.buscar_livro_por_id(id_livro)

        if not livro:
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

        O ID deve ser um inteiro positivo até MAX_ID (booleanos não são aceitos)
        e a data deve ser um texto válido no formato DD/MM/AAAA, não futura nem
        anterior à data do empréstimo. Retorna True em caso de sucesso e lança
        uma exceção específica se os dados forem inválidos ou não houver
        empréstimo ativo.
        """

        if not isinstance(id_livro, int) or isinstance(id_livro, bool):
            raise IdInvalido("ID deve ser um inteiro.")

        if id_livro > MAX_ID:
            raise IdInvalido("ID inválido")

        if id_livro <= 0:
            raise IdInvalido("O ID deve ser maior que zero.")

        if not isinstance(data_devolucao, str) or not data_devolucao.strip():
            raise DataInvalida("Informe a data da devolução.")
        data_processada = processar_data(data_devolucao.strip())

        if data_processada is None:
            raise DataInvalida("Informe uma data válida no formato DD/MM/AAAA.")

        if data_processada > date.today():
            raise DataInvalida("A data de devolução é maior que a data atual.")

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
        """Busca usuário pelo e-mail, ignorando maiúsculas e espaços externos.

        Retorna None se não houver usuário com o e-mail e lança EmailInvalido
        se o valor não for um e-mail válido.
        """
        if not isinstance(email, str) or not email:
            raise EmailInvalido("Informe um endereço de e-mail válido.")

        email_normalizado = normalizar_email(email)

        try:
            validate_email(email_normalizado, check_deliverability=False)
        except EmailNotValidError as erro:
            raise EmailInvalido("O e-mail informado é inválido.") from erro
        return self.database.buscar_usuario(email_normalizado)

    def buscar_livro(self, titulo: object) -> list[Livro]:
        """Busca todos os exemplares com o título, sem diferenciar maiúsculas.

        Retorna lista vazia se nenhum for encontrado e lança LivroInvalido se o
        título não for um texto ou estiver vazio.
        """
        if not isinstance(titulo, str) or not titulo.strip():
            raise LivroInvalido("Informe um título válido.")
        return self.database.buscar_livro(titulo.strip())

    def buscar_emprestimo_ativo(self, id_livro: object):
        """Busca o empréstimo ainda não devolvido do livro informado.

        Retorna None se não houver empréstimo ativo e lança IdInvalido se o ID
        não for um inteiro positivo até MAX_ID (booleanos não são aceitos).
        """
        if (
            isinstance(id_livro, bool)
            or not isinstance(id_livro, int)
            or id_livro <= 0
        ):
            raise IdInvalido("O ID do livro deve ser um inteiro positivo.")

        if id_livro > MAX_ID:
            raise IdInvalido("ID inválido")
        return self.database.buscar_emprestimo_ativo(id_livro)

    def buscar(
        self, tabela: object
    ) -> list[Usuario] | list[Livro] | list[Emprestimo]:
        """Retorna todos os registros da tabela como models.

        Aceita "usuarios", "livros" ou "emprestimos", ignorando maiúsculas e
        espaços externos. Lança TabelaInvalida para qualquer outro valor.
        """
        if not isinstance(tabela, str):
            raise TabelaInvalida("O nome da tabela deve ser um texto.")

        tabela = tabela.strip().lower()
        if tabela not in {"livros", "emprestimos", "usuarios"}:
            raise TabelaInvalida(f"A tabela '{tabela}' não é permitida.")

        registros = self.database.buscar(tabela)
        if registros is False:
            raise TabelaInvalida(f"A tabela '{tabela}' não é permitida.")
        return registros








