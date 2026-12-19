# 📊 Data Pilot

Painel de análise em Python que também conversa: você pergunta em português e um agente de IA responde com as métricas que o **código calcula**. A regra do projeto: *o Python calcula, a IA só explica* — por isso o modelo pode ser gratuito e não inventa número.

Projeto prático baseado na aula **Do Dataset ao Insight** (DIO + Santander). A aplicação foi reconstruída camada por camada, sem framework de agentes: o loop de *tool calling* é escrito à mão com o SDK `openai` apontando para o [OpenRouter](https://openrouter.ai).

## O que o Data Pilot faz e de onde vêm os dados

- **Painel**: volume financeiro, número de transações, ticket médio, volume médio por cliente, volume por mês e participação do Pix por mês, com filtro por categoria.
- **Chat**: o modelo escolhe sozinho qual função chamar e escreve a resposta com o número retornado.
- **Dados**: `data/transacoes.csv`, 10.025 transações bancárias **fictícias** de 2025 (dataset da aula, com problemas de qualidade propositais: valores ausentes, datas inválidas, categorias com espaços e IDs duplicados). Os dados não representam clientes reais.

## Arquitetura

```
data/transacoes.csv ─▶ src/data_prep.py ─▶ data/transacoes_limpo.csv
                                                  │
                              src/metrics.py ◀────┤   (funções que calculam)
                                   ▲              │
                  src/tools.py ────┘              ▼
            (descrição p/ o modelo)          app.py (Streamlit)
                     ▲                            │
                     └───────── src/chat.py ◀─────┘   (OpenRouter)
```

| Arquivo | Papel |
|---|---|
| `src/data_prep.py` | converte datas e valores, padroniza categorias, remove inválidos e duplicados, cria `mes`; salva com `;` e vírgula decimal |
| `src/metrics.py` | uma função por pergunta de negócio |
| `src/tools.py` | descreve cada função (nome, descrição, parâmetros) para o modelo e executa a escolhida |
| `src/chat.py` | loop: pergunta → modelo pede ferramenta → Python executa → modelo responde |
| `app.py` | interface com dois menus: Painel e Conversa |
| `tests/` | testes que conferem os números de referência da aula |
| `notebooks/data_pilot_estudo.ipynb` | notebook de estudo no Colab em que reescrevi cada camada para entender o projeto |

## Como instalar e rodar

```bash
git clone https://github.com/talithabarcellos/data-pilot.git
cd data-pilot
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env             # Windows: copy .env.example .env
# edite o .env e cole sua chave do OpenRouter

python -m src.data_prep          # gera data/transacoes_limpo.csv
streamlit run app.py             # não use "python app.py"
```

Configuração do `.env`:

```
OPENROUTER_API_KEY=sua_chave
OPENROUTER_MODEL=openrouter/free
```

O modelo gratuito tem limite de uso e velocidade variável, então uma resposta pode falhar de vez em quando — é só perguntar de novo. Ao trocar de modelo, confira no OpenRouter se ele suporta chamada de ferramentas.

Testes: `python -m unittest discover -v`

## Ferramentas que o modelo pode chamar

| Ferramenta | Pergunta que responde | Parâmetros |
|---|---|---|
| `indicadores` | Transações, volume e ticket médio | `categoria` (opcional) |
| `clientes_unicos` | Quantos clientes diferentes? | `categoria` |
| `volume_medio_por_cliente` ⭐ | Quanto cada cliente movimenta em média? | `categoria` |
| `volume_por_categoria` | Qual categoria movimentou mais? | — |
| `volume_por_regiao` | Qual região movimentou mais? | `categoria` |
| `volume_por_mes` | Evolução mensal de volume e transações | `categoria` |
| `participacao_pix_por_mes` ⭐ | Como o Pix evoluiu no ano? | `categoria` |
| `volume_por_periodo` ⭐ | Quanto movimentamos entre duas datas? | `data_inicio`, `data_fim`, `categoria` |

## Melhorias que escolhi (⭐)

1. **Métrica nova**: volume médio por cliente (card no painel + ferramenta no chat).
2. **Gráfico novo**: participação do Pix por mês, que mostra a mudança de hábito de pagamento ao longo do ano.
3. **Intenção nova com parâmetro**: `volume_por_periodo`, que recebe um intervalo de datas (ex.: "quanto movimentamos em março?").
4. **Portfólio**: este README, testes automatizados e os prints abaixo.

## Resultados de referência

Conferidos pelos testes automatizados:

| Indicador | Valor |
|---|---:|
| Registros antes da limpeza | 10.025 |
| Transações após a limpeza | 9.970 |
| Volume financeiro | R$ 1.385.862,08 |
| Ticket médio | R$ 139,00 |
| Volume da categoria Compras | R$ 468.182,81 |
| Participação do Pix em janeiro | 24,02% |
| Participação do Pix em dezembro | 54,45% |

A participação do Pix é a porcentagem da **quantidade** de transações, não do volume financeiro.

## Prints

![Painel](docs/prints/painel.png)
![Chat](docs/prints/chat.png)

## Exemplos de perguntas

- "Qual categoria movimentou mais dinheiro?"
- "Como a participação do Pix mudou entre janeiro e dezembro?"
- "Qual o ticket médio da categoria Saúde?"
- "Quanto movimentamos entre 2025-03-01 e 2025-03-31?"

## Limitações

- Projeto educacional, com dados fictícios. O OpenRouter recebe as perguntas e os resultados das ferramentas: não use dados reais.
- O cálculo é sempre em Python, mas a interpretação do modelo pode conter erros: compare as respostas com o painel.

## Processo e uso de IA

Este projeto foi desenvolvido com apoio do Claude (Anthropic), usado como tutor e
revisor de código. A estrutura do repositório foi construída com a ajuda dele, e
reescrevi e testei as camadas de limpeza, métricas, ferramentas e do loop de
chamada de ferramentas em um notebook no Google Colab, para entender cada etapa.
Os resultados foram conferidos contra os números de referência da aula.

