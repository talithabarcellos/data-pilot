"""Data Pilot - painel de transações que também conversa.

Rode com:  streamlit run app.py   (não com `python app.py`)
"""
import plotly.express as px
import streamlit as st

from src import metrics
from src.chat import MODELO, perguntar
from src.data_prep import ARQ_LIMPO, carregar_limpo

st.set_page_config(page_title="Data Pilot", page_icon="📊", layout="wide")


def brl(valor: float) -> str:
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


@st.cache_data
def carregar():
    return carregar_limpo()


if not ARQ_LIMPO.exists():
    st.error("Arquivo data/transacoes_limpo.csv não encontrado. Rode primeiro: python -m src.data_prep")
    st.stop()

df = carregar()

menu = st.sidebar.radio("Menu", ["📊 Painel", "💬 Conversar com os dados"])
st.sidebar.caption(f"Modelo: {MODELO}")
st.sidebar.caption("Dados fictícios — projeto educacional.")

# --------------------------------------------------------------------------- Painel
if menu == "📊 Painel":
    st.title("📊 Data Pilot — Painel de transações")

    categorias = ["Todas"] + sorted(df["categoria"].unique())
    escolhida = st.selectbox("Categoria", categorias)
    dados = df if escolhida == "Todas" else df[df["categoria"] == escolhida]

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Volume financeiro", brl(metrics.volume_total(dados)))
    c2.metric("Transações", f"{metrics.total_transacoes(dados):,}".replace(",", "."))
    c3.metric("Ticket médio", brl(metrics.ticket_medio(dados)))
    c4.metric("Volume médio por cliente", brl(metrics.volume_medio_por_cliente(dados)))  # melhoria 1

    esq, dir_ = st.columns(2)
    with esq:
        mensal = metrics.volume_por_mes(dados)
        fig = px.bar(mensal, x="mes", y="volume", title="Volume por mês (R$)")
        fig.update_layout(xaxis_title="Mês", yaxis_title="Volume (R$)")
        st.plotly_chart(fig)
    with dir_:  # melhoria 2
        pix = metrics.participacao_pix_por_mes(dados)
        fig2 = px.line(pix, x="mes", y="pix_percentual", markers=True, title="Participação do Pix nas transações (%)")
        fig2.update_layout(xaxis_title="Mês", yaxis_title="% das transações")
        st.plotly_chart(fig2)

# --------------------------------------------------------------------------- Chat
else:
    st.title("💬 Converse com os dados")
    st.caption(
        "O Python calcula, a IA só explica. Ex.: “Qual categoria movimentou mais?”, "
        "“Como o Pix evoluiu ao longo do ano?”, “Quanto movimentamos entre 2025-03-01 e 2025-03-31?”"
    )

    if "mensagens" not in st.session_state:
        st.session_state.mensagens = []

    for m in st.session_state.mensagens:
        with st.chat_message(m["role"]):
            st.markdown(m["content"])

    if pergunta := st.chat_input("Pergunte sobre as transações..."):
        with st.chat_message("user"):
            st.markdown(pergunta)
        with st.chat_message("assistant"):
            with st.spinner("Consultando os dados..."):
                resposta = perguntar(pergunta, df, historico=st.session_state.mensagens)
            st.markdown(resposta)
        st.session_state.mensagens += [
            {"role": "user", "content": pergunta},
            {"role": "assistant", "content": resposta},
        ]
