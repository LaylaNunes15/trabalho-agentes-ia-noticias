import os
import re

from dotenv import load_dotenv

from langchain_openai import ChatOpenAI
from langchain_community.tools import DuckDuckGoSearchRun
from langchain.tools import tool
from langchain_community.callbacks.manager import get_openai_callback
from langchain_core.messages import SystemMessage, HumanMessage
from openai import RateLimitError

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")

llm = ChatOpenAI(
    model="llama-3.3-70b-versatile",           
    base_url="https://api.groq.com/openai/v1", 
    api_key=GROQ_API_KEY,                      
    temperature=0
)

search_tool = DuckDuckGoSearchRun()

@tool
def analisar_sentimento(texto: str) -> str:
    """
    Analisa se o conteúdo de uma notícia é mais POSITIVO ou NEGATIVO,
    com base em algumas palavras-chave simples.
    Retorna um texto explicando o resultado.
    """
    texto_minusculo = texto.lower()
    palavras = re.findall(r"\w+", texto_minusculo, flags=re.UNICODE)

    palavras_positivas = {
        "cresce", "crescem", "aumenta", "aumentam", "recorde",
        "lucro", "lucros", "melhora", "melhoram", "alta",
        "avanço", "avanços", "vitória", "vitórias",
        "conquista", "conquistas", "sucesso", "estável", "estabilidade"
    }

    palavras_negativas = {
        "queda", "caem", "cai", "crise", "problema", "problemas",
        "desemprego", "inflação", "corrupção", "escândalo",
        "acidente", "tragédia", "morte", "mortos", "recessão",
        "violência", "ataque", "ataques", "conflito", "guerra"
    }

    positivos_encontrados = [p for p in palavras if p in palavras_positivas]
    negativos_encontrados = [p for p in palavras if p in palavras_negativas]

    score = len(positivos_encontrados) - len(negativos_encontrados)

    if score >= 0:
        sentimento = "POSITIVA"
    else:
        sentimento = "NEGATIVA"

    explicacao = (
        f"Sentimento geral: {sentimento}.\n"
        f"Palavras positivas encontradas: "
        f"{', '.join(sorted(set(positivos_encontrados))) if positivos_encontrados else 'nenhuma'}.\n"
        f"Palavras negativas encontradas: "
        f"{', '.join(sorted(set(negativos_encontrados))) if negativos_encontrados else 'nenhuma'}.\n"
        f"Score (positivas - negativas) = {score}."
    )

    return explicacao

def executar_agente():
    print("===========================================")
    print("   Assistente Avaliador de Notícias (IA)   ")
    print("===========================================\n")

    assunto = input("Sobre qual assunto de notícia você quer saber? ")

    print("\n[1] Buscando notícias na web (DuckDuckGo)...")
    resultados_busca = search_tool.invoke(assunto)

    print("\n[2] Gerando resumo das notícias com o modelo (isso gasta tokens)...")

    try:
        with get_openai_callback() as cb:
            resposta_resumo = llm.invoke(
                [
                    SystemMessage(
                        content=(
                            "Você é um assistente que resume resultados de busca "
                            "sobre notícias em português, de forma clara e objetiva."
                        )
                    ),
                    HumanMessage(
                        content=(
                            "A seguir estão trechos de notícias retornadas de uma busca na web.\n"
                            "Faça um resumo em até 3 parágrafos, em português, "
                            "explicando o que está acontecendo nesse assunto.\n\n"
                            f"{resultados_busca}"
                        )
                    ),
                ]
            )

            prompt_tokens = cb.prompt_tokens
            completion_tokens = cb.completion_tokens
            total_tokens = cb.total_tokens

    except RateLimitError as e:
        print("\n[ERRO] Falta de créditos/cota ao chamar o modelo.")
        print("Mensagem original da API:", e)
        print("O programa vai continuar, mas sem o resumo gerado pela IA.\n")

        class RespostaFalsa:
            def __init__(self, content: str):
                self.content = content

        resposta_resumo = RespostaFalsa(
            "Não foi possível gerar o resumo com o modelo de IA por falta de créditos.\n"
            "Mesmo assim, a busca na web foi realizada e o sentimento das notícias foi analisado."
        )
        prompt_tokens = 0
        completion_tokens = 0
        total_tokens = 0

    print("\n[3] Avaliando sentimento das notícias (code agent, sem tokens de LLM)...")
    resultado_sentimento = analisar_sentimento.invoke(resultados_busca)

    print("\n========== RESUMO DAS NOTÍCIAS ==========\n")
    print(resposta_resumo.content)

    print("\n====== CLASSIFICAÇÃO DE SENTIMENTO ======\n")
    print(resultado_sentimento)

    print("\n========== USO DE TOKENS (Groq via OpenAI compatível) ==========")
    print(f"Prompt tokens:      {prompt_tokens}")
    print(f"Completion tokens:  {completion_tokens}")
    print(f"Total de tokens:    {total_tokens}")
    print("===========================================\n")

if __name__ == "__main__":
    if not GROQ_API_KEY:
        print("ERRO: Variável GROQ_API_KEY não encontrada no .env.")
        print("Abra o arquivo .env e defina GROQ_API_KEY=gsk_sua_chave_aqui")
    else:
        executar_agente()