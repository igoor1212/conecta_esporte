"""Conecta Esporte - ponto de entrada. Execute com: streamlit run app.py"""
import streamlit as st

import database
import ui
import s_usuarios as usuarios
import t_campeonatos as campeonatos
import t_conta as conta
import t_inicio as inicio
import t_modalidades as modalidades
import t_reservas as reservas
import t_saude as saude
import t_treinos as treinos

PAGINAS = {
    "🏠 Início": inicio.mostrar,
    "👤 Minha conta": conta.mostrar,
    "⚽ Modalidades": modalidades.mostrar,
    "🏆 Campeonatos": campeonatos.mostrar,
    "📅 Reservas": reservas.mostrar,
    "💪 Treinamentos": treinos.mostrar,
    "🥗 Dicas de saúde": saude.mostrar,
}


def criar_organizador_online():
    """Na publicação online, cria o organizador a partir dos Secrets do Streamlit."""
    try:
        dados = dict(st.secrets["organizador"])
    except (KeyError, FileNotFoundError):
        return
    if not database.consultar("SELECT 1 FROM usuarios WHERE email = ?", (dados["email"],)):
        usuarios.cadastrar(dados["nome"], None, dados["email"], dados["telefone"],
                           dados["senha"], 1, [], papel="organizador")


def main():
    st.set_page_config(page_title="Conecta Esporte", page_icon="🏅", layout="wide")
    database.inicializar()
    criar_organizador_online()
    uid = st.session_state.get("usuario_id")
    usuario = usuarios.buscar(uid) if uid else None

    with st.sidebar:
        st.title("🏅 Menu")
        pagina = st.radio("Navegação", list(PAGINAS), key="pagina", label_visibility="collapsed")
        if usuario:
            st.caption(f"Conectado: {ui.texto(usuario['nome'])}")
            if st.button("Sair"):
                st.session_state.clear()
                st.rerun()

    ui.cabecalho()
    ui.mostrar_aviso()
    PAGINAS[pagina](usuario)


main()
