"""
Mart Beer - Site de reservas e pedidos para retirada na loja
Python (Flask) + MySQL

Área do cliente:
  - Catálogo com estoque disponível (lê do banco)
  - Pedido para retirada (grava cliente, pedido e itens; reserva o estoque)
  - Confirmação com código de retirada
Área da loja:
  - Login do funcionário
  - Painel de pedidos por dia, com mudança de status (pronto, retirado, cancelado)
"""
import random
import string
from datetime import date, datetime
from decimal import Decimal
from functools import wraps

from flask import Flask, flash, redirect, render_template, request, session, url_for
from werkzeug.security import check_password_hash

from db import conectar
from regras import idade, validar_retirada

app = Flask(__name__)
app.secret_key = "martbeer-chave-local"


@app.template_filter("real")
def real(v):
    return f"R$ {Decimal(v):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def carregar_catalogo(cur):
    cur.execute(
        "SELECT p.*, c.nome AS categoria FROM produto p JOIN categoria c ON c.id_categoria=p.id_categoria "
        "WHERE p.ativo=1 ORDER BY c.id_categoria, p.nome"
    )
    return cur.fetchall()


def gerar_codigo(cur):
    """Gera um código de retirada de 6 caracteres que ainda não exista no banco."""
    while True:
        codigo = "".join(random.choices(string.ascii_uppercase.replace("O", "") + "23456789", k=6))
        cur.execute("SELECT 1 FROM pedido WHERE codigo_retirada=%s", (codigo,))
        if not cur.fetchone():
            return codigo


# ======================================================== ÁREA DO CLIENTE
@app.route("/")
def catalogo():
    con = conectar()
    with con.cursor() as cur:
        produtos = carregar_catalogo(cur)
    con.close()
    return render_template("catalogo.html", produtos=produtos, dados={}, qtds={})


# ---------------------------------------- FUNCIONALIDADE 1: fazer pedido
@app.route("/pedido", methods=["POST"])
def fazer_pedido():
    f = request.form
    nome = f.get("nome", "").strip()
    telefone = "".join(ch for ch in f.get("telefone", "") if ch.isdigit())
    agora = datetime.now()

    # 1) Quantidades escolhidas no catálogo (campos qtd_<id_produto>)
    qtds = {}
    for campo, valor in f.items():
        if campo.startswith("qtd_") and valor.strip() not in ("", "0"):
            try:
                qtds[int(campo[4:])] = int(valor)
            except ValueError:
                qtds[int(campo[4:])] = -1

    # 2) Validações dos dados digitados
    erros = []
    if not nome:
        erros.append("Informe o nome.")
    if len(telefone) not in (10, 11):
        erros.append("Informe um telefone com DDD (10 ou 11 dígitos).")
    try:
        nascimento = date.fromisoformat(f.get("data_nascimento", ""))
        if idade(nascimento, agora.date()) < 18:
            erros.append("Venda de bebidas somente para maiores de 18 anos.")
    except ValueError:
        erros.append("Informe a data de nascimento.")
    try:
        retirada = datetime.fromisoformat(f.get("data_hora_retirada", ""))
        erro_horario = validar_retirada(retirada, agora)
        if erro_horario:
            erros.append(erro_horario)
    except ValueError:
        erros.append("Informe a data e a hora da retirada.")
    if not qtds:
        erros.append("Escolha pelo menos um produto.")
    if any(q <= 0 for q in qtds.values()):
        erros.append("Quantidade inválida.")

    con = conectar()
    try:
        with con.cursor() as cur:
            if not erros:
                # 3) Confere o estoque com bloqueio das linhas (dois pedidos ao mesmo tempo não
                #    conseguem reservar a mesma unidade)
                itens = []
                for id_prod, qtd in qtds.items():
                    cur.execute("SELECT * FROM produto WHERE id_produto=%s AND ativo=1 FOR UPDATE", (id_prod,))
                    p = cur.fetchone()
                    if not p:
                        erros.append("Produto não encontrado.")
                    elif qtd > p["estoque"]:
                        erros.append(f"Estoque insuficiente: '{p['nome']}' tem {p['estoque']} disponível(is).")
                    else:
                        itens.append((p, qtd))

            if erros:
                con.rollback()
                for e in erros:
                    flash(e, "erro")
                produtos = carregar_catalogo(cur)
                return render_template("catalogo.html", produtos=produtos, dados=f, qtds=qtds), 400

            # 4) Cliente: reaproveita o cadastro pelo telefone
            cur.execute("SELECT id_cliente FROM cliente WHERE telefone=%s", (telefone,))
            cli = cur.fetchone()
            if cli:
                id_cliente = cli["id_cliente"]
                cur.execute("UPDATE cliente SET nome=%s WHERE id_cliente=%s", (nome, id_cliente))
            else:
                cur.execute("INSERT INTO cliente (nome, telefone, data_nascimento) VALUES (%s,%s,%s)",
                            (nome, telefone, nascimento))
                id_cliente = cur.lastrowid

            # 5) Grava o pedido, os itens e reserva (baixa) o estoque
            total = sum(p["preco"] * q for p, q in itens)
            codigo = gerar_codigo(cur)
            cur.execute(
                "INSERT INTO pedido (codigo_retirada, id_cliente, data_pedido, data_hora_retirada, valor_total, observacao) "
                "VALUES (%s,%s,%s,%s,%s,%s)",
                (codigo, id_cliente, agora, retirada, total, f.get("observacao", "").strip() or None),
            )
            id_pedido = cur.lastrowid
            for p, q in itens:
                cur.execute(
                    "INSERT INTO item_pedido (id_pedido, id_produto, quantidade, preco_unitario, subtotal) "
                    "VALUES (%s,%s,%s,%s,%s)",
                    (id_pedido, p["id_produto"], q, p["preco"], p["preco"] * q),
                )
                cur.execute("UPDATE produto SET estoque = estoque - %s WHERE id_produto=%s", (q, p["id_produto"]))
        con.commit()
    finally:
        con.close()
    return redirect(url_for("confirmacao", codigo=codigo))


@app.route("/pedido/<codigo>")
def confirmacao(codigo):
    con = conectar()
    with con.cursor() as cur:
        cur.execute(
            "SELECT pe.*, c.nome, c.telefone FROM pedido pe JOIN cliente c ON c.id_cliente=pe.id_cliente "
            "WHERE pe.codigo_retirada=%s", (codigo,))
        pedido = cur.fetchone()
        itens = []
        if pedido:
            cur.execute(
                "SELECT i.*, p.nome FROM item_pedido i JOIN produto p ON p.id_produto=i.id_produto WHERE i.id_pedido=%s",
                (pedido["id_pedido"],))
            itens = cur.fetchall()
    con.close()
    if not pedido:
        return "Pedido não encontrado", 404
    return render_template("confirmacao.html", pedido=pedido, itens=itens)


# =========================================================== ÁREA DA LOJA
def somente_loja(func):
    @wraps(func)
    def interna(*a, **k):
        if "id_usuario" not in session:
            return redirect(url_for("login_loja"))
        return func(*a, **k)
    return interna


@app.route("/loja/login", methods=["GET", "POST"])
def login_loja():
    if request.method == "POST":
        con = conectar()
        with con.cursor() as cur:
            cur.execute("SELECT * FROM usuario WHERE login=%s", (request.form.get("login"),))
            u = cur.fetchone()
        con.close()
        if u and check_password_hash(u["senha_hash"], request.form.get("senha", "")):
            session["id_usuario"], session["usuario"] = u["id_usuario"], u["nome"]
            return redirect(url_for("painel"))
        flash("Login ou senha inválidos.", "erro")
    return render_template("login.html")


@app.route("/loja/sair")
def sair_loja():
    session.clear()
    return redirect(url_for("login_loja"))


# --------------------------- FUNCIONALIDADE 2: painel de pedidos da loja
@app.route("/loja")
@somente_loja
def painel():
    dia = request.args.get("dia") or date.today().isoformat()
    con = conectar()
    with con.cursor() as cur:
        cur.execute(
            "SELECT pe.*, c.nome, c.telefone FROM pedido pe JOIN cliente c ON c.id_cliente=pe.id_cliente "
            "WHERE DATE(pe.data_hora_retirada)=%s ORDER BY pe.data_hora_retirada", (dia,))
        pedidos = cur.fetchall()
        for pe in pedidos:
            cur.execute(
                "SELECT i.quantidade, p.nome FROM item_pedido i JOIN produto p ON p.id_produto=i.id_produto "
                "WHERE i.id_pedido=%s", (pe["id_pedido"],))
            pe["itens"] = cur.fetchall()
    con.close()
    contagem = {s: sum(1 for p in pedidos if p["status"] == s) for s in ("RESERVADO", "PRONTO", "RETIRADO", "CANCELADO")}
    return render_template("painel.html", pedidos=pedidos, dia=dia, contagem=contagem)


# Transições permitidas entre status
TRANSICOES = {
    "RESERVADO": {"PRONTO", "CANCELADO"},
    "PRONTO": {"RETIRADO", "CANCELADO"},
}


@app.route("/loja/pedido/<int:id_pedido>/status", methods=["POST"])
@somente_loja
def mudar_status(id_pedido):
    novo = request.form.get("status")
    con = conectar()
    try:
        with con.cursor() as cur:
            cur.execute("SELECT * FROM pedido WHERE id_pedido=%s FOR UPDATE", (id_pedido,))
            pe = cur.fetchone()
            if not pe or novo not in TRANSICOES.get(pe["status"], set()):
                flash("Mudança de status não permitida.", "erro")
            else:
                cur.execute("UPDATE pedido SET status=%s WHERE id_pedido=%s", (novo, id_pedido))
                if novo == "CANCELADO":
                    # Devolve ao estoque o que estava reservado
                    cur.execute(
                        "UPDATE produto p JOIN item_pedido i ON i.id_produto=p.id_produto "
                        "SET p.estoque = p.estoque + i.quantidade WHERE i.id_pedido=%s", (id_pedido,))
                con.commit()
                flash(f"Pedido {pe['codigo_retirada']} alterado para {novo}.", "ok")
    finally:
        con.close()
    return redirect(url_for("painel", dia=request.form.get("dia")))


if __name__ == "__main__":
    app.run(debug=True, port=5002)
