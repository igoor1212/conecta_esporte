# Conecta Esporte

Plataforma em Python (Streamlit + SQLite + Pandas) que conecta adolescentes de Sergipe a
esportes, campeonatos, treinos e espaços esportivos.

## Estrutura de pastas

```
conecta_esporte/
├── app.py                  # entrada do site e menu
├── database.py             # tabelas e dados iniciais
├── ui.py                   # logotipo, cores e componentes
├── criar_organizador.py    # cria a conta de organizador
├── requirements.txt
├── .streamlit/config.toml  # tema azul, verde e branco
├── servicos/               # regras e acesso ao banco
│   ├── __init__.py         # vazio
│   ├── usuarios.py
│   ├── campeonatos.py
│   ├── reservas.py
│   └── treinos.py
├── telas/                  # interface
│   ├── __init__.py         # vazio
│   ├── inicio.py
│   ├── conta.py
│   ├── modalidades.py
│   ├── campeonatos.py
│   ├── reservas.py
│   ├── treinos.py
│   └── saude.py
└── tests/test_sistema.py
```

## Instalação

Precisa do Python 3.10 ou mais novo. No terminal, dentro da pasta `conecta_esporte`:

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
source .venv/bin/activate       # Linux ou macOS
pip install -r requirements.txt
```

## Execução

```bash
python criar_organizador.py     # uma vez
streamlit run app.py
```

O site abre em http://localhost:8501. Para rodar os testes: `python -m unittest discover tests`.

## Como cada funcionalidade funciona

- **Cadastro e login:** valida nome, idade (10 a 19), e-mail e telefone. A senha é salva
  como hash, nunca em texto puro. Menores de 18 confirmam a autorização do responsável.
  Os dados são editáveis em "Minha conta".
- **Modalidades:** nove esportes com descrição, jogadores e benefícios. O atleta marca o favorito.
- **Campeonatos:** o organizador cria o evento (data, hora, local, vagas). Atletas criam ou
  entram em equipes, e o capitão inscreve a equipe. Há também inscrição individual.
- **Resultados:** o organizador lança os placares. A classificação é automática: vitória 3
  pontos, empate 1; desempate por vitórias, saldo e pontos feitos. É uma regra simplificada,
  não a oficial de cada esporte.
- **Reservas:** blocos de 1 hora, até 60 dias à frente. O pedido fica pendente até o
  organizador aprovar. Um índice único no banco impede duas reservas no mesmo horário.
- **Treinos:** registro de modalidade, duração e data, com histórico, totais, gráfico e meta semanal.
- **Hábitos saudáveis:** dicas por tema e frase motivacional.
- **Banco:** o arquivo `conecta_esporte.db` é criado sozinho e mantém os dados após fechar.
- **Expansão:** usuários, espaços e campeonatos são ligados a um município. Novos municípios
  são adicionados em Reservas > Cadastrar locais.

## Antes de usar com adolescentes de verdade

- Os dois espaços cadastrados são fictícios, só para demonstração.
- A autorização do responsável é apenas uma caixa de marcação. Revise a adequação à LGPD
  (política de privacidade e consentimento verificável).
- Publique com HTTPS e faça backup do banco. Em hospedagens que apagam o disco ao reiniciar
  (como o Streamlit Community Cloud), use um banco externo.
- Não há recuperação de senha, e o login se encerra ao recarregar a página.
