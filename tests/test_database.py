import pytest

from library_manager.database.db import Database
from library_manager.models.models import Emprestimo, Livro, Usuario


@pytest.fixture
def banco_teste(tmp_path):
    """Cria banco SQLite temporário com as tabelas do projeto."""
    database = Database(tmp_path / "test.db")
    database.criar_tabelas()
    return database


def inserir_emprestimo_teste(banco_teste, titulo="1984", data="2026-12-17"):
    usuario = banco_teste.buscar_usuario("test@gmail.com")
    livro = banco_teste.buscar_livro(titulo)[0]
    banco_teste.inserir_emprestimo(usuario.id, livro.id, data)


class TestDatabase:
    @pytest.mark.parametrize(
        "tabela, modelo, esperado",
        [
            (
                "usuarios",
                Usuario,
                {"id": 1, "nome": "test da silva", "email": "test@gmail.com"},
            ),
            (
                "livros",
                Livro,
                {
                    "id": 1,
                    "titulo": "1984",
                    "autor": "George Orwell",
                    "ano_publicacao": 1949,
                },
            ),
            (
                "emprestimos",
                Emprestimo,
                {
                    "id": 1,
                    "id_usuario": 1,
                    "id_livro": 1,
                    "emprestado_em": "2026-12-17",
                    "devolvido_em": None,
                },
            ),
        ],
    )
    def test_buscar_retorna_models_da_tabela(
        self, banco_teste, tabela, modelo, esperado
    ):
        """Converte as linhas da tabela em instâncias do model correspondente."""
        banco_teste.inserir_usuario("test da silva", "test@gmail.com")
        banco_teste.inserir_livro("1984", "George Orwell", 1949)
        inserir_emprestimo_teste(banco_teste)

        registros = banco_teste.buscar(tabela)

        assert len(registros) == 1
        assert isinstance(registros[0], modelo)
        assert {
            nome_atributo: getattr(registros[0], nome_atributo)
            for nome_atributo in esperado
        } == esperado

    def test_buscar_retorna_false_se_a_tabela_nao_existir(self, banco_teste):
        """Retorna False para nome de tabela fora da lista permitida."""
        assert banco_teste.buscar("tabela_inexistente") is False

    def test_buscar_retorna_lista_vazia_se_a_tabela_nao_tiver_registros(
        self, banco_teste
    ):
        """Retorna lista vazia quando a tabela válida não contém registros."""
        assert banco_teste.buscar("usuarios") == []

    def test_buscar_livro_retorna_lista_vazia_quando_nao_encontrado(
        self, banco_teste
    ):
        """Retorna uma lista vazia quando não existe livro com o título."""
        assert banco_teste.buscar_livro("livro inexistente") == []

    def test_buscar_livro_retorna_lista_com_livro_encontrado(self, banco_teste):
        """Retorna uma lista contendo o model do livro encontrado."""
        banco_teste.inserir_livro("1984", "George Orwell", 1949)

        livros = banco_teste.buscar_livro("1984")

        assert len(livros) == 1
        livro = livros[0]
        assert isinstance(livro, Livro)
        assert livro.id == 1
        assert livro.titulo == "1984"
        assert livro.autor == "George Orwell"
        assert livro.ano_publicacao == 1949

    def test_inserir_livro_preserva_capitalizacao_original(self, banco_teste):
        titulo = "O Senhor dos Anéis"

        banco_teste.inserir_livro(titulo, "J. R. R. Tolkien", 1954)

        livros = banco_teste.buscar_livro(titulo)

        assert len(livros) == 1
        livro = livros[0]
        assert isinstance(livro, Livro)
        assert livro.titulo == titulo

    def test_buscar_livro_ignora_capitalizacao_inclusive_com_acentos(
        self, banco_teste
    ):
        banco_teste.inserir_livro("O Senhor dos Anéis", "J. R. R. Tolkien", 1954)

        livros = banco_teste.buscar_livro("o senhor dos anÉIS")

        assert len(livros) == 1
        livro = livros[0]
        assert isinstance(livro, Livro)
        assert livro.titulo == "O Senhor dos Anéis"

    def test_buscar_livro_retorna_todos_os_livros_com_o_titulo(self, banco_teste):
        banco_teste.inserir_livro("1984", "George Orwell", 1949)
        banco_teste.inserir_livro("1984", "George Orwell", 1949)

        livros = banco_teste.buscar_livro("1984")

        assert all(isinstance(livro, Livro) for livro in livros)
        assert sorted(livro.id for livro in livros) == [1, 2]

    def test_buscar_livro_por_id_retorna_none_quando_nao_encontrado(
        self, banco_teste
    ):
        assert banco_teste.buscar_livro_por_id(1) is None

    def test_buscar_livro_por_id_retorna_um_livro(self, banco_teste):
        banco_teste.inserir_livro("1984", "George Orwell", 1949)

        livro = banco_teste.buscar_livro_por_id(1)

        assert isinstance(livro, Livro)
        assert livro.id == 1
        assert livro.titulo == "1984"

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
        inserir_emprestimo_teste(banco_teste)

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
        inserir_emprestimo_teste(banco_teste)
        assert banco_teste.retirar_emprestimo(1, "2026-12-18") is True

        emprestimo = banco_teste.buscar_emprestimo_por_id(1)

        assert isinstance(emprestimo, Emprestimo)
        assert emprestimo.id == 1
        assert emprestimo.id_usuario == 1
        assert emprestimo.id_livro == 1
        assert emprestimo.emprestado_em == "2026-12-17"
        assert emprestimo.devolvido_em == "2026-12-18"

    def test_inserir_emprestimo_persiste_ids_e_data_recebidos(self, banco_teste):
        """Persiste os identificadores e a data ISO recebidos."""
        banco_teste.inserir_usuario("test da silva", "test@gmail.com")
        banco_teste.inserir_livro("1984", "George Orwell", 1949)

        banco_teste.inserir_emprestimo(1, 1, "2026-12-17")

        emprestimo = banco_teste.buscar("emprestimos")[0]

        assert isinstance(emprestimo, Emprestimo)
        assert emprestimo.id == 1
        assert emprestimo.id_usuario == 1
        assert emprestimo.id_livro == 1
        assert emprestimo.emprestado_em == "2026-12-17"
        assert emprestimo.devolvido_em is None

    def test_retirar_emprestimo_deve_marcar_emprestimo_como_devolvido_nos_registros(
        self, banco_teste
    ):
        """Persiste a data de devolução e encerra o empréstimo ativo."""
        banco_teste.inserir_usuario("test da silva", "test@gmail.com")
        banco_teste.inserir_livro("1984", "George Orwell", 1949)
        banco_teste.inserir_livro("Entendendo Algoritmos", "Aditya Bhargava", 2018)

        inserir_emprestimo_teste(
            banco_teste, titulo="Entendendo Algoritmos", data="2026-12-18"
        )

        assert banco_teste.retirar_emprestimo(1, "2026-12-18") is True
        assert banco_teste.buscar_emprestimo_ativo(2) is None

        emprestimo = banco_teste.buscar_emprestimo_por_id(1)
        assert isinstance(emprestimo, Emprestimo)
        assert emprestimo.devolvido_em == "2026-12-18"
