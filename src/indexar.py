"""
Indexação: gera embeddings dos trechos e guarda no ChromaDB.

Le os trechos com carregar_trechos(ler_pdfs.py), gera o embedding de
cada um om modelo local padrao do ChromaDB e salva tudo na pasta
banco_vetorial/, junto com o arquivo e paginad e origem.

Uso: python src/indexar.py (a partir da raiz do projeto)
"""

import chromadb
from ler_pdfs import carregar_trechos

PASTA_BANCO = "banco_vetorial"
NOME_COLECAO = "trechos_pdfs"


def main():
    trechos = carregar_trechos()

    if not trechos:
        print("Nenhum trecho para indexar")
        print("Verifique se há um PDF com texto em data/.")
        return

    cliente = chromadb.PersistentClient(path=PASTA_BANCO)

    # Recria a coleção do zero: rodar de novo nao duplica os trechos
    try:
        cliente.delete_collection(name=NOME_COLECAO)
    except Exception:
        pass  # primeira vez: coleção ainda não existe

    colecao = cliente.create_collection(name=NOME_COLECAO)

    colecao.add(
        ids=[
            f"{t['arquivo']}-pagina-{t['pagina']}-trecho-{t['indice']}" for t in trechos
        ],
        documents=[t["texto"] for t in trechos],
        metadatas=[{"arquivo": t["arquivo"], "pagina": t["pagina"]} for t in trechos],
    )

    print(f"Indexados {colecao.count()} trechos de data/ na coleção '{NOME_COLECAO}'.")
    print(f"Banco vetorial salvo em {PASTA_BANCO}/")


if __name__ == "__main__":
    main()
