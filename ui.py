"""Estilo e componentes reutilizados pelas telas."""
import re
from datetime import date

import streamlit as st

from database import consultar

LOGO = """<svg width="72" height="72" viewBox="0 0 72 72" role="img" aria-label="Conecta Esporte">
<circle cx="36" cy="36" r="34" fill="#ffffff"/>
<circle cx="25" cy="42" r="12" fill="#0B5ED7"/><circle cx="48" cy="28" r="12" fill="#0A8F5B"/>
<path d="M25 42 L48 28" stroke="#0B2545" stroke-width="5" stroke-linecap="round"/></svg>"""

CSS = """<style>
.topo {display:flex; gap:1rem; align-items:center; padding:1.4rem; border-radius:18px;
       background:linear-gradient(120deg,#0B5ED7,#0A8F5B); margin-bottom:1rem;}
.topo h1, .topo p {color:#fff; margin:0; padding:0;}
.stButton button, .stFormSubmitButton button {border-radius:999px; font-weight:600;}
</style>"""


def cabecalho():
    st.markdown(CSS, unsafe_allow_html=True)
    st.markdown(f'<div class="topo">{LOGO}<div><h1>Conecta Esporte</h1>'
                '<p>Seu próximo jogo começa aqui, em Sergipe.</p></div></div>',
                unsafe_allow_html=True)


def texto(valor):
    """Neutraliza formatação Markdown em textos digitados por usuários."""
    return re.sub(r"([\\`*_{}\[\]<>#|~$:!])", r"\\\1", str(valor))


def data_br(iso):
    return date.fromisoformat(iso).strftime("%d/%m/%Y")


def avisar(mensagem):
    """Guarda a mensagem de sucesso e recarrega a tela."""
    st.session_state["aviso"] = mensagem
    st.rerun()


def mostrar_aviso():
    if "aviso" in st.session_state:
        st.success(st.session_state.pop("aviso"))


def tentar(acao, mensagem):
    """Executa uma ação, mostrando erro de validação ou mensagem de sucesso."""
    try:
        acao()
    except ValueError as erro:
        st.error(str(erro))
    else:
        avisar(mensagem)


def opcoes(tabela):
    """Devolve {id: nome} das tabelas de apoio."""
    assert tabela in ("municipios", "modalidades")
    return {r["id"]: r["nome"] for r in consultar(f"SELECT id, nome FROM {tabela} ORDER BY nome")}


def escolher(rotulo, itens, **kwargs):
    """Selectbox que mostra o nome e devolve o id."""
    return st.selectbox(rotulo, list(itens), format_func=lambda i: itens[i], **kwargs)


def ir_para(pagina):
    st.session_state["pagina"] = pagina
