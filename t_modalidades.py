import streamlit as st

import ui
from database import consultar
import s_usuarios as usuarios


def mostrar(usuario):
    st.header("Modalidades esportivas")
    colunas = st.columns(3)
    for i, m in enumerate(consultar("SELECT * FROM modalidades ORDER BY id")):
        with colunas[i % 3].container(border=True):
            st.subheader(f"{m['icone']} {m['nome']}")
            st.write(m["descricao"])
            st.caption(f"Jogadores: {m['jogadores']}")
            st.caption(f"Benefícios: {m['beneficios']}")
            if usuario and usuario["favorita_id"] == m["id"]:
                st.success("⭐ Sua favorita")
            elif usuario and st.button("Marcar como favorita", key=f"fav_{m['id']}"):
                usuarios.definir_favorita(usuario["id"], m["id"])
                ui.avisar(f"{m['nome']} agora é sua modalidade favorita!")
