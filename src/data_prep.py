"""Camada 1 - Preparar o dado.

Lê data/transacoes.csv, limpa e salva data/transacoes_limpo.csv
(separador ';' e vírgula como decimal, como pede o desafio).

Rode uma vez:  python -m src.data_prep
"""
from pathlib import Path

import numpy as np
import pandas as pd

RAIZ = Path(__file__).resolve().parents[1]
ARQ_BRUTO = RAIZ / "data" / "transacoes.csv"
ARQ_LIMPO = RAIZ / "data" / "transacoes_limpo.csv"


def limpar(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()

    # 1) tipos: datas e valores inválidos viram NaT / NaN (errors="coerce")
    df["data"] = pd.to_datetime(df["data"], errors="coerce")
    df["valor"] = pd.to_numeric(df["valor"], errors="coerce")

    # 2) padroniza categoria: " compras " -> "Compras"
    df["categoria"] = df["categoria"].str.strip().str.capitalize().replace("", pd.NA)

    # 3) remove linhas sem dado essencial e valores não positivos
    df = df.dropna(subset=["transacao_id", "data", "valor", "categoria"])
    df = df[df["valor"].gt(0) & np.isfinite(df["valor"])]

    # 4) remove duplicados pelo ID da transação
    df = df.drop_duplicates(subset="transacao_id")

    # 5) coluna auxiliar de mês (AAAA-MM) usada nos gráficos
    df["mes"] = df["data"].dt.strftime("%Y-%m")
    return df.reset_index(drop=True)


def salvar(df: pd.DataFrame) -> None:
    df.to_csv(ARQ_LIMPO, index=False, sep=";", decimal=",")


def carregar_limpo() -> pd.DataFrame:
    """Lê o arquivo limpo do MESMO jeito que foi salvo (sep=';', decimal=',')."""
    return pd.read_csv(ARQ_LIMPO, sep=";", decimal=",", parse_dates=["data"])


if __name__ == "__main__":
    bruto = pd.read_csv(ARQ_BRUTO)
    limpo = limpar(bruto)
    salvar(limpo)
    print(f"antes: {len(bruto)} linhas | depois: {len(limpo)} linhas")
    print(f"salvo em {ARQ_LIMPO}")
