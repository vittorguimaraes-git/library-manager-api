import sqlite3
from contextlib import closing
from pathlib import Path
from warnings import warn

from library_manager.models.models import Book, Loan, User
from library_manager.utils.utils import processar_data

DEFAULT_DB_PATH = Path(__file__).resolve().parents[3] / "data" / "app.db"


class Database:
    def __init__(self, path: str | Path | None = None):
        """Inicializa o banco no caminho informado ou no caminho padrão."""
        self.path = Path(path) if path is not None else DEFAULT_DB_PATH
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def conectar(self):
        """Abre uma conexão SQLite e habilita as chaves estrangeiras."""
        conn = sqlite3.connect(self.path)
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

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

    def buscar(self, nome_tabela: str):
        """Retorna todas as linhas da tabela permitida ou False se inválida."""
        try:
            tabelas = {
                "usuarios": "usuarios",
                "livros": "livros",
                "emprestimos": "emprestimos",
            }

            if nome_tabela not in tabelas:
                raise ValueError

        except ValueError:
            warn(f'"{nome_tabela}" tabela não encontrada')
            return False

        with closing(self.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(f"SELECT * FROM {tabelas[nome_tabela]}")
            dados = cursor.fetchall()

            return dados

    def buscar_livro(self, titulo: str) -> Book | None:
        """Busca livro pelo título, ignorando diferenças entre maiúsculas."""
        with closing(self.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(
                f"SELECT * FROM livros WHERE titulo = ?", (titulo.strip().lower(),)
            )
            dados = cursor.fetchone()

            if dados is None:
                return None

            return Book(dados[0], dados[1], dados[2], dados[3])

    def buscar_usuario(self, email: str) -> User | None:
        """Busca usuário pelo e-mail e retorna None quando não encontrado."""
        with closing(self.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM usuarios WHERE email = ?", (email.strip(),))
            dados = cursor.fetchone()

            if dados is None:
                return None

            return User(dados[0], dados[1], dados[2])

    def buscar_emprestimo_por_id(self, id_emprestimo):
        """Busca empréstimo pelo ID, esteja ele ativo ou devolvido."""
        with closing(self.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute("SELECT * FROM emprestimos WHERE id = ?", (id_emprestimo,))
            dados = cursor.fetchone()

            if dados is None:
                return None

            return Loan(dados[0], dados[1], dados[2], dados[3], dados[4])

    def buscar_emprestimo_ativo(self, id_livro: int) -> Loan | None:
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

            return Loan(dados[0], dados[1], dados[2], dados[3], dados[4])

    def inserir_usuario(self, nome: str, email: str):
        """Insere um usuário no banco de dados."""
        with closing(self.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(
                f"INSERT INTO usuarios (nome, email) VALUES (?, ?)", (nome, email)
            )

    def inserir_livro(self, titulo: str, autor: str, ano_publicacao: int):
        """Insere um livro, normalizando título e removendo espaços externos."""
        with closing(self.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(
                f"INSERT INTO livros (titulo, autor, ano_publicacao) VALUES (?, ?, ?)",
                (titulo.strip().lower(), autor.strip(), ano_publicacao),
            )

    def inserir_emprestimo(
        self, email_usuario: str, titulo_livro: str, data: str
    ) -> bool:
        """Registra empréstimo se usuário, livro e data forem válidos e o livro estiver livre."""

        try:
            livro = self.buscar_livro(titulo_livro.strip())

            if livro is None:
                warn("Livro não encontrado")
                raise ValueError

            usuario = self.buscar_usuario(email_usuario.strip())

            if usuario is None:
                warn("Usuario não encontrado")
                raise ValueError

            data_atual = processar_data(data.strip())

            if data_atual is None:
                warn("Data inválida")
                raise ValueError

            data_sqlite = data_atual.isoformat()

            emprestado = self.buscar_emprestimo_ativo(livro.id)

            if emprestado:
                warn("Esse livro já foi emprestado")
                raise ValueError

        except ValueError:
            return False

        with closing(self.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO emprestimos (id_usuario, id_livro, emprestado_em) VALUES (?, ?, ?)",
                (usuario.id, livro.id, data_sqlite),
            )

            return True

    def retirar_emprestimo(self, id_livro: int, data: str) -> bool:
        """Registra a devolução do empréstimo ativo do livro na data informada."""
        try:
            emprestimo = self.buscar_emprestimo_ativo(id_livro)

            if emprestimo is None:
                raise ValueError

            data_devolucao = processar_data(data.strip())

            if data_devolucao is None:
                raise ValueError
        except ValueError:
            return False
        with closing(self.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE emprestimos SET devolvido_em = ?  WHERE id = ? AND id_livro = ?",
                (data_devolucao.isoformat(), emprestimo.id, id_livro),
            )
        return True
