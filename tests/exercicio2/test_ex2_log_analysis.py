import pytest
from datetime import datetime
from pathlib import Path
import sys
from collections import defaultdict

# Adiciona o caminho do módulo principal
sys.path.insert(0, str(Path(__file__).parent.parent.parent / "exercicio2"))

from ex2_log_analysis import (
    parse_log_line,
    map_urls,
    reduce_urls,
    map_status,
    map_ips,
    map_hour,
    mapreduce_generic,
)

# -------------------------
# FIXTURES
# -------------------------
@pytest.fixture
def sample_log():
    return '192.168.1.100 - - [01/Jan/2025:08:30:45 +0000] "GET /index.html HTTP/1.1" 200 1234'

@pytest.fixture
def invalid_log():
    return "INVALID LOG ENTRY WITHOUT FORMAT"

@pytest.fixture
def sample_logs():
    return [
        '192.168.1.100 - - [01/Jan/2025:08:30:45 +0000] "GET /index.html HTTP/1.1" 200 1234',
        '192.168.1.101 - - [01/Jan/2025:09:31:12 +0000] "GET /about.html HTTP/1.1" 404 2345',
        '192.168.1.102 - - [01/Jan/2025:10:32:33 +0000] "POST /api/data HTTP/1.1" 201 567',
        '192.168.1.100 - - [01/Jan/2025:10:35:45 +0000] "GET /index.html HTTP/1.1" 200 1234',
    ]

# -------------------------
# TESTES UNITÁRIOS
# -------------------------
def test_parse_log_line_valid(sample_log):
    result = parse_log_line(sample_log)
    assert isinstance(result, dict)
    assert result["ip"] == "192.168.1.100"
    assert result["method"] == "GET"
    assert result["url"] == "/index.html"
    assert result["status"] == "200"

def test_parse_log_line_invalid(invalid_log):
    result = parse_log_line(invalid_log)
    assert result == {}

def test_map_urls(sample_log, invalid_log):
    assert map_urls(sample_log) == ("/index.html", 1)
    assert map_urls(invalid_log) == ("INVALID", 0)

def test_reduce_urls():
    assert reduce_urls("/index.html", [1, 1, 1]) == ("/index.html", 3)

def test_map_status(sample_log, invalid_log):
    assert map_status(sample_log) == ("200", 1)
    assert map_status(invalid_log) == ("INVALID", 0)

def test_map_ips(sample_log, invalid_log):
    assert map_ips(sample_log) == ("192.168.1.100", 1)
    assert map_ips(invalid_log) == ("INVALID", 0)

def test_map_hour(sample_log, invalid_log):
    hour, count = map_hour(sample_log)
    assert isinstance(hour, int)
    assert hour == 8
    assert count == 1
    hour2, count2 = map_hour(invalid_log)
    assert (hour2, count2) == (0, 0)

def test_mapreduce_generic_urls(sample_logs):
    result = mapreduce_generic(sample_logs, map_urls, reduce_urls)
    urls = dict(result)
    assert "/index.html" in urls
    assert urls["/index.html"] == 2  # aparece duas vezes

def test_mapreduce_generic_status(sample_logs):
    result = mapreduce_generic(sample_logs, map_status)
    statuses = dict(result)
    assert statuses["200"] == 2
    assert statuses["404"] == 1
    assert statuses["201"] == 1

def test_mapreduce_generic_ips(sample_logs):
    result = mapreduce_generic(sample_logs, map_ips)
    ips = dict(result)
    assert ips["192.168.1.100"] == 2

def test_mapreduce_generic_hour(sample_logs):
    result = mapreduce_generic(sample_logs, map_hour)
    hours = dict(result)
    assert hours[8] == 1
    assert hours[10] == 2

# -------------------------
# TESTE DE INTEGRAÇÃO COM ARQUIVO
# -------------------------
def test_file_input_output(tmp_path, sample_logs):
    # Cria arquivo test_input.txt
    input_path = tmp_path / "test_input.txt"
    input_path.write_text("\n".join(sample_logs), encoding="utf-8")

    output_path = tmp_path / "results.txt"

    # Lê o conteúdo e processa com mapreduce
    logs = input_path.read_text(encoding="utf-8").splitlines()

    url_results = mapreduce_generic(logs, map_urls)
    status_results = mapreduce_generic(logs, map_status)
    ip_results = mapreduce_generic(logs, map_ips)
    hour_results = mapreduce_generic(logs, map_hour)

    with open(output_path, "w", encoding="utf-8") as f:
        f.write("=" * 80 + "\n")
        f.write("EXERCÍCIO 2: ANÁLISE DE LOGS DE SERVIDOR WEB\n")
        f.write("=" * 80 + "\n\n")

        f.write("TOP 5 URLs MAIS ACESSADAS:\n")
        for i, (url, count) in enumerate(url_results[:5], 1):
            f.write(f"{i}. {url:30s} : {count:3d} acessos\n")

        f.write("\nDISTRIBUIÇÃO DE CÓDIGOS HTTP:\n")
        for status, count in status_results:
            f.write(f"{status:>3s}: {count} requisições\n")

        f.write("\nTOP 5 IPs COM MAIS REQUISIÇÕES:\n")
        for i, (ip, count) in enumerate(ip_results[:5], 1):
            f.write(f"{i}. {ip:20s} : {count:3d} requisições\n")

        f.write("\nDISTRIBUIÇÃO DE ACESSOS POR HORA:\n")
        for hour, count in sorted(hour_results, key=lambda x: x[0]):
            f.write(f"{hour:02d}:00 - {count} acessos\n")

    # Validações
    assert output_path.exists()
    text = output_path.read_text(encoding="utf-8")
    assert "EXERCÍCIO 2: ANÁLISE DE LOGS DE SERVIDOR WEB" in text
    assert "/index.html" in text
    assert "200" in text
    assert "192.168.1.100" in text
