"""
Lê todos os pdfs da pasta data/ , extrai o texto pagina por pagina
e divide cada pagina em techos de ~500 caracteres com sobreposicao,
imprimindo cada trecho com o arquivo e a pagina de origem.

USO: python src/ler pdfs a partir da raiz do projeto
"""

from pathlib import Path
from pypdf import PdfReader

PASTA_PDFS = Path("data")
TAMANHO_TRECHO = 500  # caracteres por trecho
SOBREPOSICAO = 100  # overlap entre os blocos de texto


def dividir_em_trechos(
    texto: str, tamanho: int = 500, sobreposicao: int = 100
) -> list[str]:
    """Divide um texto em trechos de `tamanho` caracteres,
    repetindo `sobreposicao` caracteres entre trechos vizinhos
    para não cortar ideias ao meio."""
    # Normaliza: troca quebras de linha e espaços repetidos por um espaço só
    texto = " ".join(texto.split())

    trechos = []
    inicio = 0

    while inicio < len(texto):
        fim = inicio + tamanho
        trecho = texto[inicio:fim].strip()
        if trecho:
            trechos.append(trecho)
        if fim >= len(texto):
            break
        inicio = fim - sobreposicao
    return trechos


def main():
    # busca todos os arquivos PDF em data e retorna uma lista de caminhos em ordem alfabetica
    separador = "=" * 70
    arquivos = sorted(PASTA_PDFS.glob("*.pdf"))
    if not arquivos:
        print("Nenhum PDF encontrado na pasta data/.")
        print("Coloque um PDF em data/ e rode o script de novo!!")
        return

    total_trechos = 0
    separador = "=" * 70

    for caminho in arquivos:
        leitor = PdfReader(str(caminho))
        print(
            f"\n{separador}\nArquivo: {caminho.name} - {len(leitor.pages)} pagina(s)\n{separador}"
        )

        for numero_pagina, pagina in enumerate(leitor.pages, start=1):
            texto = (pagina.extract_text() or "").strip()

            if not texto:
                print(
                    f"\n[{caminho.name} | pagina {numero_pagina}] (sem texto extraivel nesta pagina)"
                )
                continue

            trechos = dividir_em_trechos(texto, TAMANHO_TRECHO, SOBREPOSICAO)
            total_trechos += len(trechos)

            for indice, trecho in enumerate(trechos, start=1):
                print(
                    f"\n--- [{caminho.name} | pagina {numero_pagina} | trecho {indice}/{len(trechos)}] ---\n{trecho}"
                )

    print()
    print(separador)
    print(f"Pronto! Total de techos gerados: {total_trechos}")
    print(separador)


if __name__ == "__main__":
    main()
