from typing import List, Tuple, Dict
from collections import defaultdict, Counter

def map_function(document: str) -> List[Tuple[str, int]]:
    """Função MAP: limpa o texto e conta as ocorrências de cada palavra."""
    document = ''.join(ch for ch in document if ch.isalnum() or ch.isspace())
    document = document.lower()
    words = document.split()
    counts = Counter(words)
    return list(counts.items())


def shuffle_and_sort(mapped_values: List[Tuple[str, int]]) -> Dict[str, List[int]]:
    """Função SHUFFLE: agrupa as palavras iguais."""
    grouped = defaultdict(list)
    for key, value in mapped_values:
        grouped[key].append(value)
    return dict(grouped)


def reduce_function(key: str, values: List[int]) -> Tuple[str, int]:
    """Função REDUCE: soma as ocorrências de cada palavra."""
    total = sum(values)
    return (key, total)


def mapreduce(documents: List[str]) -> List[Tuple[str, int]]:
    """Executa o pipeline completo do MapReduce."""
    mapped = []
    for doc in documents:
        mapped.extend(map_function(doc))
    grouped = shuffle_and_sort(mapped)
    reduced = [reduce_function(key, values) for key, values in grouped.items()]
    reduced.sort(key=lambda x: x[1], reverse=True)
    return reduced


if __name__ == "__main__":
    input_path = "test_input.txt"
    output_path = "results.txt"

    print("=" * 60)
    print("EXERCÍCIO 1: WORDCOUNT COM MAPREDUCE (ARQUIVOS)")
    print("=" * 60)

    try:
        with open(input_path, "r", encoding="utf-8") as f:
            text = f.read()

        results = mapreduce([text])

        with open(output_path, "w", encoding="utf-8") as f:
            f.write("=" * 62 + "\n")
            f.write("EXERCÍCIO 1: WORDCOUNT COM MAPREDUCE\n")
            f.write("=" * 62 + "\n\n")
            f.write(f"Total de palavras únicas: {len(results)}\n\n")
            f.write("-" * 62 + "\n")
            
            for word, count in results:
                f.write(f"{word:20s}: {count}\n")

        print(f"\nProcessamento concluído!")
        print(f"Arquivo de entrada: {input_path}")
        print(f"Arquivo de saída:   {output_path}")
        print(f"\nTotal de palavras únicas: {len(results)}")

    except FileNotFoundError:
        print(f"Erro: o arquivo '{input_path}' não foi encontrado.")
