"""Cadastro, login e edição de perfil."""
import hashlib
import hmac
import os
import re
import sqlite3

from database import conectar, consultar

IDADE_MIN, IDADE_MAX = 10, 19


def gerar_hash(senha):
    sal = os.urandom(16)
    chave = hashlib.pbkdf2_hmac("sha256", senha.encode(), sal, 200_000)
    return f"{sal.hex()}:{chave.hex()}"


def conferir_senha(senha, guardado):
    sal, chave = guardado.split(":")
    nova = hashlib.pbkdf2_hmac("sha256", senha.encode(), bytes.fromhex(sal), 200_000)
    return hmac.compare_digest(nova.hex(), chave)


def validar(nome, idade, email, telefone, senha=None, atleta=True):
    """Devolve os dados limpos ou lança ValueError com a mensagem para a tela."""
    nome, email = " ".join(nome.split()), email.strip().lower()
    telefone = re.sub(r"\D", "", telefone)
    if not 3 <= len(nome) <= 80:
        raise ValueError("Informe o nome completo (3 a 80 letras).")
    if atleta and not IDADE_MIN <= idade <= IDADE_MAX:
        raise ValueError(f"A idade deve estar entre {IDADE_MIN} e {IDADE_MAX} anos.")
    if not re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", email):
        raise ValueError("E-mail inválido.")
    if len(telefone) not in (10, 11):
        raise ValueError("Telefone inválido. Informe DDD + número.")
    if senha is not None and len(senha) < 6:
        raise ValueError("A senha precisa ter pelo menos 6 caracteres.")
    return nome, email, telefone


def _salvar_interesses(con, usuario_id, interesses):
    con.execute("DELETE FROM interesses WHERE usuario_id = ?", (usuario_id,))
    con.executemany("INSERT INTO interesses VALUES (?, ?)",
                    [(usuario_id, m) for m in set(interesses)])


def cadastrar(nome, idade, email, telefone, senha, municipio_id, interesses,
              favorita_id=None, papel="atleta"):
    atleta = papel == "atleta"
    nome, email, telefone = validar(nome, idade, email, telefone, senha, atleta)
    if atleta and not interesses:
        raise ValueError("Escolha pelo menos um esporte de interesse.")
    try:
        with conectar() as con:
            novo = con.execute(
                "INSERT INTO usuarios (nome, idade, email, telefone, senha_hash,"
                " municipio_id, favorita_id, papel) VALUES (?,?,?,?,?,?,?,?)",
                (nome, idade, email, telefone, gerar_hash(senha), municipio_id,
                 favorita_id, papel)).lastrowid
            _salvar_interesses(con, novo, interesses)
            return novo
    except sqlite3.IntegrityError:
        raise ValueError("Já existe uma conta com esse e-mail.")


def autenticar(email, senha):
    linhas = consultar("SELECT * FROM usuarios WHERE email = ?", (email.strip(),))
    if linhas and conferir_senha(senha, linhas[0]["senha_hash"]):
        return linhas[0]["id"]
    raise ValueError("E-mail ou senha incorretos.")


def buscar(usuario_id):
    linhas = consultar("SELECT * FROM usuarios WHERE id = ?", (usuario_id,))
    if not linhas:
        return None
    usuario = linhas[0]
    usuario.pop("senha_hash")
    usuario["interesses"] = [i["modalidade_id"] for i in consultar(
        "SELECT modalidade_id FROM interesses WHERE usuario_id = ?", (usuario_id,))]
    return usuario


def atualizar(usuario_id, nome, idade, email, telefone, municipio_id, interesses,
              favorita_id, nova_senha=""):
    atleta = buscar(usuario_id)["papel"] == "atleta"
    nome, email, telefone = validar(nome, idade, email, telefone, nova_senha or None, atleta)
    try:
        with conectar() as con:
            con.execute(
                "UPDATE usuarios SET nome=?, idade=?, email=?, telefone=?, municipio_id=?,"
                " favorita_id=? WHERE id=?",
                (nome, idade, email, telefone, municipio_id, favorita_id, usuario_id))
            if nova_senha:
                con.execute("UPDATE usuarios SET senha_hash=? WHERE id=?",
                            (gerar_hash(nova_senha), usuario_id))
            _salvar_interesses(con, usuario_id, interesses)
    except sqlite3.IntegrityError:
        raise ValueError("Já existe uma conta com esse e-mail.")


def definir_favorita(usuario_id, modalidade_id):
    with conectar() as con:
        con.execute("UPDATE usuarios SET favorita_id=? WHERE id=?", (modalidade_id, usuario_id))
        con.execute("INSERT OR IGNORE INTO interesses VALUES (?, ?)", (usuario_id, modalidade_id))
