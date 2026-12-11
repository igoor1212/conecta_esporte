import random

import streamlit as st

DICAS = {
    "🥗 Alimentação": [
        "Monte pratos coloridos, com frutas, verduras, arroz, feijão e uma fonte de proteína.",
        "Não pule refeições. Seu corpo está crescendo e precisa de energia.",
        "Prefira alimentos naturais e deixe os ultraprocessados para de vez em quando.",
    ],
    "💧 Hidratação": [
        "Leve uma garrafinha e beba água ao longo do dia.",
        "Beba água antes, durante e depois do treino, ainda mais no calor.",
    ],
    "😴 Descanso": [
        "Adolescentes precisam de 8 a 10 horas de sono por noite.",
        "Tente largar as telas um pouco antes de dormir.",
        "Dor que não passa é sinal para parar e avisar um adulto.",
    ],
    "🏃 Atividade física": [
        "A OMS recomenda em média 60 minutos de atividade por dia.",
        "Aqueça antes de treinar e comece devagar se estiver parado há um tempo.",
        "Vale tudo que mexe o corpo: esporte, dança, bike ou caminhada.",
    ],
}

FRASES = [
    "Todo craque já foi iniciante.",
    "Um treino curto é melhor que nenhum.",
    "Seu único adversário obrigatório é a preguiça de começar.",
    "Chame um amigo: junto é mais divertido.",
    "Perder também ensina. Volte para o jogo!",
]


def mostrar(usuario):
    st.header("Hábitos saudáveis")
    st.success("✨ " + random.choice(FRASES))
    for aba, itens in zip(st.tabs(list(DICAS)), DICAS.values()):
        with aba:
            for dica in itens:
                st.markdown(f"- {dica}")
    st.caption("Dicas gerais. Para orientação individual, procure um profissional de saúde.")
