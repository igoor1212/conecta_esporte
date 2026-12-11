from datetime import date

import pandas as pd
import streamlit as st

import ui
import s_treinos as treinos


def mostrar(usuario):
    st.header("Meus treinamentos")
    if not usuario:
        st.info("Faça login para registrar seus treinos.")
        return
    r = treinos.resumo(usuario["id"])
    a, b, c = st.columns(3)
    a.metric("Treinos realizados", r["total"])
    b.metric("Minutos acumulados", r["minutos"])
    c.metric("Dias ativos nesta semana", r["dias_na_semana"])
    st.progress(min(r["dias_na_semana"] / 5, 1.0), text="Meta: 5 dias ativos por semana")

    with st.form("treino", clear_on_submit=True):
        modalidade = ui.escolher("Modalidade", ui.opcoes("modalidades"))
        dia = st.date_input("Data", max_value=date.today(), format="DD/MM/YYYY")
        minutos = st.number_input("Duração (minutos)", 1, 300, 60)
        nota = st.text_input("Observação (opcional)", max_chars=200)
        if st.form_submit_button("Registrar treino", type="primary"):
            ui.tentar(lambda: treinos.registrar(usuario["id"], modalidade, dia, minutos, nota),
                      "Treino registrado. Mandou bem! 💪")

    lista = treinos.historico(usuario["id"])
    if not lista:
        st.caption("Seu histórico aparecerá aqui.")
        return
    tabela = pd.DataFrame(lista)
    st.subheader("Minutos por modalidade")
    st.bar_chart(tabela.groupby("modalidade")["minutos"].sum())
    st.subheader("Histórico")
    st.dataframe(pd.DataFrame([{"Data": ui.data_br(t["data"]), "Modalidade": t["modalidade"],
                                "Minutos": t["minutos"], "Observação": t["observacao"]}
                               for t in lista]), hide_index=True)
    alvo = ui.escolher("Apagar um registro", {
        t["id"]: f"{ui.data_br(t['data'])} - {t['modalidade']} ({t['minutos']} min)"
        for t in lista})
    if st.button("Apagar treino"):
        treinos.apagar(alvo, usuario["id"])
        ui.avisar("Registro apagado.")
