# spark_session.py
from pyspark.sql import SparkSession
import os

JARS_DIR = "/opt/airflow/spark_app/jar_files/jars"
EXECUTOR_JARS = "/opt/spark/app/jar_files/jars"
DRIVER_JARS   = "/opt/airflow/spark_app/jar_files/jars"

# spark.jars jar fayllarini drivere tanitmaqla yanasi hemde sebeke uzerinden onlari worker daxilindeki executorlara oturur (JVM prosesleri ucun bu lazimdir). Ama bu halda fayllar dasinmali olur ve proses yubanir lakin driver ve executorlar ucun extraClassPath istifade etdikde, driver jarlari yene gorur ustegel executorlarda jar fayllarini worker containerden goturmus olur (sadece jar fayllarinin yolunu workerlere tanidiriq (bind mount)). Bele olan halda artiq jar fayllari sebeke uzerinden dasinmir.

def create_spark_session(app_name):
    spark = (SparkSession.builder
        .appName(app_name)
        .master("spark://spark-master:7077")
        .config("spark.driver.extraClassPath",   f"{DRIVER_JARS}/*")
        .config("spark.executor.extraClassPath", f"{EXECUTOR_JARS}/*")
        .config("spark.driver.memory", "1g")         # driver yalniz idare edir
        .config("spark.executor.cores", "1")          # bir executor = 1 slot
        .config("spark.executor.memory", "1g")        # bir executor = 1 GB
        .config("spark.cores.max", "6")               # bu tetbiq maksimum 6 nuve, yeni 6 executor
        .config("spark.sql.shuffle.partitions", "8")  # default 200-dur
        .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
        .config("spark.sql.catalog.spark_catalog", "org.apache.spark.sql.delta.catalog.DeltaCatalog")
        .config("spark.sql.session.timeZone", "Asia/Baku")
        .config("spark.driver.extraJavaOptions",   "-Duser.timezone=Asia/Baku")
        .config("spark.executor.extraJavaOptions", "-Duser.timezone=Asia/Baku")
        .getOrCreate())

    hconf = spark.sparkContext._jsc.hadoopConfiguration()
    #hconf.set("fs.s3a.endpoint", "http://minio.local:9000")
    hconf.set("fs.s3a.endpoint", "http://minio:9000")
    hconf.set("fs.s3a.access.key", os.getenv("MINIO_ACCESS_KEY"))
    hconf.set("fs.s3a.secret.key", os.getenv("MINIO_SECRET_KEY"))
    hconf.set("fs.s3a.path.style.access", "true")
    hconf.set("fs.s3a.connection.ssl.enabled", "false")
    hconf.set("fs.s3a.impl", "org.apache.hadoop.fs.s3a.S3AFileSystem")
    return spark