import argparse
from pyspark.sql import SparkSession
from pyspark.sql.functions import regexp_extract, to_timestamp
from pyspark.sql.types import IntegerType


def analyze_logs_spark(log_file: str, master: str = "local[*]"):
    spark = SparkSession.builder.master(master).appName("Log Analysis").getOrCreate()
    try:
        logs_df = spark.read.text(log_file)
        parsed_logs = logs_df.select(
            regexp_extract('value', r'^(\\S+)', 1).alias('ip'),
            regexp_extract('value', r'\[(.*?)\]', 1).alias('timestamp'),
            regexp_extract('value', r'"(\\S+)', 1).alias('method'),
            regexp_extract('value', r'"\\S+ (\\S+)', 1).alias('url'),
            regexp_extract('value', r'" (\\d{3})', 1).cast(IntegerType()).alias('status'),
            regexp_extract('value', r'" \\d{3} (\\d+)', 1).cast(IntegerType()).alias('size')
        )
        parsed_logs = parsed_logs.withColumn('timestamp_dt', to_timestamp('timestamp', 'dd/MMM/yyyy:HH:mm:ss'))
        parsed_logs.createOrReplaceTempView('logs')

        print("\n📊 TOP 10 URLs MAIS ACESSADAS:")
        spark.sql("""
            SELECT url, COUNT(*) as access_count
            FROM logs
            WHERE url != ''
            GROUP BY url
            ORDER BY access_count DESC
            LIMIT 10
        """).show(truncate=False)

        print("\n📊 DISTRIBUIÇÃO DE STATUS HTTP:")
        spark.sql("""
            SELECT status, COUNT(*) as cnt,
            ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM logs), 2) as pct
            FROM logs
            WHERE status IS NOT NULL
            GROUP BY status
            ORDER BY cnt DESC
        """).show(truncate=False)

        print("\n📊 TOP URLs POR BANDWIDTH (MB):")
        spark.sql("""
            SELECT url, ROUND(SUM(size)/1024.0/1024.0,4) as bandwidth_mb, COUNT(*) as hits
            FROM logs
            WHERE size IS NOT NULL AND url != ''
            GROUP BY url
            ORDER BY bandwidth_mb DESC
            LIMIT 10
        """).show(truncate=False)

        print("\n📊 DISTRIBUIÇÃO DE ACESSOS POR HORA:")
        spark.sql("""
            SELECT HOUR(timestamp_dt) as hr, COUNT(*) as accesses
            FROM logs
            WHERE timestamp_dt IS NOT NULL
            GROUP BY hr
            ORDER BY hr
        """).show(truncate=False)

        print("\n📊 IPs ÚNICOS POR HORA:")
        spark.sql("""
            SELECT HOUR(timestamp_dt) as hr, COUNT(DISTINCT ip) as unique_ips
            FROM logs
            WHERE timestamp_dt IS NOT NULL
            GROUP BY hr
            ORDER BY hr
        """).show(truncate=False)

        print("\n📊 TAXA DE ERROS (4xx e 5xx):")
        spark.sql("""
            SELECT
            CASE
            WHEN status >= 400 AND status < 500 THEN '4xx Client Error'
            WHEN status >= 500 THEN '5xx Server Error'
            ELSE '2xx/3xx Success'
            END as status_category,
            COUNT(*) as count,
            ROUND(COUNT(*) * 100.0 / (SELECT COUNT(*) FROM logs), 2) as percentage
            FROM logs
            WHERE status IS NOT NULL
            GROUP BY status_category
            ORDER BY count DESC
        """).show(truncate=False)

    finally:
        spark.stop()


def parse_args_logs():
    p = argparse.ArgumentParser()
    p.add_argument("--input", required=True)
    p.add_argument("--cores", type=int, default=2)
    return p.parse_args()


def main_logs():
    args = parse_args_logs()
    master = f"local[{args.cores}]"
    analyze_logs_spark(args.input, master=master)


if __name__ == "__main__":
    main_logs()