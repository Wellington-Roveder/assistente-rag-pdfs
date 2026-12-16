import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from src.responder import formatar_fontes, montar_mensagens

TRECHOS = [
    {
        "texto": "latencia p95 de 162 ms",
        "arquivo": "teste.pdf",
        "pagina": 4,
        "distancia": 0.588,
    },
    {
        "texto": "resumo executivo do projeto",
        "arquivo": "teste.pdf",
        "pagina": 2,
        "distancia": 0.846,
    },
]


def test_prompt_leva_regras_contexto_e_pergunta():
    mensagens = montar_mensagens("Qual foi a latencia p95?", TRECHOS)
    sistema = mensagens[0]["content"]
    usuario = mensagens[1]["content"]

    assert "SOMENTE com base nos trechos" in sistema
    assert "Nao encontrei essa informacao" in sistema
    assert "[teste.pdf, pagina 4]" in usuario
    assert "162 ms" in usuario
    assert "Qual foi a latencia p95?" in usuario


def test_fontes_mostram_arquivo_pagina_e_distancia():
    fontes = formatar_fontes(TRECHOS)
    assert "teste.pdf | pagina 4 | distancia 0.588" in fontes
    assert "teste.pdf | pagina 2 | distancia 0.846" in fontes
