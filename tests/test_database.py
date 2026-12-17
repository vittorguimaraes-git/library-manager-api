import pytest
from library_manager.database import db


@pytest.fixture
def banco_teste(tmp_path, monkeypatch):
    caminho_banco = tmp_path / "test.db"
    monkeypatch.setattr(db, "DB_PATH", caminho_banco)
    db.Database.criar_tabelas()
    return caminho_banco


class TestDatabase:
    def test_buscar_livro_retorna_none_quando_nao_encontrado(self, banco_teste):
        assert db.Database.buscar_livro("livro inexistente") is None

    def test_buscar_livro_retorna_dados_do_livro_encontrado(self, banco_teste):
        db.Database.inserir_livro("1984", "George Orwell", 1949)

        assert db.Database.buscar_livro("1984") == {
            "id": 1,
            "autor": "George Orwell",
            "titulo": "1984",
            "ano": 1949,
        }

    def test_buscar_usuario_deve_retornar_none_quando_nao_encontrado(self, banco_teste):
        assert db.Database.buscar_usuario("usuario inexistente") is None

    def test_buscar_usuario_retorna_dados_do_usuario_encontrado(self, banco_teste):
        db.Database.inserir_usuario("usuario", "test@gmail.com")

        assert db.Database.buscar_usuario("usuario") == {
            "id": 1,
            "nome": "usuario",
            "email": "test@gmail.com",
        }

    def test_buscar_emprestimo_deve_retornar_none_quando_nao_encontrado(self, banco_teste):
        assert db.Database.buscar_emprestimo(1) is None

    def test_buscar_emprestimo_retorna_dados_do_emprestimo_encontrado(self, banco_teste):
        db.Database.inserir_usuario("test da silva", "test@gmail.com")
        db.Database.inserir_livro("1984", "George Orwell", 1949)
        db.Database.inserir_emprestimo("test da silva", "1984", "17/12/2026")

        assert db.Database.buscar_emprestimo(1) == {
            "id": 1,
            "id_usuario": 1,
            "id_livro": 1,
            "emprestado_em": "2026-12-17",
            "devolvido_em": None
        }