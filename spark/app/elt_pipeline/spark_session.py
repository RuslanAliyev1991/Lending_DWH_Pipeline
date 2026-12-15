# spark_session.py
from pyspark.sql import SparkSession
import os

JARS_DIR = "/opt/airflow/spark_app/jar_files/jars"

def create_spark_session(app_name):
    spark = SparkSession.builder \
        .appName(app_name) \
        .master("spark://spark-master:7077") \
        .config("spark.jars", ",".join([
            f"{JARS_DIR}/org.postgresql_postgresql-42.6.0.jar",
            f"{JARS_DIR}/org.apache.hadoop_hadoop-aws-3.3.4.jar",
            f"{JARS_DIR}/com.amazonaws_aws-java-sdk-bundle-1.12.262.jar",
            f"{JARS_DIR}/io.delta_delta-spark_2.12-3.2.0.jar",
            f"{JARS_DIR}/io.delta_delta-storage-3.2.0.jar"
        ]))\
        .config("spark.driver.memory", "1g")         # driver yalniz idare edir
        .config("spark.executor.cores", "1")          # bir executor = 1 slot
        .config("spark.executor.memory", "1g")        # bir executor = 1 GB
        .config("spark.cores.max", "6")               # bu tetbiq maksimum 6 nuve, yeni 6 executor
        .config("spark.sql.shuffle.partitions", "8")  # default 200-dur
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
        .getOrCreate()

    hconf = spark.sparkContext._jsc.hadoopConfiguration()
    #hconf.set("fs.s3a.endpoint", "http://minio.local:9000")
    hconf.set("fs.s3a.endpoint", "http://minio:9000")
    hconf.set("fs.s3a.access.key", os.getenv("MINIO_ACCESS_KEY"))
    hconf.set("fs.s3a.secret.key", os.getenv("MINIO_SECRET_KEY"))
    hconf.set("fs.s3a.path.style.access", "true")
    hconf.set("fs.s3a.connection.ssl.enabled", "false")
    hconf.set("fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")
    return spark