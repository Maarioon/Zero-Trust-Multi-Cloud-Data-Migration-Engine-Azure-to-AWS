from pyspark.sql import SparkSession

# Credentials are injected by Vault-issued, short-lived leases (environment variables / Hadoop credential provider);
# nothing secret is stored in this file.
spark = SparkSession.builder.appName("MultiCloudMigration").getOrCreate()

src = spark.read.parquet("wasbs://container@account.blob.core.windows.net/data/")

(src.write.option("encryption", "aws:kms")
    .mode("overwrite")
    .parquet("s3a://migrated-enterprise-data/"))
