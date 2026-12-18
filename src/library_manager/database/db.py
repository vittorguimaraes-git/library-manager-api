import sqlite3
from pathlib import Path
from contextlib import closing
from warnings import warn
from library_manager.utils.utils import processar_data
from library_manager.models.models import Loan, Book, User


DEFAULT_DB_PATH = Path(__file__).resolve().parents[3] / "data" / "app.db"


class Database:
    def __init__(self, path: str | Path | None = None):
        self.path = Path(path) if path is not None else DEFAULT_DB_PATH
        self.path.parent.mkdir(parents=True, exist_ok=True)

    def conectar(self):
        conn = sqlite3.connect(self.path)
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    def criar_tabelas(self):

        colunas = {
            "usuarios": "id INTEGER PRIMARY KEY, "
                        "nome TEXT NOT NULL, "
                        "email TEXT NOT NULL UNIQUE",

            "livros": "id INTEGER PRIMARY KEY, "
                      "titulo TEXT NOT NULL, "
                      "autor TEXT NOT NULL, "
                      "ano_publicacao INTEGER NOT NULL ",

            "emprestimos":  "id INTEGER PRIMARY KEY, "
                            "id_usuario INTEGER NOT NULL REFERENCES usuarios(id), "
                            "id_livro INTEGER NOT NULL REFERENCES livros(id), "
                            "emprestado_em DATE NOT NULL, "
                            "devolvido_em DATE"
        }

        with closing(self.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(f"CREATE TABLE IF NOT EXISTS usuarios ({colunas["usuarios"]})")
            cursor.execute(f"CREATE TABLE IF NOT EXISTS livros ({colunas["livros"]})")
            cursor.execute(f"CREATE TABLE IF NOT EXISTS emprestimos ({colunas["emprestimos"]})")

    def buscar(self, nome_tabela: str):
        try:
            tabelas = {"usuarios": "usuarios", "livros": "livros", "emprestimos": "emprestimos"}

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
        with closing(self.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(
                f"SELECT * FROM livros WHERE titulo = ?", (titulo.strip(),)
            )
            dados = cursor.fetchone()

            if dados is None:
                return None



            return Book(dados[0], dados[1], dados[2], dados[3])

    def buscar_usuario(self, email: str) -> User | None:
        with closing(self.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM usuarios WHERE email = ?", (email.strip(),)
            )
            dados = cursor.fetchone()

            if dados is None:
                return None

            return User(dados[0], dados[1], dados[2])

    def buscar_emprestimo(self, id_livro: int) -> Loan | None:
        with closing(self.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(
                'SELECT * FROM emprestimos WHERE devolvido_em is NULL and id_livro = ?',
                (id_livro,)
            )
            dados = cursor.fetchone()

            if dados is None:
                return None

            return Loan(dados[0], dados[1], dados[2], dados[3], dados[4])

    def inserir_usuario(self, nome: str, email: str):
        with closing(self.conectar()) as conn, conn:

            cursor = conn.cursor()
            cursor.execute(
                f"INSERT INTO usuarios (nome, email) VALUES (?, ?)",
                (nome,email)
            )

    def inserir_livro(self, titulo: str, autor: str, ano_publicacao: int):
        with closing(self.conectar()) as conn, conn:

            cursor = conn.cursor()
            cursor.execute(
                f"INSERT INTO livros (titulo, autor, ano_publicacao) VALUES (?, ?, ?)",
                (titulo,autor,ano_publicacao)
            )

    def inserir_emprestimo(self, email_usuario: str, titulo_livro: str, data: str) -> bool:

        try:
            livro = self.buscar_livro(titulo_livro.strip())

            if livro is None:
                warn('Livro não encontrado')
                raise ValueError

            usuario = self.buscar_usuario(email_usuario.strip())

            if usuario is None:
                warn('Usuario não encontrado')
                raise ValueError

            data_atual = processar_data(data.strip())

            if data_atual is None:
                warn('Data inválida')
                raise ValueError

            data_sqlite = data_atual.isoformat()

            emprestado = self.buscar_emprestimo(livro.id)

            if emprestado:
                warn('Esse livro já foi emprestado')
                raise ValueError

        except ValueError:
            return False

        with closing(self.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO emprestimos (id_usuario, id_livro, emprestado_em) VALUES (?, ?, ?)"
            , (usuario.id, livro.id, data_sqlite)
            )

            return True
