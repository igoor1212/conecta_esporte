"""Conecta Esporte - ponto de entrada. Execute com: streamlit run app.py"""
import streamlit as st

import database
import ui
from servicos import usuarios
from telas import campeonatos, conta, inicio, modalidades, reservas, saude, treinos

PAGINAS = {
    "🏠 Início": inicio.mostrar,
    "👤 Minha conta": conta.mostrar,
    "⚽ Modalidades": modalidades.mostrar,
    "🏆 Campeonatos": campeonatos.meostrar,
    "📅 Reservas": reservas.mostrar,
    "💪 Treinamentos": treinos.mostrar,a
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
