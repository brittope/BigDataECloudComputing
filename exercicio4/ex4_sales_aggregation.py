from typing import List, Tuple, Dict, Any
from collections import defaultdict
from datetime import datetime, timedelta
from dataclasses import dataclass
import random
import csv
import os
import matplotlib.pyplot as plt

random.seed(42)

# ---------------------------
# Classe Transaction
# ---------------------------
@dataclass
class Transaction:
    """Representa uma transação de venda"""
    transaction_id: str
    product_id: str
    product_name: str
    category: str
    quantity: int
    price: float
    seller_id: str
    region: str
    timestamp: str  # formato: "2025-01-15 14:30:00"

    @property
    def total_value(self) -> float:
        """Valor total da transação"""
        return self.quantity * self.price

    @property
    def datetime(self) -> datetime:
        """Converte timestamp para datetime"""
        return datetime.strptime(self.timestamp, "%Y-%m-%d %H:%M:%S")


# ---------------------------
# Funções MAP
# ---------------------------
def map_sales_by_product(tx: Transaction) -> Tuple[str, Tuple[float, int]]:
    return (tx.product_id, (tx.total_value, tx.quantity))

def map_sales_by_category(tx: Transaction) -> Tuple[str, Dict]:
    return (tx.category, {'Receita Total': tx.total_value, 'Quantidade Total': tx.quantity})

def map_sales_by_region(tx: Transaction) -> Tuple[str, float]:
    return (tx.region, tx.total_value)

def map_seller_performance(tx: Transaction) -> Tuple[str, Dict]:
    return (tx.seller_id, {'Receita Total': tx.total_value, 'Quantidade Total': tx.quantity, 'Vendas Totais': 1})

def map_sales_by_hour(tx: Transaction) -> Tuple[int, float]:
    return (tx.datetime.hour, tx.total_value)

def map_sales_by_weekday(tx: Transaction) -> Tuple[str, float]:
    dias = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
    return (dias[tx.datetime.weekday()], tx.total_value)


# ---------------------------
# Funções REDUCE
# ---------------------------
def reduce_sales(key: str, vals: List[Tuple[float, int]]) -> Tuple[str, Dict]:
    total_revenue = sum(v[0] for v in vals)
    total_quantity = sum(v[1] for v in vals)
    return (key, {'Receita Total': total_revenue, 'Quantidade Total': total_quantity, 'Número de Transações': len(vals)})

def reduce_seller_performance(seller_id: str, performances: List[Dict]) -> Tuple[str, Dict]:
    total_revenue = sum(p.get('Receita Total', 0.0) for p in performances)
    total_quantity = sum(p.get('Quantidade Total', 0) for p in performances)
    total_sales = sum(p.get('Vendas Totais', 1) for p in performances)
    avg_sale_value = total_revenue / total_sales if total_sales else 0.0
    return (seller_id, {
        'Receita Total': total_revenue,
        'Quantidade Total': total_quantity,
        'Vendas Totais': total_sales,
        'Valor Médio por Venda': avg_sale_value
    })


# ---------------------------
# Combiners
# ---------------------------
def combiner_sum_values(key: Any, values: List[float]) -> Tuple[Any, float]:
    return (key, sum(values))

def combiner_sum_dicts(key: Any, values: List[Dict]) -> Tuple[Any, Dict]:
    agg = defaultdict(float)
    for d in values:
        for k, v in d.items():
            agg[k] += v
    # Ajuste de inteiros
    for k in list(agg.keys()):
        if abs(agg[k] - int(agg[k])) < 1e-9:
            agg[k] = int(agg[k])
    return (key, dict(agg))


# ---------------------------
# Runner MapReduce
# ---------------------------
def run_mapreduce(data: List[Transaction],
                  map_func,
                  reduce_func=None,
                  combiner_func=None) -> List[Tuple]:
    # MAP
    mapped = [map_func(item) for item in data]

    # COMBINER
    if combiner_func:
        grouped = defaultdict(list)
        for k, v in mapped:
            grouped[k].append(v)
        mapped = [combiner_func(k, vals) for k, vals in grouped.items()]

    # SHUFFLE
    shuffled = defaultdict(list)
    for k, v in mapped:
        shuffled[k].append(v)

    # REDUCE
    results = []
    if reduce_func:
        for k, vals in shuffled.items():
            results.append(reduce_func(k, vals))
    else:
        for k, vals in shuffled.items():
            results.append((k, sum(vals)))
    return results


# ---------------------------
# Helpers para gerar e ler dados
# ---------------------------
INPUT_FILE = "test_input.txt"
OUTPUT_FILE = "results.txt"

def generate_synthetic_dataset(n: int = 12000, filename: str = INPUT_FILE):
    products = [
        ("P001", "Notebook Dell", "Eletrônicos", 3500.0),
        ("P002", "Mouse Logitech", "Eletrônicos", 150.0),
        ("P003", "Livro Python", "Livros", 80.0),
        ("P004", "Cadeira Gamer", "Móveis", 1200.0),
        ("P005", "Mesa Office", "Móveis", 800.0),
        ("P006", "Teclado Mecânico", "Eletrônicos", 450.0),
        ("P007", "Fone Bluetooth", "Eletrônicos", 220.0),
        ("P008", "Caneca", "Acessórios", 25.0),
        ("P009", "Monitor 24\"", "Eletrônicos", 900.0),
        ("P010", "SSD 1TB", "Eletrônicos", 600.0),
    ]
    sellers = ["S001", "S002", "S003", "S004", "S005"]
    regions = ["Sudeste", "Sul", "Nordeste", "Norte", "Centro-Oeste"]
    base_dt = datetime(2025, 1, 1, 8, 0, 0)
    rows = []
    for i in range(1, n+1):
        pid, pname, cat, price = random.choice(products)
        qty = random.choices([1,1,1,2,3,4,5],[40,10,10,15,10,8,7])[0]
        seller = random.choice(sellers)
        region = random.choice(regions)
        dt = base_dt + timedelta(days=random.randint(0,89),
                                 hours=random.randint(0,23),
                                 minutes=random.randint(0,59),
                                 seconds=random.randint(0,59))
        tid = f"T{100000+i}"
        rows.append([tid, pid, pname, cat, qty, f"{price:.2f}", seller, region, dt.strftime("%Y-%m-%d %H:%M:%S")])
    with open(filename, "w", newline='', encoding='utf-8') as f:
        writer = csv.writer(f, delimiter=';')
        writer.writerow(["transaction_id","product_id","product_name","category","quantity","price","seller_id","region","timestamp"])
        writer.writerows(rows)
    print(f"Dataset sintético gerado: {n} transações -> '{filename}'.")


def read_transactions_from_file(filename: str) -> List[Transaction]:
    transactions = []
    with open(filename, 'r', encoding='utf-8') as f:
        sample = f.read(2048)
        f.seek(0)
        sniffer = csv.Sniffer()
        try:
            dialect = sniffer.sniff(sample)
        except csv.Error:
            dialect = csv.get_dialect('excel')
            dialect.delimiter = ';'
        reader = csv.DictReader(f, dialect=dialect)
        for row in reader:
            transactions.append(Transaction(
                transaction_id=row['transaction_id'],
                product_id=row['product_id'],
                product_name=row['product_name'],
                category=row['category'],
                quantity=int(row['quantity']),
                price=float(row['price']),
                seller_id=row['seller_id'],
                region=row['region'],
                timestamp=row['timestamp']
            ))
    return transactions


# ---------------------------
# Função para plotar gráficos
# ---------------------------
def plot_results(title: str, data: list, kind: str = 'bar', value_key: str = 'Receita Total', top_n: int = 10):
    """Plota os resultados usando matplotlib"""
    if not data:
        return

    sorted_data = sorted(data, key=lambda x: x[1].get(value_key, x[1]) if isinstance(x[1], dict) else x[1], reverse=True)
    sorted_data = sorted_data[:top_n]

    labels = [str(item[0]) for item in sorted_data]
    values = []
    for item in sorted_data:
        if isinstance(item[1], dict):
            values.append(item[1].get(value_key, 0))
        else:
            values.append(item[1])

    plt.figure(figsize=(10,6))
    if kind == 'bar':
        plt.bar(labels, values, color='skyblue')
    elif kind == 'line':
        plt.plot(labels, values, marker='o', linestyle='-', color='skyblue')
    plt.title(title)
    plt.ylabel(value_key)
    plt.xticks(rotation=45, ha='right')
    plt.tight_layout()
    plt.show()


# ---------------------------
# Função principal de análise
# ---------------------------
def analyze_and_save_txt(transactions: List[Transaction], output_file: str = OUTPUT_FILE):
    lines = []
    lines.append("="*80)
    lines.append("EXERCÍCIO 4: AGREGAÇÃO DE VENDAS COM MAPREDUCE")
    lines.append("="*80)
    lines.append(f"\nTotal de transações: {len(transactions)}")
    total_value = sum(t.total_value for t in transactions)
    lines.append(f"Valor total: R$ {total_value:,.2f}")

    analyses = [
        {
            'name': 'Vendas por Produto',
            'map': map_sales_by_product,
            'reduce': reduce_sales,
            'combiner': lambda k,v: (k,(sum(x[0] for x in v), sum(x[1] for x in v))),
            'icon': "💰",
            'top_n': 5,
            'value_key': 'Receita Total',
            'plot_kind': 'bar'
        },
        {
            'name': 'Vendas por Categoria',
            'map': map_sales_by_category,
            'reduce': lambda k,v: (k, {'Receita Total': sum(d['Receita Total'] for d in v),
                                       'Quantidade Total': sum(d['Quantidade Total'] for d in v),
                                       'Número de Transações': len(v)}),
            'combiner': combiner_sum_dicts,
            'icon': "📊",
            'top_n': None,
            'value_key': 'Receita Total',
            'plot_kind': 'bar'
        },
        {
            'name': 'Vendas por Região',
            'map': map_sales_by_region,
            'reduce': lambda k,v: (k, {'Receita Total': sum(v), 'Número de Transações': len(v)}),
            'combiner': combiner_sum_values,
            'icon': "🗺️",
            'top_n': None,
            'value_key': 'Receita Total',
            'plot_kind': 'bar'
        },
        {
            'name': 'Top Vendedores',
            'map': map_seller_performance,
            'reduce': reduce_seller_performance,
            'combiner': combiner_sum_dicts,
            'icon': "🏆",
            'top_n': 5,
            'value_key': 'Receita Total',
            'plot_kind': 'bar'
        },
        {
            'name': 'Vendas por Hora',
            'map': map_sales_by_hour,
            'reduce': lambda k,v: (k, {'Receita Total': sum(v), 'Número de Transações': len(v)}),
            'combiner': combiner_sum_values,
            'icon': "⏰",
            'top_n': 24,
            'value_key': 'Receita Total',
            'plot_kind': 'line'
        },
        {
            'name': 'Vendas por Dia da Semana',
            'map': map_sales_by_weekday,
            'reduce': lambda k,v: (k, {'Receita Total': sum(v), 'Número de Transações': len(v)}),
            'combiner': combiner_sum_values,
            'icon': "📅",
            'top_n': 7,
            'value_key': 'Receita Total',
            'plot_kind': 'bar'
        }
    ]

    for analysis in analyses:
        res = run_mapreduce(transactions, analysis['map'], reduce_func=analysis['reduce'], combiner_func=analysis['combiner'])
        res_sorted = sorted(res, key=lambda x: x[1].get('Receita Total',0) if isinstance(x[1], dict) else x[1], reverse=True)
        top_n = analysis['top_n'] or len(res_sorted)

        lines.append(f"\n{analysis['icon']} {analysis['name'].upper()}:")
        lines.append("-"*80)
        for item in res_sorted[:top_n]:
            key = item[0]
            val = item[1]
            if isinstance(val, dict):
                val_str = ", ".join(f"{k}: {v if isinstance(v,str) else (f'R$ {v:,.2f}' if 'Receita' in k or 'Valor' in k else f'{v:,}')}" for k,v in val.items())
            else:
                val_str = str(val)
            lines.append(f"{key} -> {val_str}")

        # Plota gráfico
        plot_results(analysis['name'], res, kind=analysis['plot_kind'], value_key=analysis['value_key'], top_n=top_n)

    with open(output_file, 'w', encoding='utf-8') as f:
        f.write("\n".join(lines))
    print(f"Resultados salvos em '{output_file}' e gráficos exibidos.")


# ---------------------------
# Main
# ---------------------------
if __name__ == "__main__":
    if not os.path.exists(INPUT_FILE):
        generate_synthetic_dataset(n=12000, filename=INPUT_FILE)
    transactions = read_transactions_from_file(INPUT_FILE)
    analyze_and_save_txt(transactions, OUTPUT_FILE)
