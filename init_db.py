"""Executa o schema.sql e cria o usuário da loja (login: valeria / senha: 1234)."""
import os
import pymysql
from werkzeug.security import generate_password_hash

pasta = os.path.dirname(os.path.abspath(__file__))
con = pymysql.connect(
    host=os.getenv("DB_HOST", "localhost"),
    user=os.getenv("DB_USER", "root"),
    password=os.getenv("DB_PASS", "99705023"),
    charset="utf8mb4",
    autocommit=True,
)
script = open(os.path.join(pasta, "schema.sql"), encoding="utf-8").read()
with con.cursor() as cur:
    for bloco in script.split(";"):
        bloco = "\n".join(l for l in bloco.splitlines() if not l.strip().startswith("--")).strip()
        if bloco:
            cur.execute(bloco)
    cur.execute("USE martbeer")
    cur.execute("INSERT INTO usuario (nome, login, senha_hash) VALUES (%s,%s,%s)",
                ("Valéria", "valeria", generate_password_hash("1234")))
con.close()
print("Banco martbeer criado.")
