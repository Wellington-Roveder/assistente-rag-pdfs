from src.buscar import buscar, QUANTIDADE


def test_quantidade_padrao():
    assert QUANTIDADE == 3


def test_buscar_retorna_resultados():
    resultado = buscar("O que é inteligência artificial?")

    assert resultado is not None
    assert len(resultado["documents"][0]) == 3


def test_buscar_retorna_metadados():
    resultado = buscar("O que é Python?")

    metadados = resultado["metadatas"][0]

    assert len(metadados) == 3

    for meta in metadados:
        assert "arquivo" in meta
        assert "pagina" in meta


def test_buscar_retorna_distancias():
    resultado = buscar("Como funciona machine learning?")

    distancias = resultado["distances"][0]

    assert len(distancias) == 3

    for distancia in distancias:
        assert isinstance(distancia, (int, float))


def test_buscar_com_quantidade_personalizada():
    resultado = buscar("Banco de dados", quantidade=2)

    assert len(resultado["documents"][0]) == 2
