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
            "titulo": "1984",
            "ano": 1949,
        }
