import sys
from pathlib import Path
import pytest
from collections import Counter

# Adiciona o módulo exercicio3 ao path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "exercicio3"))

# Importar funções
from ex3_sentiment_analysis import (
    limpar_texto,
    tokenize,
    analyze_sentiment_vader,
    load_reviews,
    analyze_by_sentiment,
    analyze_by_product,
    top_words_by_sentiment,
    concordancia_rating_sentimento,
    identificar_aspectos,
    recomendar_produtos,
    main
)

# -------------------------
# Fixtures
# -------------------------
@pytest.fixture
def sample_input(tmp_path):
    """Cria um arquivo de input temporário"""
    content = """PROD001\t5\tProduto excelente! Qualidade maravilhosa, super recomendo!
PROD001\t5\tAdorei! Melhor compra que já fiz. Perfeito!
PROD001\t4\tMuito bom, atendeu minhas expectativas
PROD002\t1\tPéssimo produto, qualidade horrível. Não recomendo!
PROD002\t2\tDecepcionante. Muitos defeitos e problemas.
PROD002\t5\tApesar dos reviews ruins, achei ótimo!
PROD003\t3\tProduto normal, nada de especial
PROD003\t3\tNem bom nem ruim, mediano
PROD004\t5\tIncrível! Fantástico! Top demais!
PROD004\t1\tPior compra da minha vida. Horrível!
"""
    file = tmp_path / "test_input.txt"
    file.write_text(content, encoding="utf-8")
    return str(file)

@pytest.fixture
def loaded_reviews(sample_input):
    return load_reviews(sample_input)

# -------------------------
# Testes
# -------------------------
def test_limpar_texto():
    assert limpar_texto("Olá, mundo!") == "olá mundo"
    assert limpar_texto("123 teste!") == "teste"

def test_tokenize():
    texto = "Produto excelente! Muito bom e perfeito"
    tokens = tokenize(texto)
    # Mantém apenas palavras positivas ou negativas
    assert "produto" not in tokens  # não é palavra-chave positiva ou negativa
    assert "excelente" in tokens
    assert "bom" in tokens
    assert "perfeito" in tokens

def test_analyze_sentiment_vader():
    assert analyze_sentiment_vader("Produto excelente!") == "positivo"
    assert analyze_sentiment_vader("Horrível, ruim") == "negativo"
    assert analyze_sentiment_vader("Normal, mediano") == "neutro"

def test_load_reviews(loaded_reviews):
    assert len(loaded_reviews) == 10
    assert loaded_reviews[0]["product"] == "PROD001"
    assert loaded_reviews[0]["sentiment"] in {"positivo", "negativo", "neutro"}

def test_analyze_by_sentiment(loaded_reviews):
    dist = analyze_by_sentiment(loaded_reviews)
    assert isinstance(dist, Counter)
    total = sum(dist.values())
    assert total == 10
    # Deve conter pelo menos uma avaliação positiva e uma negativa
    assert "positivo" in dist
    assert "negativo" in dist

def test_analyze_by_product(loaded_reviews):
    stats = analyze_by_product(loaded_reviews)
    assert isinstance(stats, dict)
    for prod, data in stats.items():
        assert "count" in data
        assert "avg_rating" in data
        assert "pos" in data
        assert "neg" in data

def test_top_words_by_sentiment(loaded_reviews):
    tops = top_words_by_sentiment(loaded_reviews)
    assert isinstance(tops, dict)
    for s, words in tops.items():
        assert all(isinstance(t[0], str) and isinstance(t[1], int) for t in words)

def test_concordancia_rating_sentimento(loaded_reviews):
    conc = concordancia_rating_sentimento(loaded_reviews)
    assert 0 <= conc <= 100

def test_identificar_aspectos(loaded_reviews):
    aspectos = identificar_aspectos(loaded_reviews)
    assert isinstance(aspectos, dict)
    for asp, c in aspectos.items():
        assert isinstance(c, int)

def test_recomendar_produtos(loaded_reviews):
    stats = analyze_by_product(loaded_reviews)
    recomendados = recomendar_produtos(stats)
    assert isinstance(recomendados, list)
    assert all(isinstance(p, str) for p in recomendados)
    assert len(recomendados) <= 3

def test_main_creates_file(sample_input, tmp_path):
    # Muda o diretório de execução para tmp_path
    import os
    cwd = os.getcwd()
    os.chdir(tmp_path)
    try:
        output_path = main()
        assert output_path == "results.txt"
        content = open(output_path, encoding="utf-8").read()
        assert "DISTRIBUIÇÃO GERAL DE SENTIMENTOS" in content
        assert "ANÁLISE POR PRODUTO" in content
        assert "TOP PALAVRAS POR SENTIMENTO" in content
        assert "RECOMENDAÇÕES DE PRODUTOS" in content
    finally:
        os.chdir(cwd)
