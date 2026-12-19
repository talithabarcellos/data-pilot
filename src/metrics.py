"""Camada 2 - Métricas.

Uma função por pergunta de negócio. Todas recebem o DataFrame já limpo,
então servem tanto para o painel quanto para as ferramentas do chat
(por isso os números nunca divergem).
"""
import pandas as pd


def volume_total(df: pd.DataFrame) -> float:
    return float(df["valor"].sum())


def total_transacoes(df: pd.DataFrame) -> int:
    return int(len(df))


def ticket_medio(df: pd.DataFrame) -> float:
    return float(df["valor"].mean()) if len(df) else 0.0


def clientes_unicos(df: pd.DataFrame) -> int:
    return int(df["cliente_id"].nunique())


# ---- MELHORIA 1: métrica nova ------------------------------------------------
def volume_medio_por_cliente(df: pd.DataFrame) -> float:
    clientes = clientes_unicos(df)
    return volume_total(df) / clientes if clientes else 0.0


# ---- séries para gráficos e ferramentas --------------------------------------
def volume_por_mes(df: pd.DataFrame) -> pd.DataFrame:
    out = df.groupby("mes")["valor"].agg(volume="sum", transacoes="count")
    return out.round(2).reset_index()


def volume_por_categoria(df: pd.DataFrame) -> pd.DataFrame:
    out = df.groupby("categoria")["valor"].sum().sort_values(ascending=False)
    return out.round(2).reset_index().rename(columns={"valor": "volume"})


def volume_por_regiao(df: pd.DataFrame) -> pd.DataFrame:
    out = df.groupby("regiao")["valor"].sum().sort_values(ascending=False)
    return out.round(2).reset_index().rename(columns={"valor": "volume"})


# ---- MELHORIA 2: gráfico novo (participação do Pix por mês) ------------------
def participacao_pix_por_mes(df: pd.DataFrame) -> pd.DataFrame:
    """% das TRANSAÇÕES (quantidade, não valor) feitas por Pix em cada mês."""
    eh_pix = df["tipo"].str.strip().str.lower().eq("pix")
    out = df.assign(pix=eh_pix).groupby("mes")["pix"].mean().mul(100).round(2)
    return out.reset_index().rename(columns={"pix": "pix_percentual"})


# ---- MELHORIA 3: ferramenta com parâmetro (período de datas) -----------------
def filtrar_periodo(df: pd.DataFrame, inicio: str, fim: str) -> pd.DataFrame:
    """inicio/fim no formato AAAA-MM-DD (inclusivos)."""
    return df[(df["data"] >= pd.to_datetime(inicio)) & (df["data"] <= pd.to_datetime(fim))]
