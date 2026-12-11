from src.ler_pdfs import dividir_em_trechos

texto = "".join(["a" * char for char in range(1, 100)])


def test_leitor_retorna_bloco():
    tamanho = 250
    sobreposicao = 100
    result = dividir_em_trechos(texto, tamanho=tamanho, sobreposicao=sobreposicao)

    assert isinstance(result, list)
    assert len(result) > 1
    assert all(len(trecho) <= tamanho for trecho in result)
    assert result[0][-sobreposicao:] == result[1][:sobreposicao]
