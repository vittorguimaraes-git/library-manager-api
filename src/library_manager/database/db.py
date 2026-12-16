import sqlite3
from pathlib import Path
from contextlib import closing
from warnings import warn
from library_manager.utils.utils import processar_data


DB_PATH = Path(__file__).resolve().parents[3] / "data" / "app.db"
DB_PATH.parent.mkdir(exist_ok=True)


# noinspection unresolved-references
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
    def buscar(cls, nome_tabela):
        with closing(cls.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(f"SELECT * FROM {nome_tabela}")
            dados = cursor.fetchall()

            return dados

    @classmethod
    def buscar_livro(cls, titulo: str):
        with closing(cls.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(
                f"SELECT * FROM livros WHERE titulo = ?", (titulo.strip(),)
            )
            dados = cursor.fetchone()

            if dados is None:
                return None

            return {"id": dados[0], "titulo": dados[1], "ano": dados[3]}

    @classmethod
    def buscar_usuario(cls, nome: str):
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
            data_atual = processar_data(data)
            livro = cls.buscar_livro(titulo_livro)
            usuario = cls.buscar_usuario(usuario)

            if livro is None:
                warn('Houve um erro ao validar livro')
                raise ValueError

            if usuario is None:
                warn('Houve um erro ao validar usuario')
                raise ValueError

            if data_atual is None:
                warn('Houve um erro ao validar data')
                raise ValueError

        except ValueError:
            return False

        with closing(cls.conectar()) as conn, conn:
            cursor = conn.cursor()
            cursor.execute(
                "INSERT INTO emprestimos (id_usuario, id_livro, emprestado_em) VALUES (?, ?, ?)"
            , (usuario["id"], livro["id"], data_atual)
            )

            return True
