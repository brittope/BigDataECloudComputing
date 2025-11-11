import argparse
import os
import re
import time
from pyspark import SparkContext, SparkConf
from pyspark.sql import SparkSession
from pyspark.sql.functions import explode, split, lower, regexp_replace, col, desc


def wordcount_rdd(input_file: str, output_dir: str = None, master: str = "local[*]"):
    conf = SparkConf().setMaster(master).setAppName("WordCount RDD")
    sc = SparkContext(conf=conf)

    try:
        start = time.time()
        text_file = sc.textFile(input_file)

        counts = (
            text_file
            .map(lambda line: line.lower())
            .map(lambda line: re.sub(r"[^a-z\s]", " ", line))
            .flatMap(lambda line: line.split())
            .filter(lambda w: w != "")
            .map(lambda w: (w, 1))
            .reduceByKey(lambda a, b: a + b)
            .sortBy(lambda x: x[1], ascending=False)
        )

        top_20 = counts.take(20)
        print("\n📊 Top 20 Palavras (RDD):")
        for word, cnt in top_20:
            print(f"{word:20s}: {cnt:,}")

        if output_dir:
            counts.map(lambda x: f"{x[0]}\t{x[1]}").saveAsTextFile(output_dir)

        elapsed = time.time() - start
        print(f"\n⏱️ Tempo (RDD): {elapsed:.2f}s")
        return elapsed

    finally:
        sc.stop()


def wordcount_dataframe(input_file: str, output_dir: str = None, master: str = "local[*]", explain_plan: bool = False):
    spark = SparkSession.builder.master(master).appName("WordCount DataFrame").getOrCreate()
    spark.sparkContext.setLogLevel("ERROR")

    try:
        start = time.time()
        df = spark.read.text(input_file)

        word_counts = (
            df
            .select(lower(col("value")).alias("line"))
            .select(regexp_replace(col("line"), "[^a-z ]", " ").alias("line"))
            .select(explode(split(col("line"), "\\s+")).alias("word"))
            .filter(col("word") != "")
            .groupBy("word")
            .count()
            .orderBy(desc("count"))
        )

        print("\n📊 Top 20 Palavras (DataFrame):")
        word_counts.show(20, truncate=False)

        if explain_plan:
            print("\n🧠 Plano de Execução:")
            word_counts.explain(True)

        if output_dir:
            word_counts.write.mode("overwrite").parquet(output_dir)

        elapsed = time.time() - start
        print(f"\n⏱️ Tempo (DataFrame): {elapsed:.2f}s")
        return elapsed

    finally:
        spark.stop()


def wordcount_sql(input_file: str, master: str = "local[*]", explain_plan: bool = False):
    spark = SparkSession.builder.master(master).appName("WordCount SQL").getOrCreate()
    spark.sparkContext.setLogLevel("ERROR")

    try:
        df = spark.read.text(input_file)
        df.createOrReplaceTempView("documents")

        sql_query = """
        SELECT word, COUNT(*) AS cnt
        FROM (
            SELECT explode(split(regexp_replace(lower(value), '[^a-z ]', ' '), '\\s+')) AS word
            FROM documents
        ) t
        WHERE word <> ''
        GROUP BY word
        ORDER BY cnt DESC
        """

        word_counts = spark.sql(sql_query)

        print("\n📊 Top 20 Palavras (SQL):")
        word_counts.show(20, truncate=False)

        if explain_plan:
            print("\n🧠 Plano de Execução:")
            word_counts.explain(True)

        return 0

    finally:
        spark.stop()


def parse_args_wordcount():
    parser = argparse.ArgumentParser(description="WordCount com PySpark")
    parser.add_argument("--input", required=True, help="Caminho do arquivo de entrada")
    parser.add_argument("--output", default=None, help="Diretório de saída (opcional)")
    parser.add_argument("--mode", choices=["rdd", "df", "sql"], default="df", help="Modo de execução")
    parser.add_argument("--cores", type=int, default=2, help="Número de núcleos locais")
    parser.add_argument("--explain", action="store_true", help="Exibir plano de execução")
    return parser.parse_args()


def main_wordcount():
    args = parse_args_wordcount()
    # resolve master
    master = f"local[{args.cores}]"

    # Normalize / find input file robustly: allow passing just a basename or a path inside exercicio5/data
    input_path = args.input
    if not os.path.isabs(input_path) and not os.path.exists(input_path):
        base = os.path.basename(input_path)
        candidates = [
            input_path,
            os.path.join(os.getcwd(), input_path),
            os.path.join(os.path.dirname(__file__), input_path),
            os.path.join(os.path.dirname(__file__), 'data', base),
            os.path.join(os.getcwd(), 'exercicio5', 'data', base),
        ]
        found = None
        for c in candidates:
            if os.path.exists(c):
                found = c
                break
        if found:
            input_path = found
        else:
            raise FileNotFoundError(f"Arquivo de entrada não encontrado. Procurado em: {candidates}")

    if args.mode == "rdd":
        wordcount_rdd(input_path, args.output, master=master)
    elif args.mode == "df":
        wordcount_dataframe(input_path, args.output, master=master, explain_plan=args.explain)
    else:
        wordcount_sql(input_path, master=master, explain_plan=args.explain)


if __name__ == "__main__":
    main_wordcount()
