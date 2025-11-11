import time, argparse, random, string, os
from ex5_1_spark_wordcount import wordcount_rdd, wordcount_dataframe

def generate_text_file(path: str, size_mb: int):
    with open(path, 'w') as f:
        chars = ''.join(random.choices(string.ascii_lowercase + ' ', k=1024*1024))
    for _ in range(size_mb):
        f.write(chars)

def wordcount_pure(file_path):
    with open(file_path, 'r') as f:
        text = f.read().lower()
        words = [w for w in text.split() if w.isalpha()]
        counts = {}
    for w in words:
        counts[w] = counts.get(w, 0) + 1
    return sorted(counts.items(), key=lambda x: x[1], reverse=True)

def benchmark(sizes, cores):
    results = []
    for size in sizes:
        fname = f"data/test_{size}MB.txt"
        if not os.path.exists(fname):
            generate_text_file(fname, size)

        print(f"\n📏 Testando {size}MB...")

        start = time.perf_counter()
        wordcount_pure(fname)
        t_py = time.perf_counter() - start

        start = time.perf_counter()
        wordcount_rdd(fname, f"output_rdd_{size}")
        t_rdd = time.perf_counter() - start

        start = time.perf_counter()
        wordcount_dataframe(fname, f"output_df_{size}")
        t_df = time.perf_counter() - start

        results.append((size, t_py, t_rdd, t_df))
        print(f"Python: {t_py:.2f}s | Spark RDD: {t_rdd:.2f}s | Spark DF: {t_df:.2f}s")

        with open('benchmark_results.csv', 'w') as f:
            f.write('Size_MB,Python,PySpark_RDD,PySpark_DF\n')
            for s, py, rdd, df in results:
                f.write(f"{s},{py:.2f},{rdd:.2f},{df:.2f}\n")

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--sizes', nargs='+', type=int, default=[1, 10, 100])
    parser.add_argument('--cores', type=int, default=2)
    args = parser.parse_args()
    benchmark(args.sizes, args.cores)