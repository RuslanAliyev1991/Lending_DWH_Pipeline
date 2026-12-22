import spark_session, os, argparse 
from datetime import datetime, timedelta
from pyspark.sql import functions as f, types as t, Window
from delta.tables import DeltaTable

parser = argparse.ArgumentParser()
parser.add_argument("--processing_date")
args = parser.parse_args()
processing_date = args.processing_date.split(" ")[0] # bu bize string qaytarir

spark = spark_session.create_spark_session("bronze_to_silver")

def incremental_or_full_load_silver(table_name, date_column, silver_path):
    window_spec = Window.partitionBy("id").orderBy(f.col(date_column).desc(), f.col("_extracted_at").desc())
    if DeltaTable.isDeltaTable(spark, silver_path):
        df_bronze=spark.read.format("delta").load(f"s3a://bronze/{table_name}").filter(f.col("load_date") == processing_date)
        df_bronze_to_silver = df_bronze \
            .withColumn("row_number", f.row_number().over(window_spec))\
            .withColumn("transformation_at", f.current_timestamp())\
            .filter(f.col("row_number") == 1).drop("row_number", "_extracted_at")

        target_silver_table = DeltaTable.forPath(spark, silver_path)
        (
            target_silver_table.alias("target")
            .merge(source=df_bronze_to_silver.alias("source"), condition="source.id=target.id")
            .whenMatchedUpdateAll(condition=f"source.{date_column} > target.{date_column}")
            .whenNotMatchedInsertAll()
            .execute()
        )
        print(f"{table_name}: MERGE (Upsert) ugurla icra olundu!")
    else:
        df_bronze=spark.read.format("delta").load(f"s3a://bronze/{table_name}")
        df_bronze_to_silver = df_bronze \
            .withColumn("row_number", f.row_number().over(window_spec))\
            .withColumn("transformation_at", f.current_timestamp())\
            .filter(f.col("row_number") == 1).drop("row_number", "_extracted_at")
        
        df_bronze_to_silver.write.format("delta").mode("overwrite").save(silver_path)      
        print(f"{table_name}: Silver cedveli yaradildi!")

incremental_or_full_load_silver("customers", "updated_at", "s3a://silver/customers")
incremental_or_full_load_silver("loans", "updated_at", "s3a://silver/loans")
incremental_or_full_load_silver("payments", "created_at", "s3a://silver/payments")
incremental_or_full_load_silver("branches", "updated_at", "s3a://silver/branches")
incremental_or_full_load_silver("cities", "updated_at", "s3a://silver/cities")
incremental_or_full_load_silver("loan_product_categories", "updated_at", "s3a://silver/loan_product_categories")
incremental_or_full_load_silver("loan_products", "updated_at", "s3a://silver/loan_products")
















