import sqlite3
from pathlib import Path
from contextlib import closing
from warnings import warn
from library_manager.utils.utils import processar_data


DB_PATH = Path(__file__).resolve().parents[3] / "data" / "app.db"
DB_PATH.parent.mkdir(exist_ok=True)


class Database:

    @classmethod
    def conectar(cls):
        conn = sqlite3.connect(DB_PATH)
        conn.execute("PRAGMA foreign_keys = ON")
        return conn

    @classmethod
    def criar_tabelas(cls):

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

        with closing(cls.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(f"CREATE TABLE IF NOT EXISTS usuarios ({colunas["usuarios"]})")
            cursor.execute(f"CREATE TABLE IF NOT EXISTS livros ({colunas["livros"]})")
            cursor.execute(f"CREATE TABLE IF NOT EXISTS emprestimos ({colunas["emprestimos"]})")

    @classmethod
    def buscar(cls, nome_tabela: str):
        try:
            tabelas = {"usuarios": "usuarios", "livros": "livros", "emprestimos": "emprestimos"}

            if nome_tabela not in tabelas:
                raise ValueError

        except ValueError:
            warn(f'"{nome_tabela}" tabela não encontrada')
            return False


        with closing(cls.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(f"SELECT * FROM {tabelas[nome_tabela]}")
            dados = cursor.fetchall()

            return dados

    @classmethod
    def buscar_livro(cls, titulo: str) -> dict | None:
        with closing(cls.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(
                f"SELECT * FROM livros WHERE titulo = ?", (titulo.strip(),)
            )
            dados = cursor.fetchone()

            if dados is None:
                return None

            return {
                "id": dados[0], "titulo": dados[1], "autor": dados[2], "ano": dados[3]
            }

    @classmethod
    def buscar_usuario(cls, nome: str) -> dict | None:
        with closing(cls.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(
                f"SELECT * FROM usuarios WHERE nome = ?", (nome.strip(),)
            )
            dados = cursor.fetchone()

            if dados is None:
                return None

            return {"id": dados[0], "nome": dados[1], "email": dados[2]}

    @classmethod
    def buscar_emprestimo(cls, id_livro: int) -> dict | None:
        with closing(cls.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(
                'SELECT * FROM emprestimos WHERE devolvido_em is NULL and id_livro = ?',
                (id_livro,)
            )
            dados = cursor.fetchone()

            if dados is None:
                return None

            return {
                "id": dados[0], "id_usuario": dados[1], "id_livro": dados[2],
                "emprestado_em": dados[3], "devolvido_em": dados[4]
            }

    @classmethod
    def inserir_usuario(cls, nome: str, email: str):
        with closing(cls.conectar()) as conn, conn:

            cursor = conn.cursor()
            cursor.execute(
                f"INSERT INTO usuarios (nome, email) VALUES (?, ?)",
                (nome,email)
            )

    @classmethod
    def inserir_livro(cls, titulo: str, autor: str, ano_publicacao: int):
        with closing(cls.conectar()) as conn, conn:

            cursor = conn.cursor()
            cursor.execute(
                f"INSERT INTO livros (titulo, autor, ano_publicacao) VALUES (?, ?, ?)",
                (titulo,autor,ano_publicacao)
            )

    @classmethod
    def inserir_emprestimo(cls, usuario: str, titulo_livro: str, data: str) -> bool:

        try:
            livro = cls.buscar_livro(titulo_livro.strip())

            if livro is None:
                warn('Houve um erro ao validar livro')
                raise ValueError

            usuario = cls.buscar_usuario(usuario.strip())

            if usuario is None:
                warn('Houve um erro ao validar usuario')
                raise ValueError

            data_atual = processar_data(data.strip())

            if data_atual is None:
                warn('Houve um erro ao validar data')
                raise ValueError

            data_sqlite = data_atual.isoformat()

            emprestado = cls.buscar_emprestimo(livro["id"])

            if emprestado:
                warn('Esse livro já foi emprestado')
                raise ValueError

        except ValueError:
            return False

        with closing(cls.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO emprestimos (id_usuario, id_livro, emprestado_em) VALUES (?, ?, ?)"
            , (usuario["id"], livro["id"], data_sqlite)
            )

            return True
