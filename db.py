"""Módulo de acesso ao banco MySQL da Mart Beer."""
import os
import pymysql
import pymysql.cursors


def conectar():
    """Retorna uma conexão com o banco 'martbeer'.
    Os dados de acesso podem ser trocados por variáveis de ambiente."""
    return pymysql.connect(
        host=os.getenv("DB_HOST", "localhost"),
        user=os.getenv("DB_USER", "root"),
        password=os.getenv("DB_PASS", "99705023"),
        database=os.getenv("DB_NAME", "martbeer"),
        charset="utf8mb4",
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=False,
    )
