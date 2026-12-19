"""Camada 4 - Ferramentas que o modelo pode chamar.

Cada ferramenta tem:
  1) uma função Python (em metrics.py) que CALCULA
  2) uma descrição (name, description, parameters) que o modelo LÊ

O modelo nunca calcula nada: ele só escolhe pelo nome e pela descrição
qual função rodar. Por isso a descrição é o que mais pesa na escolha.
"""
import json
import unicodedata

import pandas as pd

from src import metrics

_CATEGORIA = {
    "type": "string",
    "description": "Categoria para filtrar (Alimentação, Compras, Transporte, Lazer, Saúde ou Educação). Omita para considerar todas.",
}


def _ferramenta(nome, descricao, props=None, obrigatorios=None) -> dict:
    return {
        "type": "function",
        "function": {
            "name": nome,
            "description": descricao,
            "parameters": {"type": "object", "properties": props or {}, "required": obrigatorios or []},
        },
    }


FERRAMENTAS = [
    _ferramenta(
        "indicadores",
        "Retorna os três indicadores principais em reais: total de transações, volume financeiro e ticket médio. Use para perguntas gerais como 'como estão os números?'.",
        {"categoria": _CATEGORIA},
    ),
    _ferramenta(
        "clientes_unicos",
        "Retorna quantos clientes diferentes fizeram pelo menos uma transação.",
        {"categoria": _CATEGORIA},
    ),
    _ferramenta(
        "volume_medio_por_cliente",
        "Retorna quanto cada cliente movimentou em média: volume financeiro dividido pelo número de clientes únicos.",
        {"categoria": _CATEGORIA},
    ),
    _ferramenta(
        "volume_por_categoria",
        "Retorna o volume financeiro em reais de cada categoria de consumo, da maior para a menor. Use para 'qual categoria movimentou mais?'.",
    ),
    _ferramenta(
        "volume_por_regiao",
        "Retorna o volume financeiro em reais de cada região do Brasil, da maior para a menor.",
        {"categoria": _CATEGORIA},
    ),
    _ferramenta(
        "volume_por_mes",
        "Retorna o volume financeiro e a quantidade de transações de cada mês (AAAA-MM). Use para 'qual mês teve mais transações?' ou evolução mensal.",
        {"categoria": _CATEGORIA},
    ),
    _ferramenta(
        "participacao_pix_por_mes",
        "Retorna, para cada mês, o percentual das transações (em quantidade, não em valor) feitas por Pix. Use para perguntas sobre Pix ou meios de pagamento.",
        {"categoria": _CATEGORIA},
    ),
    _ferramenta(
        "volume_por_periodo",
        "Retorna volume financeiro, número de transações e ticket médio dentro de um intervalo de datas. Use quando a pergunta citar um período, mês ou datas específicas.",
        {
            "data_inicio": {"type": "string", "description": "Data inicial no formato AAAA-MM-DD."},
            "data_fim": {"type": "string", "description": "Data final no formato AAAA-MM-DD."},
            "categoria": _CATEGORIA,
        },
        obrigatorios=["data_inicio", "data_fim"],
    ),
]


def _normalizar(texto: str) -> str:
    """'Alimentacao ' -> 'alimentacao' (sem acento, minúsculo) para comparar."""
    sem_acento = unicodedata.normalize("NFKD", texto).encode("ascii", "ignore").decode()
    return sem_acento.strip().lower()


def executar(nome: str, argumentos: dict, df: pd.DataFrame) -> str:
    """Roda a função pedida pelo modelo e devolve o resultado como JSON (texto)."""
    categoria = argumentos.get("categoria")
    if categoria:
        mascara = df["categoria"].map(_normalizar) == _normalizar(categoria)
        if not mascara.any():
            validas = ", ".join(sorted(df["categoria"].unique()))
            return json.dumps({"erro": f"categoria '{categoria}' não existe. Válidas: {validas}"}, ensure_ascii=False)
        df = df[mascara]

    try:
        if nome == "indicadores":
            r = {
                "transacoes": metrics.total_transacoes(df),
                "volume_brl": round(metrics.volume_total(df), 2),
                "ticket_medio_brl": round(metrics.ticket_medio(df), 2),
            }
        elif nome == "clientes_unicos":
            r = {"clientes_unicos": metrics.clientes_unicos(df)}
        elif nome == "volume_medio_por_cliente":
            r = {"volume_medio_por_cliente_brl": round(metrics.volume_medio_por_cliente(df), 2)}
        elif nome == "volume_por_categoria":
            r = {"volume_por_categoria_brl": metrics.volume_por_categoria(df).to_dict(orient="records")}
        elif nome == "volume_por_regiao":
            r = {"volume_por_regiao_brl": metrics.volume_por_regiao(df).to_dict(orient="records")}
        elif nome == "volume_por_mes":
            r = {"por_mes": metrics.volume_por_mes(df).to_dict(orient="records")}
        elif nome == "participacao_pix_por_mes":
            r = {"pix_percentual_das_transacoes_por_mes": metrics.participacao_pix_por_mes(df).to_dict(orient="records")}
        elif nome == "volume_por_periodo":
            recorte = metrics.filtrar_periodo(df, argumentos["data_inicio"], argumentos["data_fim"])
            r = {
                "data_inicio": argumentos["data_inicio"],
                "data_fim": argumentos["data_fim"],
                "transacoes": metrics.total_transacoes(recorte),
                "volume_brl": round(metrics.volume_total(recorte), 2),
                "ticket_medio_brl": round(metrics.ticket_medio(recorte), 2),
            }
        else:
            r = {"erro": f"ferramenta desconhecida: {nome}"}
    except Exception as e:  # o modelo recebe o erro e pode tentar de novo
        r = {"erro": str(e)}
    return json.dumps(r, ensure_ascii=False)
