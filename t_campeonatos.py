from datetime import date, time

import pandas as pd
import streamlit as st

import ui
import s_campeonatos as campeonatos


def mostrar(usuario):
    st.header("Campeonatos")
    organizador = bool(usuario) and usuario["papel"] == "organizador"
    nomes = ["Campeonatos", "Equipes"] + (["Criar campeonato"] if organizador else [])
    abas = st.tabs(nomes)
    with abas[0]:
        _listar(usuario, organizador)
    with abas[1]:
        _equipes(usuario)
    if organizador:
        with abas[2]:
            _criar()


def _listar(usuario, organizador):
    cidade = ui.escolher("Filtrar por município", {None: "Todos", **ui.opcoes("municipios")},
                         key="filtro_camp")
    lista = {c["id"]: c for c in campeonatos.listar(cidade)}
    if not lista:
        st.info("Nenhum campeonato cadastrado.")
        return
    cid = ui.escolher("Campeonato", {i: f"{c['icone']} {c['nome']} - {ui.data_br(c['data'])}"
                                     for i, c in lista.items()})
    c = lista[cid]
    st.write(f"**{c['modalidade']}** · {ui.data_br(c['data'])} às {c['hora']} · "
             f"{ui.texto(c['local'])}, {c['municipio']} · {c['inscritos']}/{c['vagas']} vagas")

    if c["data"] < date.today().isoformat():
        st.caption("Inscrições encerradas.")
    elif not usuario:
        st.info("Faça login para se inscrever.")
    elif usuario["papel"] == "atleta":
        _inscricao(usuario, c)

    st.subheader("Inscritos")
    participantes = campeonatos.inscritos(cid)
    if participantes:
        st.dataframe(pd.DataFrame({"Nome": [p["nome"] for p in participantes]}), hide_index=True)
        st.subheader("Classificação")
        st.dataframe(pd.DataFrame(campeonatos.classificacao(cid)), hide_index=True)
    else:
        st.caption("Ainda não há inscritos.")

    jogos = campeonatos.resultados(cid)
    if jogos:
        st.subheader("Resultados")
        st.dataframe(pd.DataFrame(jogos).drop(columns="id"), hide_index=True)
    if organizador and len(participantes) >= 2:
        _resultados(cid, participantes, jogos)


def _inscricao(usuario, c):
    if c["tipo"] == "individual":
        if st.button("Quero me inscrever", type="primary"):
            ui.tentar(lambda: campeonatos.inscrever(c["id"], usuario_id=usuario["id"]),
                      "Inscrição realizada!")
        return
    minhas = {e["id"]: e["nome"] for e in campeonatos.listar_equipes()
              if e["capitao_id"] == usuario["id"] and e["modalidade_id"] == c["modalidade_id"]}
    if not minhas:
        st.info(f"Para inscrever, crie uma equipe de {c['modalidade']} na aba Equipes. "
                "Só o capitão faz a inscrição.")
        return
    equipe = ui.escolher("Sua equipe", minhas)
    if st.button("Inscrever equipe", type="primary"):
        ui.tentar(lambda: campeonatos.inscrever(c["id"], equipe_id=equipe), "Equipe inscrita!")


def _resultados(cid, participantes, jogos):
    nomes = {p["id"]: p["nome"] for p in participantes}
    with st.expander("Lançar ou apagar resultados"):
        with st.form("resultado"):
            a = ui.escolher("Participante A", nomes)
            pa = st.number_input("Placar A", 0, 300, 0)
            b = ui.escolher("Participante B", nomes, index=1)
            pb = st.number_input("Placar B", 0, 300, 0)
            if st.form_submit_button("Salvar resultado"):
                ui.tentar(lambda: campeonatos.registrar_resultado(cid, a, b, pa, pb),
                          "Resultado salvo!")
        if jogos:
            partida = ui.escolher("Resultado lançado errado", {
                j["id"]: f"{j['Participante A']} {j['Placar']} {j['Participante B']}"
                for j in jogos})
            if st.button("Apagar resultado"):
                campeonatos.apagar_resultado(partida)
                ui.avisar("Resultado apagado.")


def _equipes(usuario):
    equipes = campeonatos.listar_equipes()
    if equipes:
        st.dataframe(pd.DataFrame([{"Equipe": e["nome"], "Modalidade": e["modalidade"],
                                    "Capitão": e["capitao"], "Membros": e["membros"]}
                                   for e in equipes]), hide_index=True)
    else:
        st.caption("Nenhuma equipe criada.")
    if not usuario or usuario["papel"] != "atleta":
        st.info("Entre com uma conta de atleta para criar ou participar de equipes.")
        return
    with st.form("nova_equipe"):
        nome = st.text_input("Nome da nova equipe")
        modalidade = ui.escolher("Modalidade", ui.opcoes("modalidades"), key="mod_equipe")
        if st.form_submit_button("Criar equipe"):
            ui.tentar(lambda: campeonatos.criar_equipe(nome, modalidade, usuario["id"]),
                      "Equipe criada! Você é o capitão.")
    if equipes:
        alvo = ui.escolher("Entrar em uma equipe",
                           {e["id"]: f"{e['nome']} ({e['modalidade']})" for e in equipes})
        if st.button("Participar"):
            ui.tentar(lambda: campeonatos.entrar_equipe(alvo, usuario["id"]),
                      "Você entrou na equipe!")


def _criar():
    with st.form("novo_campeonato"):
        nome = st.text_input("Nome do campeonato")
        modalidade = ui.escolher("Modalidade", ui.opcoes("modalidades"), key="mod_camp")
        cidade = ui.escolher("Município", ui.opcoes("municipios"), key="cid_camp")
        local = st.text_input("Local")
        dia = st.date_input("Data", min_value=date.today(), format="DD/MM/YYYY")
        hora = st.time_input("Horário", time(9, 0))
        tipo = ui.escolher("Inscrição", {"equipe": "Por equipes", "individual": "Individual"})
        vagas = st.number_input("Vagas (equipes ou atletas)", 2, 128, 8)
        if st.form_submit_button("Criar", type="primary"):
            ui.tentar(lambda: campeonatos.criar(
                nome, modalidade, cidade, local, dia, hora.strftime("%H:%M"), tipo, vagas),
                "Campeonato criado!")
