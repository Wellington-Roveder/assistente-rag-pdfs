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


def _extrair_trechos_pdf(caminho: Path) -> list[dict]:
    """Extrai e fatia os trechos de todas as paginas de um unico PDF."""
    leitor = PdfReader(str(caminho))
    trechos_pdf = []

    for numero_pagina, pagina in enumerate(leitor.pages, start=1):
        texto = pagina.extract_text() or ""
        if not texto.strip():
            continue

        partes = dividir_em_trechos(texto, TAMANHO_TRECHO, SOBREPOSICAO)
        trechos_pdf.extend(
            {
                "texto": parte,
                "arquivo": caminho.name,
                "pagina": numero_pagina,
                "indice": indice,
            }
            for indice, parte in enumerate(partes, start=1)
        )

    return trechos_pdf


def carregar_trechos(pasta=PASTA_PDFS) -> list[dict]:
    """Le os PDFs da pasta e devolve uma lista de trechos.

    Cada trecho e um dicionario com:
    texto, arquivo, pagina e indice (posicao do trecho na pagina).
    """
    trechos = []

    for caminho in sorted(Path(pasta).glob("*.pdf")):
        trechos.extend(_extrair_trechos_pdf(caminho))

    return trechos


def main():
    # busca todos os arquivos PDF em data e retorna uma lista de caminhos em ordem alfabetica
    separador = "=" * 70
    trechos = carregar_trechos()

    if not trechos:
        print("Nenhum trecho gerado.")
        print("Coloque um PDF com texto em data/ e rode o script novamente.")
        return

    arquivo_atual = None

    for trecho in trechos:
        if trecho["arquivo"] != arquivo_atual:
            arquivo_atual = trecho["arquivo"]
            print()
            print(separador)
            print(f"Arquivo {arquivo_atual}")
            print(separador)

        print(
            f"\n--- [{trecho['arquivo']} | pagina {trecho['pagina']}] | "
            f"trecho {trecho['indice']}] ---"
        )
        print(trecho["texto"])

    print()
    print(separador)
    print(f"Pronto! Total de trechos gerados: {len(trechos)}")
    print(separador)


if __name__ == "__main__":
    main()
