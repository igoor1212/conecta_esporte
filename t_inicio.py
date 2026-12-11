from datetime import date

import streamlit as st

import ui
import s_campeonatos as campeonatos


def mostrar(usuario):
    if usuario:
        st.subheader(f"Olá, {ui.texto(usuario['nome'].split()[0])}! Bora se mexer?")
    else:
        a, b = st.columns(2)
        a.button("📝 Criar cadastro", type="primary", on_click=ui.ir_para, args=("👤 Minha conta",))
        b.button("🔑 Fazer login", on_click=ui.ir_para, args=("👤 Minha conta",))

    atalhos = [
        ("⚽ Modalidades", "Conheça os esportes e escolha o seu favorito."),
        ("🏆 Campeonatos", "Monte sua equipe e dispute."),
        ("💪 Treinamentos", "Registre seus treinos e acompanhe a evolução."),
        ("📅 Reservas", "Reserve quadras e campos."),
        ("🥗 Dicas de saúde", "Alimentação, água, sono e movimento."),
    ]
    colunas = st.columns(len(atalhos))
    for coluna, (pagina, resumo) in zip(colunas, atalhos):
        with coluna.container(border=True):
            st.write(resumo)
            st.button(pagina, key=f"atalho_{pagina}", on_click=ui.ir_para, args=(pagina,))

    st.subheader("Próximos campeonatos")
    proximos = [c for c in campeonatos.listar() if c["data"] >= date.today().isoformat()][:3]
    if not proximos:
        st.info("Nenhum campeonato aberto no momento. Volte em breve!")
    for c in proximos:
        with st.container(border=True):
            st.markdown(f"**{c['icone']} {ui.texto(c['nome'])}**")
            st.write(f"{ui.data_br(c['data'])} às {c['hora']} · {ui.texto(c['local'])}, "
                     f"{c['municipio']} · {c['inscritos']}/{c['vagas']} inscritos")
