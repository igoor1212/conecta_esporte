from datetime import date, timedelta

import pandas as pd
import streamlit as st

import ui
from database import executar
import s_reservas as reservas

TIPOS = ["Quadra", "Campo", "Ginásio", "Piscina", "Pista", "Outro"]


def mostrar(usuario):
    st.header("Reservas de espaços")
    organizador = bool(usuario) and usuario["papel"] == "organizador"
    nomes = ["Reservar"] + (["Minhas reservas"] if usuario else [])
    nomes += ["Pedidos pendentes", "Cadastrar locais"] if organizador else []
    abas = dict(zip(nomes, st.tabs(nomes)))
    with abas["Reservar"]:
        _reservar(usuario)
    if usuario:
        with abas["Minhas reservas"]:
            _minhas(usuario)
    if organizador:
        with abas["Pedidos pendentes"]:
            _pendentes()
        with abas["Cadastrar locais"]:
            _cadastrar()


def _reservar(usuario):
    cidade = ui.escolher("Município", {None: "Todos", **ui.opcoes("municipios")},
                         key="filtro_esp")
    espacos = {e["id"]: e for e in reservas.listar_espacos(cidade)}
    if not espacos:
        st.info("Nenhum espaço cadastrado neste município.")
        return
    eid = ui.escolher("Espaço", {i: f"{e['nome']} - {e['municipio']}" for i, e in espacos.items()})
    e = espacos[eid]
    st.caption(f"{e['tipo']} · {ui.texto(e['endereco'])} · das {e['abre']}h às {e['fecha']}h")
    dia = st.date_input("Dia", min_value=date.today(),
                        max_value=date.today() + timedelta(days=60), format="DD/MM/YYYY")
    livres = reservas.horarios_livres(eid, dia)
    if not livres:
        st.warning("Não há horários livres neste dia.")
        return
    hora = st.selectbox("Horários disponíveis", livres, format_func=lambda h: f"{h}h às {h + 1}h")
    if not usuario:
        st.info("Faça login para solicitar a reserva.")
    elif st.button("Solicitar reserva", type="primary"):
        ui.tentar(lambda: reservas.solicitar(eid, usuario["id"], dia, hora),
                  "Pedido enviado! Aguarde a aprovação do organizador.")


def _minhas(usuario):
    lista = reservas.listar_reservas(usuario_id=usuario["id"])
    if not lista:
        st.caption("Você ainda não fez reservas.")
        return
    st.dataframe(pd.DataFrame([{"Espaço": r["espaco"], "Data": ui.data_br(r["data"]),
                                "Hora": f"{r['hora']}h", "Situação": r["status"]}
                               for r in lista]), hide_index=True)
    ativas = {r["id"]: f"{r['espaco']} - {ui.data_br(r['data'])} {r['hora']}h"
              for r in lista if r["status"] in ("pendente", "aprovada")
              and r["data"] >= date.today().isoformat()}
    if ativas:
        alvo = ui.escolher("Cancelar reserva", ativas)
        if st.button("Cancelar"):
            reservas.cancelar(alvo, usuario["id"])
            ui.avisar("Reserva cancelada.")


def _pendentes():
    lista = reservas.listar_reservas(status="pendente")
    if not lista:
        st.caption("Nenhum pedido pendente.")
    for r in lista:
        with st.container(border=True):
            st.write(f"{ui.texto(r['espaco'])} · {ui.data_br(r['data'])} às {r['hora']}h · "
                     f"{ui.texto(r['usuario'])} ({r['telefone']})")
            a, b = st.columns(2)
            if a.button("Aprovar", key=f"ok_{r['id']}"):
                reservas.decidir(r["id"], True)
                ui.avisar("Reserva aprovada.")
            if b.button("Recusar", key=f"no_{r['id']}"):
                reservas.decidir(r["id"], False)
                ui.avisar("Reserva recusada.")


def _cadastrar():
    with st.form("novo_espaco"):
        st.subheader("Novo espaço")
        nome = st.text_input("Nome")
        tipo = st.selectbox("Tipo", TIPOS)
        cidade = ui.escolher("Município", ui.opcoes("municipios"), key="cid_esp")
        endereco = st.text_input("Endereço")
        abre = st.number_input("Abre às (hora)", 0, 23, 8)
        fecha = st.number_input("Fecha às (hora)", 1, 24, 22)
        if st.form_submit_button("Cadastrar espaço"):
            ui.tentar(lambda: reservas.cadastrar_espaco(nome, tipo, cidade, endereco, abre, fecha),
                      "Espaço cadastrado!")
    with st.form("novo_municipio"):
        st.subheader("Novo município de Sergipe")
        municipio = st.text_input("Nome do município").strip()
        if st.form_submit_button("Adicionar município"):
            if len(municipio) < 3 or municipio.lower() in (
                    m.lower() for m in ui.opcoes("municipios").values()):
                st.error("Nome inválido ou já cadastrado.")
            else:
                executar("INSERT INTO municipios (nome) VALUES (?)", (municipio,))
                ui.avisar("Município adicionado!")
