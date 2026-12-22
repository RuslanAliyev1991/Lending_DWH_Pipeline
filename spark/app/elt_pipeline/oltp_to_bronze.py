import spark_session, os, argparse 
from datetime import datetime, timedelta
from pyspark.sql import functions as f, types as t
from delta.tables import DeltaTable 

#os.environ['SPARK_LOCAL_IP'] = '192.168.10.167'
#.option("url", "jdbc:postgresql://source.local:5433/source_db")

parser = argparse.ArgumentParser()
parser.add_argument("--processing_date")
args = parser.parse_args()
start = args.processing_date.split(" ")[0] # bu bize string qaytarir
end = datetime.strptime(start, "%Y-%m-%d") + timedelta(days=1)


JDBC_URL = f"jdbc:postgresql://postgres_oltp_service:5432/{os.getenv('OLTP_DB')}"

spark = spark_session.create_spark_session("oltp_to_bronze")
def readPostgresTable(sql):
    return (
        spark.read
        .format("jdbc")
        .option("url", JDBC_URL)
        .option("query", sql)            # dbtable evezine postgrese geden sql sorgusu
        .option("user", os.getenv("OLTP_USER"))
        .option("password", os.getenv("OLTP_PASSWORD"))
        .option("driver", "org.postgresql.Driver")
        .load()
    )

def incremental_or_full_load_bronze(table_name, date_column, bronze_path):
    if DeltaTable.isDeltaTable(spark, bronze_path):
        sql=f"SELECT * FROM {table_name} WHERE {date_column} >= '{start}' and {date_column} < '{end}'"
        # 2026-12-11=2026-12-11 00:00:00
    else:
        sql=f"SELECT * FROM {table_name}"

    df = readPostgresTable(sql)
    df=df\
        .withColumn("processing_date", f.to_date(f.lit(start)))\
        .withColumn("load_date", f.to_date(f.col(date_column)))\
        .withColumn("_extracted_at", f.current_timestamp())
    df.write.partitionBy("load_date").format("delta").mode("append").save(bronze_path)
    print(f"{table_name} ugurla icra olundu!")

incremental_or_full_load_bronze("customers", "updated_at", "s3a://bronze/customers")
incremental_or_full_load_bronze("loans", "updated_at", "s3a://bronze/loans")
incremental_or_full_load_bronze("payments", "created_at", "s3a://bronze/payments")
incremental_or_full_load_bronze("branches", "updated_at", "s3a://bronze/branches")
incremental_or_full_load_bronze("cities", "updated_at", "s3a://bronze/cities")
incremental_or_full_load_bronze("loan_product_categories", "updated_at", "s3a://bronze/loan_product_categories")
incremental_or_full_load_bronze("loan_products", "updated_at", "s3a://bronze/loan_products")

        



