from unittest.mock import MagicMock, patch
from src.ler_pdfs import carregar_trechos, dividir_em_trechos


def test_leitor_retorna_bloco():
    # Usar uma sequência variada garante que a sobreposição seja realmente validada
    texto = "".join(f"bloco{i}_" for i in range(100))
    tamanho = 250
    sobreposicao = 100

    result = dividir_em_trechos(texto, tamanho=tamanho, sobreposicao=sobreposicao)

    assert isinstance(result, list)
    assert len(result) > 1
    assert all(len(trecho) <= tamanho for trecho in result)
    assert result[0][-sobreposicao:] == result[1][:sobreposicao]


def test_dividir_em_trechos_texto_vazio_ou_espacos():
    assert dividir_em_trechos("") == []
    assert dividir_em_trechos("    \n\t   ") == []


def test_dividir_em_trechos_normaliza_espacos():
    texto = "Texto   com\n\nmuitos    espacos   e   quebras."
    result = dividir_em_trechos(texto, tamanho=500, sobreposicao=100)

    assert result == ["Texto com muitos espacos e quebras."]


@patch("src.ler_pdfs.PdfReader")
def test_carregar_trechos_ignora_paginas_vazias_e_estrutura_dados(
    mock_pdf_reader, tmp_path
):
    # Cria um arquivo .pdf falso na pasta temporária do pytest
    arquivo_pdf = tmp_path / "documento.pdf"
    arquivo_pdf.touch()

    # Simula um PDF com 3 páginas, sendo a página 2 vazia
    pagina_1 = MagicMock()
    pagina_1.extract_text.return_value = "Conteudo da primeira pagina."

    pagina_2 = MagicMock()
    pagina_2.extract_text.return_value = "   \n  "

    pagina_3 = MagicMock()
    pagina_3.extract_text.return_value = "Conteudo da terceira pagina."

    leitor_falso = MagicMock()
    leitor_falso.pages = [pagina_1, pagina_2, pagina_3]
    mock_pdf_reader.return_value = leitor_falso

    resultado = carregar_trechos(pasta=tmp_path)

    assert len(resultado) == 2
    assert resultado[0] == {
        "texto": "Conteudo da primeira pagina.",
        "arquivo": "documento.pdf",
        "pagina": 1,
        "indice": 1,
    }
    assert resultado[1]["pagina"] == 3
    assert resultado[1]["indice"] == 1


def test_carregar_trechos_pasta_sem_pdfs(tmp_path):
    # Garante que retorna lista vazia quando não há arquivos .pdf
    (tmp_path / "anotacoes.txt").touch()

    assert carregar_trechos(pasta=tmp_path) == []
