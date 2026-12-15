import sqlite3

class Database:

    @classmethod
    def conectar(cls):
        with sqlite3.connect("library.db") as conn:
            return conn