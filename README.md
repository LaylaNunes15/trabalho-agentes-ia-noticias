# Assistente Avaliador de Notícias (Trabalho Agentes de IA)

Trabalho da disciplina **Tópicos Optativa (TÓPICOS ESPECIAIS EM SISTEMAS DE INFORMAÇÃO) - 8º período**, orientado pelo Prof. Me. Alexandre Alves.

Alunos: **Arthur Caixeta de Andrade / Layla Suellen Ferreira Nunes**

## Descrição

Foi desenvolvido um **Agente de IA Avaliador de Notícias** utilizando o framework **LangChain**.  
O agente recebe um assunto digitado pelo usuário, busca notícias na web e:

1. Gera um **resumo em português** sobre o tema.
2. Avalia se o **sentimento geral** das notícias é mais **positivo** ou **negativo**.

## Tecnologias utilizadas

- Python
- LangChain (`langchain`, `langchain-community`, `langchain-openai`)
- Tool de busca na web: `DuckDuckGoSearchRun`
- Modelo LLM hospedado no **Groq**, acessado via API compatível com OpenAI
- Biblioteca `python-dotenv` para ler variáveis de ambiente

## Funcionamento do agente

1. O usuário informa um assunto (por exemplo: `inflação no brasil em 2025`).
2. A tool `DuckDuckGoSearchRun` busca notícias sobre esse assunto na web.
3. O modelo LLM (via Groq) resume os resultados em até 3 parágrafos.
4. A segunda tool (`analisar_sentimento`) é um **code agent** em Python que:
   - conta palavras associadas a contexto positivo (lucro, melhora, alta, avanço, vitória, etc.)
   - conta palavras negativas (crise, desemprego, inflação, corrupção, tragédia, etc.)
   - calcula um *score* e classifica o sentimento como **POSITIVO** ou **NEGATIVO**.

## Monitoramento de tokens

Para atender ao requisito do trabalho, foi utilizado o `get_openai_callback` do LangChain, que registra:

- `prompt_tokens`: tokens enviados na requisição,
- `completion_tokens`: tokens retornados pelo modelo,
- `total_tokens`: soma dos dois.

Ao final da execução, esses valores são exibidos no terminal.

## Como executar o projeto

1. Criar e ativar o ambiente virtual:

   ```bash
   python -m venv .venv
   .\.venv\Scripts\Activate.ps1