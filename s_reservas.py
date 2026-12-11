"""Espaços esportivos e reservas."""
import sqlite3
from datetime import date, datetime

from database import consultar, executar


def cadastrar_espaco(nome, tipo, municipio_id, endereco, abre, fecha):
    nome, endereco = nome.strip(), endereco.strip()
    if len(nome) < 3 or len(endereco) < 3:
        raise ValueError("Preencha o nome e o endereço.")
    if not 0 <= abre < fecha <= 24:
        raise ValueError("O horário de abertura deve ser antes do fechamento.")
    try:
        return executar(
            "INSERT INTO espacos (nome, tipo, municipio_id, endereco, abre, fecha)"
            " VALUES (?,?,?,?,?,?)", (nome, tipo, municipio_id, endereco, abre, fecha))
    except sqlite3.IntegrityError:
        raise ValueError("Esse espaço já está cadastrado no município.")


def listar_espacos(municipio_id=None):
    return consultar(
        "SELECT e.*, m.nome AS municipio FROM espacos e JOIN municipios m"
        " ON m.id = e.municipio_id WHERE ? IS NULL OR e.municipio_id = ? ORDER BY e.nome",
        (municipio_id, municipio_id))


def horarios_livres(espaco_id, dia):
    espaco = consultar("SELECT * FROM espacos WHERE id=?", (espaco_id,))[0]
    ocupados = {r["hora"] for r in consultar(
        "SELECT hora FROM reservas WHERE espaco_id=? AND data=?"
        " AND status IN ('pendente','aprovada')", (espaco_id, dia.isoformat()))}
    agora = datetime.now()
    if dia < agora.date():
        return []
    return [h for h in range(espaco["abre"], espaco["fecha"])
            if h not in ocupados and (dia > agora.date() or h > agora.hour)]


def solicitar(espaco_id, usuario_id, dia, hora):
    if dia < date.today() or hora not in horarios_livres(espaco_id, dia):
        raise ValueError("Esse horário não está disponível.")
    try:
        return executar("INSERT INTO reservas (espaco_id, usuario_id, data, hora) VALUES (?,?,?,?)",
                        (espaco_id, usuario_id, dia.isoformat(), hora))
    except sqlite3.IntegrityError:  # outra pessoa reservou no mesmo instante
        raise ValueError("Esse horário acabou de ser reservado.")


def listar_reservas(usuario_id=None, status=None):
    return consultar(
        "SELECT r.*, e.nome AS espaco, u.nome AS usuario, u.telefone FROM reservas r"
        " JOIN espacos e ON e.id = r.espaco_id JOIN usuarios u ON u.id = r.usuario_id"
        " WHERE (? IS NULL OR r.usuario_id = ?) AND (? IS NULL OR r.status = ?)"
        " ORDER BY r.data, r.hora", (usuario_id, usuario_id, status, status))


def decidir(reserva_id, aprovar):
    executar("UPDATE reservas SET status=? WHERE id=? AND status='pendente'",
             ("aprovada" if aprovar else "recusada", reserva_id))


def cancelar(reserva_id, usuario_id):
    executar("UPDATE reservas SET status='cancelada' WHERE id=? AND usuario_id=?"
             " AND status IN ('pendente','aprovada')", (reserva_id, usuario_id))
