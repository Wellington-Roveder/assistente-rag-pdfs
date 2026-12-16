"""
Geraçao: responde a pergunta com um llm Local (Ollama),
usando somente trechos encontrados pela busca do buscar.py
e citando cada arquivo e pagina de cada fonte.

Ante  de responder, rode uma vez: python src/indexar.py
E deixe o Ollama rodando com o modelo baixado:  ollama pull qwen2.5:3b
Uso:  python src/responder.py   (a partir da raiz do projeto)
"""

import os
from openai import OpenAI
from buscar import buscar

MODELO = os.getenv("LLM_MODEL", "qwen2.5:3b")
BASE_URL = os.getenv("LLM_BASE_URL", "http://localhost:11434/v1")

INSTRUCOES = """Voce e um assistente que responde perguntas sobre documentos.
Regras:
1. Responda SOMENTE com base nos trechos fornecidos.
2. Cite a fonte de cada afirmacao no formato [arquivo, pagina N].
3. Se a resposta nao estiver nos trechos, diga exatamente:
   "Nao encontrei essa informacao nos documentos."
4. Nao invente numeros, datas nem nomes.
Responda em portugues, de forma direta."""


def extrair_trechos(resultados: dict[list]) -> list[dict]:
    """Transforma o retorno do ChromaDB numa lista simples de trechos"""
    textos = resultados["documents"][0]
    metadados = resultados["metadatas"][0]
    distancias = resultados["distances"][0]

    return [
        {
            "texto": texto,
            "arquivo": meta["arquivo"],
            "pagina": meta["pagina"],
            "distancia": distancia,
        }
        for texto, meta, distancia in zip(textos, metadados, distancias)
    ]


def montar_mensagens(pergunta: str, trechos: list[str]) -> list[dict]:
    """Monta as mensagens do prompt: regras + contexto numerado + pergunta"""
    contexto = "\n\n".join(
        f"[{i}] [{t['arquivo']}, pagina {t['pagina']}]\n{t['texto']}"
        for i, t in enumerate(trechos, start=1)
    )

    return [
        {"role": "system", "content": INSTRUCOES},
        {
            "role": "user",
            "content": f"Trechos do doumento:\n\n{contexto}\n\nPergunta: {pergunta}",
        },
    ]


def formatar_fontes(trechos: list[str]):
    """Lista as fontes usadas, montada pelo codigo (nao pelo modelo)."""
    linhas = ["Fontes consultadas:"]
    for i, t in enumerate(trechos, start=1):
        linhas.append(
            f" [{i}] {t['arquivo']} | pagina {t['pagina']} "
            f"| distancia {t['distancia']:.3f}"
        )
    return "\n".join(linhas)


def responder(pergunta: str, cliente: OpenAI | None = None) -> str:
    """Monta a resposta da llm e faz a chamada para trazer a resposta e fontes."""
    resultados = buscar(pergunta)
    trechos = extrair_trechos(resultados)

    if cliente is None:
        cliente = OpenAI(base_url=BASE_URL, api_key="ollama-local")

    resposta = cliente.chat.completions.create(
        model=MODELO, messages=montar_mensagens(pergunta, trechos), temperature=0
    )

    texto = resposta.choices[0].message.content.strip()
    return texto, trechos


def main():
    pergunta = input("Pergunta: ").strip()
    if not pergunta:
        print("Digite uma pergunta.")
        return

    try:
        texto, trechos = responder(pergunta)
    except Exception as erro:
        print("Nao consegui gerar a resposta.")
        print("Confira: 1) banco indexado (python src/indexar.py);")
        print("         2) Ollama rodando e modelo baixado")
        print(f"            (ollama pull {MODELO}).")
        print(f"Detalhe do erro: {erro}")
        return

    print(f"\nResposta:\n{texto}\n")
    print(formatar_fontes(trechos))


if __name__ == "__main__":
    main()
