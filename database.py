"""Conexão com o SQLite, criação das tabelas e dados iniciais."""
import os
import sqlite3
from contextlib import contextmanager
from pathlib import Path

CAMINHO_PADRAO = Path(__file__).with_name("conecta_esporte.db")

ESQUEMA = """
CREATE TABLE IF NOT EXISTS municipios (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL UNIQUE COLLATE NOCASE,
    uf TEXT NOT NULL DEFAULT 'SE'
);
CREATE TABLE IF NOT EXISTS modalidades (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL UNIQUE COLLATE NOCASE,
    icone TEXT NOT NULL,
    descricao TEXT NOT NULL,
    jogadores TEXT NOT NULL,
    beneficios TEXT NOT NULL,
    permite_empate INTEGER NOT NULL DEFAULT 1
);
CREATE TABLE IF NOT EXISTS usuarios (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL,
    idade INTEGER,
    email TEXT NOT NULL UNIQUE COLLATE NOCASE,
    telefone TEXT NOT NULL,
    senha_hash TEXT NOT NULL,
    municipio_id INTEGER NOT NULL REFERENCES municipios(id),
    favorita_id INTEGER REFERENCES modalidades(id),
    papel TEXT NOT NULL DEFAULT 'atleta' CHECK (papel IN ('atleta', 'organizador'))
);
CREATE TABLE IF NOT EXISTS interesses (
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    modalidade_id INTEGER NOT NULL REFERENCES modalidades(id),
    PRIMARY KEY (usuario_id, modalidade_id)
);
CREATE TABLE IF NOT EXISTS campeonatos (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL,
    modalidade_id INTEGER NOT NULL REFERENCES modalidades(id),
    municipio_id INTEGER NOT NULL REFERENCES municipios(id),
    local TEXT NOT NULL,
    data TEXT NOT NULL,
    hora TEXT NOT NULL,
    tipo TEXT NOT NULL CHECK (tipo IN ('equipe', 'individual')),
    vagas INTEGER NOT NULL CHECK (vagas >= 2)
);
CREATE TABLE IF NOT EXISTS equipes (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL UNIQUE COLLATE NOCASE,
    modalidade_id INTEGER NOT NULL REFERENCES modalidades(id),
    capitao_id INTEGER NOT NULL REFERENCES usuarios(id)
);
CREATE TABLE IF NOT EXISTS equipe_membros (
    equipe_id INTEGER NOT NULL REFERENCES equipes(id) ON DELETE CASCADE,
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    PRIMARY KEY (equipe_id, usuario_id)
);
CREATE TABLE IF NOT EXISTS inscricoes (
    id INTEGER PRIMARY KEY,
    campeonato_id INTEGER NOT NULL REFERENCES campeonatos(id) ON DELETE CASCADE,
    equipe_id INTEGER REFERENCES equipes(id),
    usuario_id INTEGER REFERENCES usuarios(id),
    CHECK ((equipe_id IS NULL) <> (usuario_id IS NULL)),
    UNIQUE (campeonato_id, equipe_id),
    UNIQUE (campeonato_id, usuario_id)
);
CREATE TABLE IF NOT EXISTS partidas (
    id INTEGER PRIMARY KEY,
    campeonato_id INTEGER NOT NULL REFERENCES campeonatos(id) ON DELETE CASCADE,
    inscricao_a INTEGER NOT NULL REFERENCES inscricoes(id),
    inscricao_b INTEGER NOT NULL REFERENCES inscricoes(id),
    placar_a INTEGER NOT NULL CHECK (placar_a >= 0),
    placar_b INTEGER NOT NULL CHECK (placar_b >= 0),
    CHECK (inscricao_a <> inscricao_b)
);
CREATE TABLE IF NOT EXISTS espacos (
    id INTEGER PRIMARY KEY,
    nome TEXT NOT NULL,
    tipo TEXT NOT NULL,
    municipio_id INTEGER NOT NULL REFERENCES municipios(id),
    endereco TEXT NOT NULL,
    abre INTEGER NOT NULL,
    fecha INTEGER NOT NULL,
    CHECK (abre >= 0 AND fecha <= 24 AND abre < fecha),
    UNIQUE (nome, municipio_id)
);
CREATE TABLE IF NOT EXISTS reservas (
    id INTEGER PRIMARY KEY,
    espaco_id INTEGER NOT NULL REFERENCES espacos(id),
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id),
    data TEXT NOT NULL,
    hora INTEGER NOT NULL,
    status TEXT NOT NULL DEFAULT 'pendente'
        CHECK (status IN ('pendente', 'aprovada', 'recusada', 'cancelada'))
);
-- Impede duas reservas ativas no mesmo espaço, dia e horário.
CREATE UNIQUE INDEX IF NOT EXISTS reserva_unica
    ON reservas (espaco_id, data, hora) WHERE status IN ('pendente', 'aprovada');
CREATE TABLE IF NOT EXISTS treinamentos (
    id INTEGER PRIMARY KEY,
    usuario_id INTEGER NOT NULL REFERENCES usuarios(id) ON DELETE CASCADE,
    modalidade_id INTEGER NOT NULL REFERENCES modalidades(id),
    data TEXT NOT NULL,
    minutos INTEGER NOT NULL CHECK (minutos BETWEEN 1 AND 300),
    observacao TEXT NOT NULL DEFAULT ''
);
"""

MUNICIPIOS = [
    "Aracaju", "Nossa Senhora do Socorro", "Lagarto", "Itabaiana", "São Cristóvão",
    "Estância", "Tobias Barreto", "Barra dos Coqueiros", "Simão Dias", "Propriá",
    "Nossa Senhora da Glória", "Itaporanga d'Ajuda",
]

# nome, ícone, descrição, jogadores, benefícios, permite empate
MODALIDADES = [
    ("Futebol", "⚽", "Duas equipes buscam marcar gols usando principalmente os pés.", "11 por equipe", "Resistência, coordenação e trabalho em equipe.", 1),
    ("Futsal", "🥅", "Futebol de quadra, rápido e com muitos toques na bola.", "5 por equipe", "Agilidade, raciocínio rápido e controle de bola.", 1),
    ("Vôlei", "🏐", "As equipes tentam fazer a bola cair na quadra adversária, por cima da rede.", "6 por equipe", "Reflexo, impulsão e cooperação.", 0),
    ("Basquete", "🏀", "O objetivo é arremessar a bola na cesta do adversário.", "5 por equipe", "Coordenação, velocidade e força nas pernas.", 0),
    ("Handebol", "🤾", "Passes com as mãos e arremessos ao gol.", "7 por equipe", "Força, agilidade e visão de jogo.", 1),
    ("Atletismo", "🏃", "Corridas, saltos e arremessos.", "Individual ou revezamento", "Condicionamento, disciplina e superação.", 1),
    ("Natação", "🏊", "Deslocamento na água em diferentes estilos.", "Individual ou revezamento", "Respiração, resistência e baixo impacto.", 1),
    ("Tênis de mesa", "🏓", "Rebatidas rápidas sobre uma mesa com rede.", "1 ou 2 por lado", "Reflexo e concentração.", 0),
    ("Judô", "🥋", "Arte marcial com quedas e imobilizações.", "Individual", "Equilíbrio, respeito e autocontrole.", 1),
]

# Espaços fictícios, apenas para demonstração.
ESPACOS_EXEMPLO = [
    ("Quadra Poliesportiva (exemplo)", "Quadra", "Aracaju", "Endereço de exemplo, 100", 8, 22),
    ("Campo Comunitário (exemplo)", "Campo", "Lagarto", "Endereço de exemplo, 200", 7, 18),
]


@contextmanager
def conectar():
    """Abre uma conexão, confirma as alterações e fecha ao final."""
    con = sqlite3.connect(os.environ.get("CONECTA_DB", CAMINHO_PADRAO), timeout=10)
    con.row_factory = sqlite3.Row
    con.execute("PRAGMA foreign_keys = ON")
    try:
        with con:
            yield con
    finally:
        con.close()


def consultar(sql, parametros=()):
    with conectar() as con:
        return [dict(linha) for linha in con.execute(sql, parametros)]


def executar(sql, parametros=()):
    with conectar() as con:
        return con.execute(sql, parametros).lastrowid


def inicializar():
    with conectar() as con:
        con.executescript(ESQUEMA)
        # Dados iniciais entram só quando o banco é novo.
        if con.execute("SELECT 1 FROM modalidades").fetchone():
            return
        con.executemany("INSERT INTO municipios (nome) VALUES (?)", [(m,) for m in MUNICIPIOS])
        con.executemany(
            "INSERT INTO modalidades (nome, icone, descricao, jogadores, beneficios, permite_empate)"
            " VALUES (?,?,?,?,?,?)", MODALIDADES)
        con.executemany(
            "INSERT INTO espacos (nome, tipo, municipio_id, endereco, abre, fecha)"
            " VALUES (?,?,(SELECT id FROM municipios WHERE nome = ?),?,?,?)", ESPACOS_EXEMPLO)
