from pyspark.sql import SparkSession
from pyspark.sql.functions import (
    col, sum as spark_sum, count, avg, round as spark_round,
    month, year, hour, desc, dense_rank
)
from pyspark.sql.window import Window
import argparse

def sales_analysis_spark(sales_file: str, query: str = 'all'):
    spark = SparkSession.builder.appName("Sales Analysis").getOrCreate()

    try:
        df = spark.read.option("header", True).csv(sales_file, inferSchema=True)
        df = df.withColumn("total_value", col("quantity") * col("price"))
        df.createOrReplaceTempView("sales")

        if query in ('all', 'revenue_by_product'):
            print("\n💰 TOP 10 PRODUTOS POR RECEITA:")
            spark.sql("""
                SELECT product_name, ROUND(SUM(total_value),2) AS revenue
                FROM sales
                GROUP BY product_name
                ORDER BY revenue DESC
                LIMIT 10
            """).show(truncate=False)

        if query in ('all', 'revenue_by_category'):
            print("\n📊 RECEITA POR CATEGORIA:")
            spark.sql("""
                SELECT category, ROUND(SUM(total_value),2) AS revenue
                FROM sales
                GROUP BY category
                ORDER BY revenue DESC
            """).show(truncate=False)

        if query in ('all', 'revenue_by_region'):
            print("\n🗺️ VENDAS POR REGIÃO:")
            spark.sql("""
                SELECT region, ROUND(SUM(total_value),2) AS revenue
                FROM sales
                GROUP BY region
                ORDER BY revenue DESC
            """).show(truncate=False)

        if query in ('all', 'monthly_sales'):
            print("\n📅 VENDAS POR MÊS:")
            spark.sql("""
                SELECT YEAR(timestamp) AS year, MONTH(timestamp) AS month,
                ROUND(SUM(total_value),2) AS revenue
                FROM sales
                GROUP BY year, month
                ORDER BY year, month
            """).show(truncate=False)

        if query in ('all', 'top_products_by_category'):
            print("\n🥇 TOP 3 PRODUTOS POR CATEGORIA:")
            from pyspark.sql.window import Window
            from pyspark.sql.functions import dense_rank
            window_spec = Window.partitionBy("category").orderBy(desc("total_value"))
            ranked = df.groupBy("category", "product_name").agg(spark_sum("total_value").alias("total_value"))
            ranked = ranked.withColumn("rank", dense_rank().over(window_spec)).filter(col("rank") <= 3)
            ranked.show(truncate=False)

        if query in ('all', 'cohort_analysis'):
            print("\n👥 COHORT ANALYSIS (Vendas por Hora do Dia):")
            spark.sql("""
                SELECT HOUR(timestamp) AS hour, ROUND(AVG(total_value),2) AS avg_value
                FROM sales
                GROUP BY hour
                ORDER BY hour
            """).show(truncate=False)

    finally:
        spark.stop()

if __name__ == '__main__':
    parser = argparse.ArgumentParser()
    parser.add_argument('--input', required=True)
    parser.add_argument('--query', default='all')
    args = parser.parse_args()
    sales_analysis_spark(args.input, args.query)