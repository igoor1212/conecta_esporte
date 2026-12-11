"""Campeonatos, equipes, inscrições, resultados e classificação."""
import sqlite3
from datetime import date

from database import conectar, consultar, executar


def criar(nome, modalidade_id, municipio_id, local, data, hora, tipo, vagas):
    nome, local = nome.strip(), local.strip()
    if len(nome) < 3 or len(local) < 3:
        raise ValueError("Preencha o nome e o local do campeonato.")
    if data < date.today():
        raise ValueError("A data do campeonato não pode estar no passado.")
    return executar(
        "INSERT INTO campeonatos (nome, modalidade_id, municipio_id, local, data, hora,"
        " tipo, vagas) VALUES (?,?,?,?,?,?,?,?)",
        (nome, modalidade_id, municipio_id, local, data.isoformat(), hora, tipo, vagas))


def listar(municipio_id=None):
    return consultar(
        "SELECT c.*, m.nome AS modalidade, m.icone, m.permite_empate, mu.nome AS municipio,"
        " (SELECT COUNT(*) FROM inscricoes i WHERE i.campeonato_id = c.id) AS inscritos"
        " FROM campeonatos c JOIN modalidades m ON m.id = c.modalidade_id"
        " JOIN municipios mu ON mu.id = c.municipio_id"
        " WHERE ? IS NULL OR c.municipio_id = ? ORDER BY c.data, c.hora",
        (municipio_id, municipio_id))


def criar_equipe(nome, modalidade_id, capitao_id):
    nome = " ".join(nome.split())
    if not 3 <= len(nome) <= 40:
        raise ValueError("O nome da equipe deve ter de 3 a 40 caracteres.")
    try:
        with conectar() as con:
            equipe = con.execute(
                "INSERT INTO equipes (nome, modalidade_id, capitao_id) VALUES (?,?,?)",
                (nome, modalidade_id, capitao_id)).lastrowid
            con.execute("INSERT INTO equipe_membros VALUES (?, ?)", (equipe, capitao_id))
            return equipe
    except sqlite3.IntegrityError:
        raise ValueError("Já existe uma equipe com esse nome.")


def entrar_equipe(equipe_id, usuario_id):
    try:
        executar("INSERT INTO equipe_membros VALUES (?, ?)", (equipe_id, usuario_id))
    except sqlite3.IntegrityError:
        raise ValueError("Você já faz parte dessa equipe.")


def listar_equipes():
    return consultar(
        "SELECT e.*, m.nome AS modalidade, u.nome AS capitao,"
        " (SELECT COUNT(*) FROM equipe_membros x WHERE x.equipe_id = e.id) AS membros"
        " FROM equipes e JOIN modalidades m ON m.id = e.modalidade_id"
        " JOIN usuarios u ON u.id = e.capitao_id ORDER BY e.nome")


def inscrever(campeonato_id, usuario_id=None, equipe_id=None):
    """Inscreve um atleta (individual) ou uma equipe."""
    try:
        with conectar() as con:
            con.execute("BEGIN IMMEDIATE")  # evita ultrapassar o número de vagas
            camp = con.execute("SELECT * FROM campeonatos WHERE id=?", (campeonato_id,)).fetchone()
            if camp["data"] < date.today().isoformat():
                raise ValueError("As inscrições deste campeonato estão encerradas.")
            if (camp["tipo"] == "equipe") != (equipe_id is not None):
                raise ValueError("Tipo de inscrição incompatível com o campeonato.")
            if equipe_id is not None:
                equipe = con.execute("SELECT * FROM equipes WHERE id=?", (equipe_id,)).fetchone()
                if equipe["modalidade_id"] != camp["modalidade_id"]:
                    raise ValueError("A equipe é de outra modalidade.")
            total = con.execute("SELECT COUNT(*) FROM inscricoes WHERE campeonato_id=?",
                                (campeonato_id,)).fetchone()[0]
            if total >= camp["vagas"]:
                raise ValueError("Não há mais vagas.")
            con.execute(
                "INSERT INTO inscricoes (campeonato_id, usuario_id, equipe_id) VALUES (?,?,?)",
                (campeonato_id, usuario_id, equipe_id))
    except sqlite3.IntegrityError:
        raise ValueError("Essa inscrição já foi feita.")


def inscritos(campeonato_id):
    return consultar(
        "SELECT i.id, COALESCE(e.nome, u.nome) AS nome FROM inscricoes i"
        " LEFT JOIN equipes e ON e.id = i.equipe_id"
        " LEFT JOIN usuarios u ON u.id = i.usuario_id"
        " WHERE i.campeonato_id = ? ORDER BY i.id", (campeonato_id,))


def registrar_resultado(campeonato_id, a, b, placar_a, placar_b):
    if a == b:
        raise ValueError("Escolha dois participantes diferentes.")
    validos = {i["id"] for i in inscritos(campeonato_id)}
    if a not in validos or b not in validos:
        raise ValueError("Participante não inscrito neste campeonato.")
    camp = consultar(
        "SELECT m.permite_empate FROM campeonatos c JOIN modalidades m"
        " ON m.id = c.modalidade_id WHERE c.id = ?", (campeonato_id,))[0]
    if placar_a == placar_b and not camp["permite_empate"]:
        raise ValueError("Essa modalidade não permite empate.")
    return executar(
        "INSERT INTO partidas (campeonato_id, inscricao_a, inscricao_b, placar_a, placar_b)"
        " VALUES (?,?,?,?,?)", (campeonato_id, a, b, placar_a, placar_b))


def resultados(campeonato_id):
    nomes = {i["id"]: i["nome"] for i in inscritos(campeonato_id)}
    return [{"id": p["id"], "Participante A": nomes[p["inscricao_a"]],
             "Placar": f'{p["placar_a"]} x {p["placar_b"]}',
             "Participante B": nomes[p["inscricao_b"]]}
            for p in consultar("SELECT * FROM partidas WHERE campeonato_id=? ORDER BY id",
                               (campeonato_id,))]


def apagar_resultado(partida_id):
    executar("DELETE FROM partidas WHERE id = ?", (partida_id,))


def classificacao(campeonato_id):
    """Vitória vale 3 pontos e empate 1. Desempate: vitórias, saldo, pontos feitos."""
    tabela = {i["id"]: {"Nome": i["nome"], "Pontos": 0, "Jogos": 0, "Vitórias": 0,
                        "Empates": 0, "Derrotas": 0, "Pró": 0, "Contra": 0, "Saldo": 0}
              for i in inscritos(campeonato_id)}
    for p in consultar("SELECT * FROM partidas WHERE campeonato_id=?", (campeonato_id,)):
        for quem, pro, contra in ((p["inscricao_a"], p["placar_a"], p["placar_b"]),
                                  (p["inscricao_b"], p["placar_b"], p["placar_a"])):
            t = tabela[quem]
            t["Jogos"] += 1
            t["Pró"] += pro
            t["Contra"] += contra
            t["Saldo"] += pro - contra
            if pro > contra:
                t["Vitórias"] += 1
                t["Pontos"] += 3
            elif pro == contra:
                t["Empates"] += 1
                t["Pontos"] += 1
            else:
                t["Derrotas"] += 1
    return sorted(tabela.values(),
                  key=lambda t: (-t["Pontos"], -t["Vitórias"], -t["Saldo"], -t["Pró"], t["Nome"]))
