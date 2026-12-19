"""Camada 3 - Chat com o modelo via OpenRouter (API compatível com a da OpenAI).

Fluxo de uma pergunta:
  1. mandamos a pergunta + a lista de ferramentas ao modelo
  2. se o modelo responder com tool_calls, rodamos a função em Python
  3. devolvemos o resultado ao modelo (role="tool")
  4. o modelo escreve a resposta final em português com o número que recebeu
"""
import json
import os

from dotenv import load_dotenv
from openai import OpenAI

from src.tools import FERRAMENTAS, executar

load_dotenv()

MODELO = os.getenv("OPENROUTER_MODEL", "openrouter/free")
MAX_VOLTAS = 5

SYSTEM_PROMPT = (
    "Você é o Data Pilot, analista de dados de transações financeiras fictícias de 2025. "
    "Responda sempre em português do Brasil, de forma curta e clara. "
    "NUNCA calcule nem invente números: para qualquer valor, chame uma das ferramentas "
    "disponíveis e use exatamente o que ela retornar. Cite números, períodos e unidades. "
    "Valores em reais no formato R$ 1.234,56. "
    "A participação do Pix é percentual da quantidade de transações, não do valor. "
    "Se a pergunta não puder ser respondida com as ferramentas, diga isso."
)


def _cliente() -> OpenAI:
    chave = os.getenv("OPENROUTER_API_KEY")
    if not chave:
        raise RuntimeError("OPENROUTER_API_KEY não encontrada. Copie .env.example para .env e preencha.")
    return OpenAI(base_url="https://openrouter.ai/api/v1", api_key=chave)


def perguntar(pergunta: str, df, historico: list | None = None) -> str:
    """Responde a pergunta usando ferramentas. `historico` = mensagens anteriores (opcional)."""
    mensagens = [{"role": "system", "content": SYSTEM_PROMPT}]
    mensagens += historico or []
    mensagens.append({"role": "user", "content": pergunta})

    try:
        cliente = _cliente()
        for _ in range(MAX_VOLTAS):
            resp = cliente.chat.completions.create(
                model=MODELO, messages=mensagens, tools=FERRAMENTAS
            )
            msg = resp.choices[0].message

            if not msg.tool_calls:  # resposta final
                return msg.content or "(o modelo não retornou texto)"

            mensagens.append(msg)  # guarda o pedido de ferramenta
            for chamada in msg.tool_calls:
                args = json.loads(chamada.function.arguments or "{}")
                resultado = executar(chamada.function.name, args, df)
                mensagens.append(
                    {"role": "tool", "tool_call_id": chamada.id, "content": resultado}
                )
        return "Não consegui concluir a resposta. Tente reformular a pergunta."
    except Exception as e:
        # modelo gratuito tem limite de uso: falha de vez em quando
        return f"⚠️ Falha ao consultar o modelo ({type(e).__name__}). Tente novamente em instantes."
