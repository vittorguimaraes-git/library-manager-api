import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Literal

from library_manager.models.models import Emprestimo, Livro, Usuario

DEFAULT_DB_PATH = Path(__file__).resolve().parents[3] / "data" / "app.db"


class Database:
    """Acesso ao banco SQLite da biblioteca."""

    def __init__(self, path: str | Path | None = None):
        """Inicializa o banco no caminho informado ou no caminho padrão."""
        self.path = Path(path) if path is not None else DEFAULT_DB_PATH
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def conectar(self):
        """Abre uma conexão SQLite configurada para o projeto.

        Habilita as chaves estrangeiras, registra a comparação de títulos
        UNICODE_NOCASE e permite acessar as colunas pelo nome.
        """
        conn = sqlite3.connect(self.path)
        conn.execute("PRAGMA foreign_keys = ON")
        conn.create_collation("UNICODE_NOCASE", self._comparar_titulos)
        conn.row_factory = sqlite3.Row
        return conn

    @staticmethod
    def _comparar_titulos(titulo_a: str, titulo_b: str) -> int:
        """Compara títulos sem diferenciar maiúsculas, incluindo letras acentuadas."""
        titulo_a = titulo_a.casefold()
        titulo_b = titulo_b.casefold()
        return (titulo_a > titulo_b) - (titulo_a < titulo_b)

    def criar_tabelas(self):
        """Cria as tabelas de usuários, livros e empréstimos se necessário."""

        colunas = {
            "usuarios": "id INTEGER PRIMARY KEY, "
            "nome TEXT NOT NULL, "
            "email TEXT NOT NULL UNIQUE",
            "livros": "id INTEGER PRIMARY KEY, "
            "titulo TEXT NOT NULL, "
            "autor TEXT NOT NULL, "
            "ano_publicacao INTEGER NOT NULL ",
            "emprestimos": "id INTEGER PRIMARY KEY, "
            "id_usuario INTEGER NOT NULL REFERENCES usuarios(id), "
            "id_livro INTEGER NOT NULL REFERENCES livros(id), "
            "emprestado_em DATE NOT NULL, "
            "devolvido_em DATE",
        }

        with closing(self.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(
                f"CREATE TABLE IF NOT EXISTS usuarios ({colunas['usuarios']})"
            )
            cursor.execute(f"CREATE TABLE IF NOT EXISTS livros ({colunas['livros']})")
            cursor.execute(
                f"CREATE TABLE IF NOT EXISTS emprestimos ({colunas['emprestimos']})"
            )

    def buscar(
        self, nome_tabela: str
    ) -> list[Usuario] | list[Livro] | list[Emprestimo] | Literal[False] | None:
        """Retorna modelos da tabela permitida ou False se o nome for inválido."""
        tabelas = {
            "usuarios": "usuarios",
            "livros": "livros",
            "emprestimos": "emprestimos",
        }

        if nome_tabela not in tabelas:
            return False

        with closing(self.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(f"SELECT * FROM {tabelas[nome_tabela]}")
            linhas = cursor.fetchall()

            match nome_tabela:
                case "usuarios":
                    return [
                        Usuario(linha["id"], linha["nome"], linha["email"])
                        for linha in linhas
                    ]
                case "livros":
                    return [
                        Livro(
                            linha["id"],
                            linha["titulo"],
                            linha["autor"],
                            linha["ano_publicacao"],
                        )
                        for linha in linhas
                    ]
                case "emprestimos":
                    return [
                        Emprestimo(
                            linha["id"],
                            linha["id_usuario"],
                            linha["id_livro"],
                            linha["emprestado_em"],
                            linha["devolvido_em"],
                        )
                        for linha in linhas
                    ]

    def buscar_livro(self, titulo: str) -> list[Livro]:
        """Busca livros pelo título, sem diferenciar maiúsculas, ou retorna lista vazia."""
        with closing(self.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM livros WHERE titulo = ? COLLATE UNICODE_NOCASE",
                (titulo.strip(),),
            )
            dados = cursor.fetchall()
            return [
                Livro(
                    linha["id"],
                    linha["titulo"],
                    linha["autor"],
                    linha["ano_publicacao"],
                )
                for linha in dados
            ]

    def buscar_livro_por_id(self, id_livro: int) -> Livro | None:
        """Busca um livro no acervo pelo seu ID."""
        with closing(self.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM livros WHERE id = ?", (id_livro,)
            )
            dados = cursor.fetchone()
            if dados is None:
                return None
            return Livro(
                dados["id"],
                dados["titulo"],
                dados["autor"],
                dados["ano_publicacao"],
            )

    def buscar_usuario(self, email: str) -> Usuario | None:
        """Busca usuário pelo e-mail e retorna None quando não encontrado."""
        with closing(self.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM usuarios WHERE email = ?", (email.strip(),))
            dados = cursor.fetchone()

            if dados is None:
                return None

            return Usuario(dados["id"], dados["nome"], dados["email"])

    def buscar_emprestimo_por_id(self, id_emprestimo):
        """Busca empréstimo pelo ID, esteja ele ativo ou devolvido."""
        with closing(self.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM emprestimos WHERE id = ?", (id_emprestimo,))
            dados = cursor.fetchone()

            if dados is None:
                return None

            return Emprestimo(
                dados["id"],
                dados["id_usuario"],
                dados["id_livro"],
                dados["emprestado_em"],
                dados["devolvido_em"],
            )

    def buscar_emprestimo_ativo(self, id_livro: int) -> Emprestimo | None:
        """Busca o empréstimo ainda não devolvido do livro informado."""
        with closing(self.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM emprestimos WHERE id_livro = ? AND devolvido_em IS NULL",
                (id_livro,),
            )
            dados = cursor.fetchone()

            if dados is None:
                return None

            return Emprestimo(
                dados["id"],
                dados["id_usuario"],
                dados["id_livro"],
                dados["emprestado_em"],
                dados["devolvido_em"],
            )

    def inserir_usuario(self, nome: str, email: str):
        """Insere um usuário no banco de dados."""
        with closing(self.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(
                f"INSERT INTO usuarios (nome, email) VALUES (?, ?)", (nome, email)
            )

    def inserir_livro(self, titulo: str, autor: str, ano_publicacao: int):
        """Insere livro preservando a capitalização e removendo espaços externos."""
        with closing(self.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(
                f"INSERT INTO livros (titulo, autor, ano_publicacao) VALUES (?, ?, ?)",
                (titulo.strip(), autor.strip(), ano_publicacao),
            )

    def inserir_emprestimo(
        self, id_usuario: int, id_livro: int, emprestado_em: str
    ) -> None:
        """Persiste um empréstimo já validado pelos serviços."""
        with closing(self.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO emprestimos (id_usuario, id_livro, emprestado_em) VALUES (?, ?, ?)",
                (id_usuario, id_livro, emprestado_em),
            )

    def retirar_emprestimo(
        self, id_emprestimo: int, data_devolucao: str
    ) -> bool:
        """Persiste a data de devolução e informa se um registro foi atualizado."""
        with closing(self.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE emprestimos SET devolvido_em = ? "
                "WHERE id = ? AND devolvido_em IS NULL",
                (data_devolucao, id_emprestimo),
            )
            return cursor.rowcount > 0
