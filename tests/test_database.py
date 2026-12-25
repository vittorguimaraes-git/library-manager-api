import pytest

from library_manager.database.db import Database
from library_manager.models.models import Emprestimo, Livro, Usuario


@pytest.fixture
def banco_teste(tmp_path):
    """Cria banco SQLite temporário com as tabelas do projeto."""
    database = Database(tmp_path / "test.db")
    database.criar_tabelas()
    return database


class TestDatabase:
    @pytest.mark.parametrize(
        "tabela, esperado",
        [
            ("usuarios", [(1, "test da silva", "test@gmail.com")]),
            ("livros", [(1, "1984", "George Orwell", 1949)]),
            ("emprestimos", [(1, 1, 1, "2026-12-17", None)]),
        ],
    )
    def test_buscar_retorna_registros_da_tabela(self, banco_teste, tabela, esperado):
        """Retorna os registros inseridos na tabela solicitada."""
        banco_teste.inserir_usuario("test da silva", "test@gmail.com")
        banco_teste.inserir_livro("1984", "George Orwell", 1949)
        banco_teste.inserir_emprestimo("test@gmail.com", "1984", "17/12/2026")

        assert banco_teste.buscar(tabela) == esperado

    def test_buscar_retorna_false_se_a_tabela_nao_existir(self, banco_teste):
        """Retorna False para nome de tabela fora da lista permitida."""
        assert banco_teste.buscar("tabela_inexistente") is False

    def test_buscar_retorna_lista_vazia_se_a_tabela_nao_tiver_registros(
        self, banco_teste
    ):
        """Retorna lista vazia quando a tabela válida não contém registros."""
        assert banco_teste.buscar("usuarios") == []

    def test_buscar_livro_retorna_none_quando_nao_encontrado(self, banco_teste):
        """Retorna None quando não existe livro com o título pesquisado."""
        assert banco_teste.buscar_livro("livro inexistente") is None

    def test_buscar_livro_retorna_dados_do_livro_encontrado(self, banco_teste):
        """Retorna um objeto Livro com os dados persistidos."""
        banco_teste.inserir_livro("1984", "George Orwell", 1949)

        livro = banco_teste.buscar_livro("1984")

        assert isinstance(livro, Livro)
        assert livro.id == 1
        assert livro.titulo == "1984"
        assert livro.autor == "George Orwell"
        assert livro.ano_publicacao == 1949

    def test_inserir_livro_preserva_capitalizacao_original(self, banco_teste):
        titulo = "O Senhor dos Anéis"

        banco_teste.inserir_livro(titulo, "J. R. R. Tolkien", 1954)

        livro = banco_teste.buscar_livro(titulo)

        assert isinstance(livro, Livro)
        assert livro.titulo == titulo

    def test_buscar_livro_ignora_capitalizacao_inclusive_com_acentos(
        self, banco_teste
    ):
        banco_teste.inserir_livro("O Senhor dos Anéis", "J. R. R. Tolkien", 1954)

        livro = banco_teste.buscar_livro("o senhor dos anÉIS")

        assert isinstance(livro, Livro)
        assert livro.titulo == "O Senhor dos Anéis"

    def test_buscar_usuario_por_email_retorna_none_quando_nao_encontrado(
        self, banco_teste
    ):
        """Retorna None quando o e-mail não pertence a usuário cadastrado."""
        assert banco_teste.buscar_usuario("inexistente@gmail.com") is None

    def test_buscar_usuario_por_email_retorna_dados_do_usuario_encontrado(
        self, banco_teste
    ):
        """Retorna um objeto Usuario com os dados persistidos."""
        banco_teste.inserir_usuario("usuario", "test@gmail.com")

        usuario = banco_teste.buscar_usuario("test@gmail.com")

        assert isinstance(usuario, Usuario)
        assert usuario.id == 1
        assert usuario.nome == "usuario"
        assert usuario.email == "test@gmail.com"

    def test_buscar_emprestimo_ativo_deve_retornar_none_quando_nao_encontrado(
        self, banco_teste
    ):
        """Retorna None quando não há empréstimo ativo para o livro."""
        assert banco_teste.buscar_emprestimo_ativo(1) is None

    def test_buscar_emprestimo_ativo_retorna_dados_do_emprestimo_encontrado(
        self, banco_teste
    ):
        """Retorna o empréstimo ativo e seus dados associados."""
        banco_teste.inserir_usuario("test da silva", "test@gmail.com")
        banco_teste.inserir_livro("1984", "George Orwell", 1949)
        banco_teste.inserir_emprestimo("test@gmail.com", "1984", "17/12/2026")

        emprestimo = banco_teste.buscar_emprestimo_ativo(1)

        assert isinstance(emprestimo, Emprestimo)
        assert emprestimo.id == 1
        assert emprestimo.id_usuario == 1
        assert emprestimo.id_livro == 1
        assert emprestimo.emprestado_em == "2026-12-17"
        assert emprestimo.devolvido_em is None

    def test_buscar_emprestimo_por_id_retorna_none_quando_nao_encontrado(
        self, banco_teste
    ):
        """Retorna None quando o ID não corresponde a um empréstimo."""
        assert banco_teste.buscar_emprestimo_por_id(1) is None

    def test_buscar_emprestimo_por_id_retorna_emprestimo_mesmo_devolvido(
        self, banco_teste
    ):
        """Busca empréstimo pelo ID mesmo após sua devolução."""
        banco_teste.inserir_usuario("test da silva", "test@gmail.com")
        banco_teste.inserir_livro("1984", "George Orwell", 1949)
        banco_teste.inserir_emprestimo("test@gmail.com", "1984", "17/12/2026")
        assert banco_teste.retirar_emprestimo(1, "18/12/2026") is True

        emprestimo = banco_teste.buscar_emprestimo_por_id(1)

        assert isinstance(emprestimo, Emprestimo)
        assert emprestimo.id == 1
        assert emprestimo.id_usuario == 1
        assert emprestimo.id_livro == 1
        assert emprestimo.emprestado_em == "2026-12-17"
        assert emprestimo.devolvido_em == "2026-12-18"

    def test_inserir_emprestimo_retorna_false_se_o_livro_ja_estiver_emprestado(
        self, banco_teste
    ):
        """Rejeita novo empréstimo quando o livro já está emprestado."""
        banco_teste.inserir_usuario("test da silva", "test@gmail.com")
        banco_teste.inserir_livro("1984", "George Orwell", 1949)
        banco_teste.inserir_emprestimo("test@gmail.com", "1984", "17/12/2026")

        result = banco_teste.inserir_emprestimo("test@gmail.com", "1984", "17/12/2026")
        esperado = False
        assert result == esperado

    @pytest.mark.parametrize(
        "usuario, titulo_livro, data",
        [
            ("test@gmail.com", "livro_inexistente", "17/12/2026"),
            ("inexistente@gmail.com", "1984", "17/12/2026"),
        ],
    )
    def test_inserir_emprestimo_retorna_false_se_o_usuario_nao_existir_ou_se_livro_nao_existir(
        self, banco_teste, usuario, titulo_livro, data
    ):
        """Retorna False se o usuário ou o livro não estiver cadastrado."""
        banco_teste.inserir_usuario("test da silva", "test@gmail.com")
        banco_teste.inserir_livro("1984", "George Orwell", 1949)

        result = banco_teste.inserir_emprestimo(usuario, titulo_livro, data)
        esperado = False
        assert result == esperado

    def test_inserir_emprestimo_retorna_false_se_data_for_invalida(self, banco_teste):
        """Retorna False quando a data de empréstimo não pode ser processada."""
        banco_teste.inserir_usuario("test da silva", "test@gmail.com")
        banco_teste.inserir_livro("1984", "George Orwell", 1949)

        assert (
            banco_teste.inserir_emprestimo("test@gmail.com", "1984", "data_invalida")
            is False
        )

    def test_retirar_emprestimo_deve_marcar_emprestimo_como_devolvido_nos_registros(
        self, banco_teste
    ):
        """Persiste a data de devolução e encerra o empréstimo ativo."""
        banco_teste.inserir_usuario("test da silva", "test@gmail.com")
        banco_teste.inserir_livro("1984", "George Orwell", 1949)
        banco_teste.inserir_livro("Entendendo Algoritmos", "Aditya Bhargava", 2018)

        banco_teste.inserir_emprestimo(
            "test@gmail.com", "Entendendo Algoritmos", "18/12/2026"
        )

        assert banco_teste.retirar_emprestimo(2, "18/12/2026") is True
        assert banco_teste.buscar_emprestimo_ativo(2) is None

        emprestimo = banco_teste.buscar_emprestimo_por_id(1)
        assert isinstance(emprestimo, Emprestimo)
        assert emprestimo.devolvido_em == "2026-12-18"
