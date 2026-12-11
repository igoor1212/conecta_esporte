"""Registro e resumo dos treinos."""
from datetime import date, timedelta

from database import consultar, executar


def registrar(usuario_id, modalidade_id, dia, minutos, observacao=""):
    if dia > date.today():
        raise ValueError("Não é possível registrar um treino no futuro.")
    if not 1 <= minutos <= 300:
        raise ValueError("A duração deve ficar entre 1 e 300 minutos.")
    return executar(
        "INSERT INTO treinamentos (usuario_id, modalidade_id, data, minutos, observacao)"
        " VALUES (?,?,?,?,?)",
        (usuario_id, modalidade_id, dia.isoformat(), minutos, observacao.strip()[:200]))


def historico(usuario_id):
    return consultar(
        "SELECT t.*, m.nome AS modalidade FROM treinamentos t JOIN modalidades m"
        " ON m.id = t.modalidade_id WHERE t.usuario_id = ? ORDER BY t.data DESC, t.id DESC",
        (usuario_id,))


def apagar(treino_id, usuario_id):
    executar("DELETE FROM treinamentos WHERE id=? AND usuario_id=?", (treino_id, usuario_id))


def resumo(usuario_id):
    treinos = historico(usuario_id)
    segunda = date.today() - timedelta(days=date.today().weekday())
    return {
        "total": len(treinos),
        "minutos": sum(t["minutos"] for t in treinos),
        "dias_na_semana": len({t["data"] for t in treinos if t["data"] >= segunda.isoformat()}),
    }
