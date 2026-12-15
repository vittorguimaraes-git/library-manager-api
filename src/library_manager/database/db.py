import sqlite3
from pathlib import Path


DB_PATH = Path(__file__).resolve().parents[3] / "data" / "app.db"
DB_PATH.parent.mkdir(exist_ok=True)


class Database:

    @classmethod
    def conectar(cls):
        with sqlite3.connect(DB_PATH) as conn:
            return conn

    @classmethod
    def criar_tabelas(cls):

        colunas = {
            "usuarios": "id INTEGER PRIMARY KEY, "
                     "name TEXT NOT NULL, "
                     "email TEXT NOT NULL",

            "livros": "id INTEGER PRIMARY KEY, "
                     "titulo TEXT NOT NULL, autor TEXT NOT NULL, "
                     "ano_publicacao INTEGER NOT NULL, "
                     "disponivel BOOLEAN NOT NULL DEFAULT false",

            "emprestimos": "id INTEGER PRIMARY KEY, "
                           "id_usuario INTEGER NOT NULL, "
                           "id_livro INTEGER NOT NULL, "
                           "emprestado_em DATE NOT NULL,"
                           "devolvido_em DATE"
        }

        with Database.conectar() as conn:
            cursor = conn.cursor()
            cursor.execute(f"CREATE TABLE IF NOT EXISTS usuarios ({colunas["usuarios"]})")
            cursor.execute(f"CREATE TABLE IF NOT EXISTS livros ({colunas["livros"]})")
            cursor.execute(f"CREATE TABLE IF NOT EXISTS emprestimos ({colunas["emprestimos"]})")


    @classmethod
    def buscar(cls, nome_tabela):
        with Database.conectar() as conn:
            cursor = conn.cursor()
            cursor.execute(f"SELECT * FROM {nome_tabela}")
            dados = cursor.fetchall()

            return dados

