from typing import List, Tuple, Dict
from collections import defaultdict
from datetime import datetime, timedelta
import re

# ==================== PADRÃO DE LOG ====================
LOG_PATTERN = r'(\S+) - - \[(.*?)\] "(\S+) (\S+) (\S+)" (\d+) (\d+)'

def parse_log_line(log_line: str) -> Dict:
    """Parse uma linha de log Apache"""
    match = re.match(LOG_PATTERN, log_line)
    if not match:
        return {}
    ip, timestamp, method, url, protocol, status, size = match.groups()
    return {
        'ip': ip,
        'timestamp': timestamp,
        'method': method,
        'url': url,
        'protocol': protocol,
        'status': status,
        'size': int(size)
    }

# ==================== MAPPERS ====================
def map_urls(log_line: str) -> Tuple[str, int]:
    parsed = parse_log_line(log_line)
    if parsed and 'url' in parsed:
        return (parsed['url'], 1)
    return ("INVALID", 0)

def reduce_urls(url: str, counts: List[int]) -> Tuple[str, int]:
    return (url, sum(counts))

def map_status(log_line: str) -> Tuple[str, int]:
    parsed = parse_log_line(log_line)
    if parsed and 'status' in parsed:
        return (parsed['status'], 1)
    return ("INVALID", 0)

def map_ips(log_line: str) -> Tuple[str, int]:
    parsed = parse_log_line(log_line)
    if parsed and 'ip' in parsed:
        return (parsed['ip'], 1)
    return ("INVALID", 0)

def map_hour(log_line: str) -> Tuple[int, int]:
    parsed = parse_log_line(log_line)
    if parsed and 'timestamp' in parsed:
        timestamp_str = parsed['timestamp'].split(" ")[0]
        try:
            dt = datetime.strptime(timestamp_str, "%d/%b/%Y:%H:%M:%S")
            return (dt.hour, 1)
        except ValueError:
            return (0, 0)
    return (0, 0)

# ==================== FRAMEWORK MAPREDUCE ====================
def mapreduce_generic(data: List[str], map_func, reduce_func=None) -> List[Tuple]:
    mapped = [map_func(item) for item in data]
    shuffled = defaultdict(list)
    for key, value in mapped:
        shuffled[key].append(value)
    if reduce_func:
        results = [reduce_func(key, values) for key, values in shuffled.items()]
    else:
        results = [(key, sum(values)) for key, values in shuffled.items()]
    return sorted(results, key=lambda x: x[1], reverse=True)

# ==================== DESAFIO 1: BANDWIDTH ANALYSIS ====================
def map_bandwidth(log_line: str) -> Tuple[str, int]:
    parsed = parse_log_line(log_line)
    if parsed and 'url' in parsed and 'size' in parsed:
        return (parsed['url'], parsed['size'])
    return ("INVALID", 0)

# ==================== DESAFIO 2: ERROR RATE POR HORA ====================
def map_error_rate(log_line: str) -> Tuple[int, Tuple[int, int]]:
    parsed = parse_log_line(log_line)
    if parsed and 'status' in parsed and 'timestamp' in parsed:
        timestamp_str = parsed['timestamp'].split(" ")[0]
        try:
            dt = datetime.strptime(timestamp_str, "%d/%b/%Y:%H:%M:%S")
            hour = dt.hour
            status_code = int(parsed['status'])
            is_error = 1 if 400 <= status_code < 600 else 0
            return (hour, (1, is_error))  # (total_reqs, total_errors)
        except ValueError:
            return (0, (0, 0))
    return (0, (0, 0))

def reduce_error_rate(hour: int, values: List[Tuple[int, int]]) -> Tuple[int, float]:
    total_reqs = sum(v[0] for v in values)
    total_errors = sum(v[1] for v in values)
    rate = (total_errors / total_reqs * 100) if total_reqs > 0 else 0
    return (hour, round(rate, 2))

# ==================== DESAFIO 3: USER SESSIONS ====================
def compute_sessions(data: List[str], timeout_minutes=30) -> Dict[str, int]:
    logs_by_ip = defaultdict(list)
    for line in data:
        parsed = parse_log_line(line)
        if parsed and parsed['timestamp']:
            timestamp_str = parsed['timestamp'].split(" ")[0]
            try:
                dt = datetime.strptime(timestamp_str, "%d/%b/%Y:%H:%M:%S")
                logs_by_ip[parsed['ip']].append(dt)
            except ValueError:
                continue

    sessions_per_ip = {}
    for ip, timestamps in logs_by_ip.items():
        timestamps.sort()
        sessions = 1
        for i in range(1, len(timestamps)):
            diff = timestamps[i] - timestamps[i - 1]
            if diff > timedelta(minutes=timeout_minutes):
                sessions += 1
        sessions_per_ip[ip] = sessions
    return sessions_per_ip

# ==================== DESAFIO 4: GEOGRAPHIC ANALYSIS ====================
def map_geo(log_line: str) -> Tuple[str, int]:
    # Exemplo fictício de geolocalização (pode ser substituído por API real)
    ip_country = {
        "192.168.0.1": "Brasil",
        "10.0.0.1": "EUA",
        "172.16.0.5": "Canadá"
    }
    parsed = parse_log_line(log_line)
    if parsed and 'ip' in parsed:
        country = ip_country.get(parsed['ip'], "Desconhecido")
        return (country, 1)
    return ("Desconhecido", 0)

# ==================== EXECUÇÃO PRINCIPAL ====================
if __name__ == "__main__":
    INPUT_FILE = "test_input.txt"
    OUTPUT_FILE = "results.txt"

    with open(INPUT_FILE, "r", encoding="utf-8") as f:
        logs = [line.strip() for line in f if line.strip()]

    with open(OUTPUT_FILE, "w", encoding="utf-8") as out:
        out.write("=" * 80 + "\n")
        out.write("EXERCÍCIO 2: ANÁLISE DE LOGS DE SERVIDOR WEB\n")
        out.write("=" * 80 + "\n")

        # 1️⃣ URLs mais acessadas
        out.write("\n📊 TOP 5 URLs MAIS ACESSADAS:\n")
        out.write("-" * 80 + "\n")
        url_results = mapreduce_generic(logs, map_urls)
        for i, (url, count) in enumerate(url_results[:5], 1):
            out.write(f"{i}. {url:30s} : {count:3d} acessos\n")

        # 2️⃣ Distribuição de status HTTP
        out.write("\n📊 DISTRIBUIÇÃO DE CÓDIGOS HTTP:\n")
        out.write("-" * 80 + "\n")
        status_results = mapreduce_generic(logs, map_status)
        for status, count in status_results:
            status_desc = {
                '200': 'OK',
                '201': 'Created',
                '404': 'Not Found',
                '500': 'Internal Server Error'
            }.get(status, 'Unknown')
            out.write(f"HTTP {status} ({status_desc:20s}) : {count:3d} requisições\n")

        # 3️⃣ IPs com mais requisições
        out.write("\n📊 TOP 5 IPs COM MAIS REQUISIÇÕES:\n")
        out.write("-" * 80 + "\n")
        ip_results = mapreduce_generic(logs, map_ips)
        for i, (ip, count) in enumerate(ip_results[:5], 1):
            out.write(f"{i}. {ip:20s} : {count:3d} requisições\n")

        # 4️⃣ Distribuição por hora
        out.write("\n📊 DISTRIBUIÇÃO DE ACESSOS POR HORA:\n")
        out.write("-" * 80 + "\n")
        hour_results = mapreduce_generic(logs, map_hour)
        for hour, count in sorted(hour_results, key=lambda x: x[0]):
            out.write(f"{hour:02d}:00 | {'█' * count} ({count})\n")

        # 💾 DESAFIO 1: Bandwidth por URL
        out.write("\n💾 BANDWIDTH (TOTAL DE BYTES) POR URL:\n")
        out.write("-" * 80 + "\n")
        bandwidth_results = mapreduce_generic(logs, map_bandwidth)
        for i, (url, total_bytes) in enumerate(bandwidth_results[:5], 1):
            out.write(f"{i}. {url:30s} : {total_bytes:,} bytes\n")

        # ⚠️ DESAFIO 2: Taxa de erro por hora
        out.write("\n⚠️ TAXA DE ERROS (4xx/5xx) POR HORA:\n")
        out.write("-" * 80 + "\n")
        error_results = mapreduce_generic(logs, map_error_rate, reduce_error_rate)
        for hour, error_rate in sorted(error_results, key=lambda x: x[0]):
            out.write(f"{hour:02d}:00 → {error_rate:.2f}% erros\n")

        # 👤 DESAFIO 3: Sessões por IP
        out.write("\n👤 SESSÕES DE USUÁRIOS (timeout 30min):\n")
        out.write("-" * 80 + "\n")
        sessions = compute_sessions(logs)
        for ip, session_count in sorted(sessions.items(), key=lambda x: x[1], reverse=True)[:5]:
            out.write(f"{ip:20s} : {session_count} sessões\n")

        # 🌍 DESAFIO 4: Acessos por país
        out.write("\n🌍 ACESSOS POR PAÍS:\n")
        out.write("-" * 80 + "\n")
        geo_results = mapreduce_generic(logs, map_geo)
        for country, count in geo_results:
            out.write(f"{country:15s} : {count:3d} acessos\n")

    print(f"✅ Análise concluída! Resultados salvos em: {OUTPUT_FILE}")
