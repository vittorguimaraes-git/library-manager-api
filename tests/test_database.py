import pytest
from library_manager.database.db import Database
from library_manager.models.models import Book, Loan, User


@pytest.fixture
def banco_teste(tmp_path):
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
        banco_teste.inserir_usuario("test da silva", "test@gmail.com")
        banco_teste.inserir_livro("1984", "George Orwell", 1949)
        banco_teste.inserir_emprestimo("test@gmail.com", "1984", "17/12/2026")

        assert banco_teste.buscar(tabela) == esperado

    def test_buscar_retorna_false_se_a_tabela_nao_existir(self, banco_teste):
        assert banco_teste.buscar("tabela_inexistente") is False

    def test_buscar_retorna_lista_vazia_se_a_tabela_nao_tiver_registros(self, banco_teste):
        assert banco_teste.buscar("usuarios") == []

    def test_buscar_livro_retorna_none_quando_nao_encontrado(self, banco_teste):
        assert banco_teste.buscar_livro("livro inexistente") is None

    def test_buscar_livro_retorna_dados_do_livro_encontrado(self, banco_teste):
        banco_teste.inserir_livro("1984", "George Orwell", 1949)

        livro = banco_teste.buscar_livro("1984")

        assert isinstance(livro, Book)
        assert livro.id == 1
        assert livro.title == "1984"
        assert livro.author == "George Orwell"
        assert livro.publication_year == 1949

    def test_buscar_usuario_por_email_retorna_none_quando_nao_encontrado(self, banco_teste):
        assert banco_teste.buscar_usuario("inexistente@gmail.com") is None

    def test_buscar_usuario_por_email_retorna_dados_do_usuario_encontrado(self, banco_teste):
        banco_teste.inserir_usuario("usuario", "test@gmail.com")

        usuario = banco_teste.buscar_usuario("test@gmail.com")

        assert isinstance(usuario, User)
        assert usuario.id == 1
        assert usuario.user == "usuario"
        assert usuario.email == "test@gmail.com"

    def test_buscar_emprestimo_deve_retornar_none_quando_nao_encontrado(self, banco_teste):
        assert banco_teste.buscar_emprestimo(1) is None

    def test_buscar_emprestimo_retorna_dados_do_emprestimo_encontrado(self, banco_teste):
        banco_teste.inserir_usuario("test da silva", "test@gmail.com")
        banco_teste.inserir_livro("1984", "George Orwell", 1949)
        banco_teste.inserir_emprestimo("test@gmail.com", "1984", "17/12/2026")

        emprestimo = banco_teste.buscar_emprestimo(1)

        assert isinstance(emprestimo, Loan)
        assert emprestimo.id == 1
        assert emprestimo.user_id == 1
        assert emprestimo.book_id == 1
        assert emprestimo.borrowed_at == "2026-12-17"
        assert emprestimo.returned_at is None

    def test_inserir_emprestimo_retorna_false_se_o_livro_ja_estiver_emprestado(self, banco_teste):
        banco_teste.inserir_usuario("test da silva", "test@gmail.com")
        banco_teste.inserir_livro("1984", "George Orwell", 1949)
        banco_teste.inserir_emprestimo("test@gmail.com", "1984", "17/12/2026")

        result = banco_teste.inserir_emprestimo("test@gmail.com", "1984", "17/12/2026")
        esperado = False
        assert result == esperado
    @pytest.mark.parametrize(
        "usuario, titulo_livro, data", [
            ('test@gmail.com', 'livro_inexistente', '17/12/2026'),
            ('inexistente@gmail.com', '1984', '17/12/2026'),
        ]
    )
    def test_inserir_emprestimo_retorna_false_se_o_usuario_nao_existir_ou_se_livro_nao_existir(self, banco_teste, usuario, titulo_livro, data):
        banco_teste.inserir_usuario("test da silva", "test@gmail.com")
        banco_teste.inserir_livro("1984", "George Orwell", 1949)

        result = banco_teste.inserir_emprestimo(usuario, titulo_livro, data)
        esperado = False
        assert result == esperado

    def test_inserir_emprestimo_retorna_false_se_data_for_invalida(self, banco_teste):
        banco_teste.inserir_usuario("test da silva", "test@gmail.com")
        banco_teste.inserir_livro("1984", "George Orwell", 1949)

        assert banco_teste.inserir_emprestimo(
            'test@gmail.com',
            '1984',
            'data_invalida'
        ) is False
