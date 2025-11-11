import sys
from pathlib import Path
import os
import pytest

# adiciona a pasta do exercício no path
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "exercicio4"))

from ex4_sales_aggregation import (
    Transaction,
    map_sales_by_product,
    reduce_sales,
    map_sales_by_category,
    map_sales_by_region,
    map_seller_performance,
    reduce_seller_performance,
    map_sales_by_hour,
    map_sales_by_weekday,
    combiner_sum_values,
    combiner_sum_dicts,
    run_mapreduce,
    analyze_and_save_txt,
    plot_results
)


@pytest.fixture
def sample_transactions():
    return [
        Transaction("T001", "P001", "Notebook Dell", "Eletrônicos", 3, 3500.0, "S001", "Sudeste", "2025-01-17 10:00:00"),
        Transaction("T002", "P002", "Mouse Logitech", "Eletrônicos", 1, 150.0, "S002", "Sul", "2025-01-17 14:00:00"),
        Transaction("T003", "P001", "Notebook Dell", "Eletrônicos", 1, 3500.0, "S001", "Sudeste", "2025-01-17 09:15:00"),
    ]


def test_map_sales_by_product(sample_transactions):
    key, value = map_sales_by_product(sample_transactions[0])
    assert key == "P001"
    assert value == (3*3500.0, 3)


def test_reduce_sales_by_product():
    product_id = "P001"
    values = [(10500.0, 3), (3500.0, 1)]
    key, result = reduce_sales(product_id, values)
    assert key == product_id
    assert result['Receita Total'] == sum(v[0] for v in values)
    assert result['Quantidade Total'] == sum(v[1] for v in values)
    assert result['Número de Transações'] == len(values)


def test_map_sales_by_category(sample_transactions):
    key, val = map_sales_by_category(sample_transactions[0])
    assert key == "Eletrônicos"
    assert val['Receita Total'] == 10500.0
    assert val['Quantidade Total'] == 3


def test_map_sales_by_region(sample_transactions):
    key, val = map_sales_by_region(sample_transactions[1])
    assert key == "Sul"
    assert val == 150.0


def test_map_seller_performance(sample_transactions):
    key, val = map_seller_performance(sample_transactions[0])
    assert key == "S001"
    assert val['Receita Total'] == 10500.0
    assert val['Quantidade Total'] == 3
    assert val['Vendas Totais'] == 1


def test_reduce_seller_performance():
    seller_id = "S001"
    performances = [
        {'Receita Total': 10500.0, 'Quantidade Total': 3, 'Vendas Totais': 1},
        {'Receita Total': 3500.0, 'Quantidade Total': 1, 'Vendas Totais': 1}
    ]
    key, result = reduce_seller_performance(seller_id, performances)
    assert key == seller_id
    assert result['Receita Total'] == 14000.0
    assert result['Quantidade Total'] == 4
    assert result['Vendas Totais'] == 2
    assert result['Valor Médio por Venda'] == 7000.0


def test_combiner_sum_values():
    key, val = combiner_sum_values("x", [1, 2, 3])
    assert key == "x"
    assert val == 6


def test_combiner_sum_dicts():
    key, val = combiner_sum_dicts("k", [{'a':1, 'b':2}, {'a':3, 'b':4}])
    assert val['a'] == 4
    assert val['b'] == 6


def test_map_sales_by_hour(sample_transactions):
    key, val = map_sales_by_hour(sample_transactions[0])
    assert key == 10
    assert val == 10500.0


def test_map_sales_by_weekday(sample_transactions):
    key, val = map_sales_by_weekday(sample_transactions[0])
    assert key in ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
    assert val == 10500.0


def test_run_mapreduce_basic(sample_transactions):
    # Use reduce_sales para lidar com tuplas (valor_total, quantidade)
    result = run_mapreduce(sample_transactions, map_sales_by_product, reduce_func=reduce_sales)
    assert isinstance(result, list)
    assert all(isinstance(r, tuple) for r in result)
    # Verifica chaves e tipos dos valores
    for k, v in result:
        assert isinstance(k, str)
        assert isinstance(v, dict)
        assert 'Receita Total' in v
        assert 'Quantidade Total' in v
        assert 'Número de Transações' in v



def test_analyze_and_save_txt(tmp_path, sample_transactions):
    file_path = tmp_path / "results.txt"
    # Chama a função, que também plota gráficos
    analyze_and_save_txt(sample_transactions, str(file_path))
    assert os.path.exists(file_path)
    content = open(file_path, 'r', encoding='utf-8').read()
    assert "exercício 4" in content.lower()
    assert "total de transações" in content.lower()
    assert "💰 vendas por produto" in content.lower() or "vendas por produto" in content.lower()
    assert "📊 vendas por categoria" in content.lower() or "vendas por categoria" in content.lower()
    assert "🗺️ vendas por região" in content.lower() or "vendas por região" in content.lower()
    assert "🏆 top vendedores" in content.lower() or "top vendedores" in content.lower()
    assert "⏰ vendas por hora" in content.lower() or "vendas por hora" in content.lower()
    assert "📅 vendas por dia da semana" in content.lower() or "vendas por dia da semana" in content.lower()


def test_plot_results_runs_without_error(sample_transactions):
    # Apenas verifica se plot_results roda sem gerar exceção
    result = run_mapreduce(sample_transactions, map_sales_by_product, reduce_func=reduce_sales)
    plot_results("Teste Gráfico", result)
