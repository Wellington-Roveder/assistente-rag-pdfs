"""
Busca Semantica:  nos trechos indexados (procura por significados parecidos*)

Recab um apergunta, gera o embedding dela com o mesmo modelo usado
na indexação e mostra os 3 trechos mais parecidos, com arquivo,
pagina e distancia (quanto menor a distancia, mais parecido).

Antes de buscar, rode uma vez: python src/indexar.py
Uso: python src/buscar.py (a partir da raiz do projeto)
"""

import chromadb

PASTA_BANCO = "banco_vetorial"
NOME_COLECAO = "trechos_pdfs"
QUANTIDADE = 3


def buscar(pergunta: str, quantidade: int = QUANTIDADE) -> chromadb.QueryResult:
    cliente = chromadb.PersistentClient(path=PASTA_BANCO)
    colecao = cliente.get_collection(name=NOME_COLECAO)
    return colecao.query(query_texts=[pergunta], n_results=quantidade)


def main():
    pergunta = input("Pergunta: ").strip()

    if not pergunta:
        print("Digite uma pergunta para buscar.")
        return

    try:
        resultados = buscar(pergunta)
    except Exception:
        print("Não encontrei a colecao indexada.")
        print("Rode primeiro: python src/indexar.py")
        return

    textos = resultados["documents"][0]
    metadados = resultados["metadatas"][0]
    distancias = resultados["distances"][0]

    print(f"\n{len(textos)} trechos mais parecidos com a pergunta:")

    for posicao, (texto, meta, distancia) in enumerate(
        zip(textos, metadados, distancias), start=1
    ):
        print(
            f"\n{posicao}. [{meta['arquivo']}] | pagina {meta['pagina']} "
            f"| distancia {distancia:.3f}"
        )
        print(texto)


if __name__ == "__main__":
    main()
