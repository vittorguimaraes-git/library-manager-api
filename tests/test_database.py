import pytest
from library_manager.database import db
from library_manager.models.models import Book, Loan, User


@pytest.fixture
def banco_teste(tmp_path, monkeypatch):
    caminho_banco = tmp_path / "test.db"
    monkeypatch.setattr(db, "DB_PATH", caminho_banco)
    db.Database.criar_tabelas()
    return caminho_banco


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
        db.Database.inserir_usuario("test da silva", "test@gmail.com")
        db.Database.inserir_livro("1984", "George Orwell", 1949)
        db.Database.inserir_emprestimo("test@gmail.com", "1984", "17/12/2026")

        assert db.Database.buscar(tabela) == esperado

    def test_buscar_retorna_false_se_a_tabela_nao_existir(self, banco_teste):
        assert db.Database.buscar("tabela_inexistente") is False

    def test_buscar_retorna_lista_vazia_se_a_tabela_nao_tiver_registros(self, banco_teste):
        assert db.Database.buscar("usuarios") == []

    def test_buscar_livro_retorna_none_quando_nao_encontrado(self, banco_teste):
        assert db.Database.buscar_livro("livro inexistente") is None

    def test_buscar_livro_retorna_dados_do_livro_encontrado(self, banco_teste):
        db.Database.inserir_livro("1984", "George Orwell", 1949)

        livro = db.Database.buscar_livro("1984")

        assert isinstance(livro, Book)
        assert livro.id == 1
        assert livro.title == "1984"
        assert livro.author == "George Orwell"
        assert livro.publication_year == 1949

    def test_buscar_usuario_por_email_retorna_none_quando_nao_encontrado(self, banco_teste):
        assert db.Database.buscar_usuario("inexistente@gmail.com") is None

    def test_buscar_usuario_por_email_retorna_dados_do_usuario_encontrado(self, banco_teste):
        db.Database.inserir_usuario("usuario", "test@gmail.com")

        usuario = db.Database.buscar_usuario("test@gmail.com")

        assert isinstance(usuario, User)
        assert usuario.id == 1
        assert usuario.user == "usuario"
        assert usuario.email == "test@gmail.com"

    def test_buscar_emprestimo_deve_retornar_none_quando_nao_encontrado(self, banco_teste):
        assert db.Database.buscar_emprestimo(1) is None

    def test_buscar_emprestimo_retorna_dados_do_emprestimo_encontrado(self, banco_teste):
        db.Database.inserir_usuario("test da silva", "test@gmail.com")
        db.Database.inserir_livro("1984", "George Orwell", 1949)
        db.Database.inserir_emprestimo("test@gmail.com", "1984", "17/12/2026")

        emprestimo = db.Database.buscar_emprestimo(1)

        assert isinstance(emprestimo, Loan)
        assert emprestimo.id == 1
        assert emprestimo.user_id == 1
        assert emprestimo.book_id == 1
        assert emprestimo.borrowed_at == "2026-12-17"
        assert emprestimo.returned_at is None

    def test_inserir_emprestimo_retorna_false_se_o_livro_ja_estiver_emprestado(self, banco_teste):
        db.Database.inserir_usuario("test da silva", "test@gmail.com")
        db.Database.inserir_livro("1984", "George Orwell", 1949)
        db.Database.inserir_emprestimo("test@gmail.com", "1984", "17/12/2026")

        result = db.Database.inserir_emprestimo("test@gmail.com", "1984", "17/12/2026")
        esperado = False
        assert result == esperado
    @pytest.mark.parametrize(
        "usuario, titulo_livro, data", [
            ('test@gmail.com', 'livro_inexistente', '17/12/2026'),
            ('inexistente@gmail.com', '1984', '17/12/2026'),
        ]
    )
    def test_inserir_emprestimo_retorna_false_se_o_usuario_nao_existir_ou_se_livro_nao_existir(self, banco_teste, usuario, titulo_livro, data):
        db.Database.inserir_usuario("test da silva", "test@gmail.com")
        db.Database.inserir_livro("1984", "George Orwell", 1949)

        result = db.Database.inserir_emprestimo(usuario, titulo_livro, data)
        esperado = False
        assert result == esperado

    def test_inserir_emprestimo_retorna_false_se_data_for_invalida(self, banco_teste):
        db.Database.inserir_usuario("test da silva", "test@gmail.com")
        db.Database.inserir_livro("1984", "George Orwell", 1949)

        assert db.Database.inserir_emprestimo(
            'test@gmail.com',
            '1984',
            'data_invalida'
        ) is False
