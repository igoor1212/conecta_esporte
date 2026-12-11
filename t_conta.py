import streamlit as st

import ui
import s_usuarios as usuarios


def mostrar(usuario):
    if usuario:
        _editar(usuario)
        return
    entrar, cadastrar = st.tabs(["Login", "Cadastro"])
    with entrar:
        with st.form("login"):
            email = st.text_input("E-mail", key="login_email")
            senha = st.text_input("Senha", type="password", key="login_senha")
            if st.form_submit_button("Entrar", type="primary"):
                def acao():
                    st.session_state["usuario_id"] = usuarios.autenticar(email, senha)
                ui.tentar(acao, "Login realizado!")
    with cadastrar:
        _cadastro()


def _cadastro():
    municipios, esportes = ui.opcoes("municipios"), ui.opcoes("modalidades")
    with st.form("cadastro"):
        nome = st.text_input("Nome completo")
        idade = st.number_input("Idade", usuarios.IDADE_MIN, usuarios.IDADE_MAX, 14)
        email = st.text_input("E-mail")
        telefone = st.text_input("Telefone com DDD", placeholder="(79) 90000-0000")
        senha = st.text_input("Crie uma senha", type="password")
        municipio = ui.escolher("Município", municipios)
        interesses = st.multiselect("Esportes de interesse", list(esportes),
                                    format_func=lambda i: esportes[i])
        autorizado = st.checkbox("Se tenho menos de 18 anos, meu responsável autorizou este "
                                 "cadastro e o uso dos meus dados no Conecta Esporte.")
        if st.form_submit_button("Criar conta", type="primary"):
            if idade < 18 and not autorizado:
                st.error("Peça a autorização do seu responsável para continuar.")
                return

            def acao():
                st.session_state["usuario_id"] = usuarios.cadastrar(
                    nome, idade, email, telefone, senha, municipio, interesses)
            ui.tentar(acao, "Conta criada. Bem-vindo(a)!")


def _editar(usuario):
    st.subheader("Meus dados")
    municipios, esportes = ui.opcoes("municipios"), ui.opcoes("modalidades")
    with st.form("editar"):
        nome = st.text_input("Nome completo", usuario["nome"])
        idade = usuario["idade"]
        if usuario["papel"] == "atleta":
            idade = st.number_input("Idade", usuarios.IDADE_MIN, usuarios.IDADE_MAX, idade)
        email = st.text_input("E-mail", usuario["email"])
        telefone = st.text_input("Telefone", usuario["telefone"])
        municipio = ui.escolher("Município", municipios,
                                index=list(municipios).index(usuario["municipio_id"]))
        interesses = st.multiselect("Esportes de interesse", list(esportes),
                                    default=usuario["interesses"],
                                    format_func=lambda i: esportes[i])
        favoritas = {None: "Nenhuma", **esportes}
        favorita = ui.escolher("Modalidade favorita", favoritas,
                               index=list(favoritas).index(usuario["favorita_id"]))
        senha = st.text_input("Nova senha (deixe vazio para manter)", type="password")
        if st.form_submit_button("Salvar", type="primary"):
            ui.tentar(lambda: usuarios.atualizar(
                usuario["id"], nome, idade, email, telefone, municipio, interesses,
                favorita, senha), "Dados atualizados!")
