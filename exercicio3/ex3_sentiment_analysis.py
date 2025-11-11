from collections import defaultdict, Counter
from datetime import datetime
import re

# ==================== PALAVRAS POSITIVAS E NEGATIVAS ====================
POSITIVE_WORDS = {"excelente", "ótimo", "bom", "maravilhoso", "perfeito", "adorei", "incrível", "fantástico", "super", "top", "amei"}
NEGATIVE_WORDS = {"ruim", "péssimo", "horrível", "terrível", "decepcionante", "odiei", "defeito", "problema", "insatisfeito", "pior", "lixo", "arrependido", "fraude"}

# ==================== FUNÇÕES DE LIMPEZA E TOKENIZAÇÃO ====================
def limpar_texto(texto: str) -> str:
    """Remove pontuação, números e coloca em minúsculas"""
    texto = re.sub(r"[^a-zA-ZÀ-ÿ\s]", "", texto)
    return texto.lower().strip()

def tokenize(texto: str):
    """Tokeniza mantendo apenas palavras positivas ou negativas"""
    palavras = limpar_texto(texto).split()
    return [p for p in palavras if p in POSITIVE_WORDS or p in NEGATIVE_WORDS]

# ==================== FUNÇÃO DE ANÁLISE DE SENTIMENTO ====================
def analyze_sentiment_vader(texto: str) -> str:
    """Calcula sentimento baseado em palavras positivas e negativas"""
    tokens = tokenize(texto)
    score = sum(1 for t in tokens if t in POSITIVE_WORDS) - sum(1 for t in tokens if t in NEGATIVE_WORDS)
    if score > 0:
        return "positivo"
    elif score < 0:
        return "negativo"
    return "neutro"

# ==================== CARREGAR REVIEWS ====================
def load_reviews(path: str):
    """Lê arquivo no formato PROD_ID<TAB>RATING<TAB>TEXTO"""
    reviews = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            if not line.strip():
                continue
            parts = line.strip().split("\t")
            if len(parts) < 3:
                continue
            prod_id, rating, texto = parts[0], int(parts[1]), parts[2]
            sentiment = analyze_sentiment_vader(texto)
            tokens = tokenize(texto)
            reviews.append({
                "product": prod_id,
                "rating": rating,
                "text": texto,
                "sentiment": sentiment,
                "tokens": tokens
            })
    return reviews

# ==================== ANÁLISES ====================
def analyze_by_sentiment(reviews):
    return Counter(r["sentiment"] for r in reviews)

def analyze_by_product(reviews):
    stats = defaultdict(lambda: {"count": 0, "avg_rating": 0, "pos": 0, "neg": 0})
    for r in reviews:
        prod = stats[r["product"]]
        prod["count"] += 1
        prod["avg_rating"] += r["rating"]
        if r["sentiment"] == "positivo":
            prod["pos"] += 1
        elif r["sentiment"] == "negativo":
            prod["neg"] += 1
    for p in stats.values():
        p["avg_rating"] /= p["count"]
    return stats

def top_words_by_sentiment(reviews, top_n=5):
    words = defaultdict(list)
    for r in reviews:
        words[r["sentiment"]].extend(r["tokens"])
    return {s: Counter(w).most_common(top_n) for s, w in words.items()}

def concordancia_rating_sentimento(reviews):
    concordantes = 0
    for r in reviews:
        if (r["rating"] >= 4 and r["sentiment"] == "positivo") or \
           (r["rating"] <= 2 and r["sentiment"] == "negativo") or \
           (r["rating"] == 3 and r["sentiment"] == "neutro"):
            concordantes += 1
    return concordantes / len(reviews) * 100

def identificar_aspectos(reviews):
    aspectos = {"qualidade": 0, "preço": 0, "entrega": 0, "durabilidade": 0}
    for r in reviews:
        txt = r["text"].lower()
        for asp in aspectos:
            if asp in txt:
                aspectos[asp] += 1
    return aspectos

def recomendar_produtos(stats):
    ranking = sorted(stats.items(), key=lambda x: (x[1]["avg_rating"], x[1]["pos"]), reverse=True)
    return [r[0] for r in ranking[:3]]

# ==================== EXECUÇÃO PRINCIPAL ====================
def main():
    path = "test_input.txt"
    reviews = load_reviews(path)

    result_lines = []

    # 1. Distribuição geral
    result_lines.append("\n😊 DISTRIBUIÇÃO GERAL DE SENTIMENTOS:")
    result_lines.append("-" * 80)
    sentiment_dist = analyze_by_sentiment(reviews)
    total = sum(sentiment_dist.values())
    for sentiment, count in sorted(sentiment_dist.items()):
        pct = (count / total) * 100
        bar = "█" * int(pct / 5)
        result_lines.append(f"{sentiment.capitalize():15s} : {count:2d} ({pct:5.1f}%) {bar}")

    # 2. Análise por produto
    result_lines.append("\n📦 ANÁLISE POR PRODUTO:")
    result_lines.append("-" * 80)
    stats = analyze_by_product(reviews)
    for prod, data in stats.items():
        result_lines.append(
            f"{prod} → {data['count']} reviews | Média: {data['avg_rating']:.1f} | "
            f"Positivos: {data['pos']} | Negativos: {data['neg']}"
        )

    # 3. Top palavras
    result_lines.append("\n📝 TOP PALAVRAS POR SENTIMENTO:")
    result_lines.append("-" * 80)
    tops = top_words_by_sentiment(reviews)
    for s, words in tops.items():
        result_lines.append(f"{s.capitalize():10s}: {', '.join(f'{w}({c})' for w, c in words)}")

    # 4. Concordância
    result_lines.append("\n🔍 ANÁLISE DE CONCORDÂNCIA (Rating vs Sentimento):")
    result_lines.append("-" * 80)
    conc = concordancia_rating_sentimento(reviews)
    result_lines.append(f"Concordância: {conc:.1f}%")

    # 5. Aspectos
    result_lines.append("\n🧩 ASPECTOS MENCIONADOS:")
    result_lines.append("-" * 80)
    aspectos = identificar_aspectos(reviews)
    for asp, c in aspectos.items():
        result_lines.append(f"{asp.capitalize():15s}: {c}")

    # 6. Recomendações
    result_lines.append("\n⭐ RECOMENDAÇÕES DE PRODUTOS:")
    result_lines.append("-" * 80)
    recomendados = recomendar_produtos(stats)
    result_lines.append(", ".join(recomendados))

    # Salvar no arquivo
    output_path = "results.txt"
    with open(output_path, "w", encoding="utf-8") as f:
        f.write("\n".join(result_lines))

    return output_path

# ==================== EXECUTAR ====================
if __name__ == "__main__":
    path_result = main()
    print(f"Análise concluída. Arquivo gerado em: {path_result}")
