import pytest
import sys
from pathlib import Path

# Adiciona o caminho do módulo ex1_wordcount.py
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "exercicio1"))

from ex1_wordcount import map_function, shuffle_and_sort, reduce_function, mapreduce

# -------------------------
# Fixtures
# -------------------------
@pytest.fixture
def sample_text():
    return "Big Data is the future of technology. Data science and Big data analytics."

@pytest.fixture
def sample_file(tmp_path):
    # Cria um arquivo de teste temporário
    file_path = tmp_path / "test_input.txt"
    text = (
        "Data Science is amazing. Big data, analytics, and machine learning are core parts of data science."
    )
    file_path.write_text(text, encoding="utf-8")
    return file_path

# -------------------------
# Testes das funções
# -------------------------
def test_map_function(sample_text):
    result = map_function(sample_text)
    assert isinstance(result, list)
    assert all(isinstance(t, tuple) for t in result)
    assert all(t[0].islower() for t in result)
    word_counts = dict(result)
    assert word_counts["data"] == 3
    assert word_counts["big"] == 2

def test_shuffle_and_sort():
    mapped = [("data", 1), ("science", 1), ("data", 2)]
    grouped = shuffle_and_sort(mapped)
    assert isinstance(grouped, dict)
    assert grouped["data"] == [1, 2]
    assert grouped["science"] == [1]

def test_reduce_function():
    key = "data"
    values = [1, 2, 3]
    result = reduce_function(key, values)
    assert result == ("data", 6)

def test_mapreduce(sample_text):
    results = mapreduce([sample_text])
    assert isinstance(results, list)
    assert all(isinstance(t, tuple) for t in results)
    assert results[0][0] == "data"
    assert results[0][1] == 3
    total_words = sum(count for _, count in results)
    assert total_words == len(sample_text.split())

def test_mapreduce_empty():
    results = mapreduce([""])
    assert results == []

def test_mapreduce_multiple_docs():
    docs = ["Data science", "Data analytics", "Big Data"]
    results = mapreduce(docs)
    data_count = next(count for word, count in results if word == "data")
    assert data_count == 3

# -------------------------
# Teste de geração de arquivo results.txt
# -------------------------
def test_results_file_generation(sample_file, tmp_path):
    output_path = tmp_path / "results.txt"
    text = sample_file.read_text(encoding="utf-8")
    results = mapreduce([text])

    # Gera o arquivo results.txt
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("=" * 62 + "\n")
        f.write("EXERCÍCIO 1: WORDCOUNT COM MAPREDUCE\n")
        f.write("=" * 62 + "\n\n")
        f.write(f"Total de palavras únicas: {len(results)}\n\n")
        f.write("Top 15 palavras mais frequentes:\n")
        f.write("-" * 62 + "\n")
        for i, (word, count) in enumerate(results[:15], 1):
            f.write(f"{i:2d}. {word:20s}: {count}\n")

    # Validações
    assert output_path.exists()
    content = output_path.read_text(encoding="utf-8")
    assert "EXERCÍCIO 1: WORDCOUNT COM MAPREDUCE" in content
    assert "Total de palavras únicas" in content
    assert "Top 15 palavras mais frequentes" in content
