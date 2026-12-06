"""Export the ZIP registry to JSON using a local Spark session."""

import argparse
from pathlib import Path

from zip_registry import ZONE_REGISTRY, get_zone_multiplier


def create_zone_registry_dataframe(spark):
    """Create a Spark DataFrame containing the registered ZIP zones."""
    from pyspark.sql.types import DoubleType, StringType, StructField, StructType

    rows = [
        (
            zip_code,
            zone["city"],
            zone["state"],
            float(zone["lat"]),
            float(zone["lon"]),
            float(get_zone_multiplier(zip_code)),
        )
        for zip_code, zone in ZONE_REGISTRY.items()
    ]
    schema = StructType(
        [
            StructField("zip_code", StringType(), False),
            StructField("city", StringType(), False),
            StructField("state", StringType(), False),
            StructField("lat", DoubleType(), False),
            StructField("lon", DoubleType(), False),
            StructField("zone_multiplier", DoubleType(), False),
        ]
    )
    return spark.createDataFrame(rows, schema=schema)


def export_zone_registry(output_path):
    """Write the registry as Spark JSON output under ``output_path``."""
    from pyspark.sql import SparkSession

    output = Path(output_path)
    spark = (
        SparkSession.builder.appName("DTSJCB-ZIP-Registry")
        .master("local[*]")
        .getOrCreate()
    )
    try:
        dataframe = create_zone_registry_dataframe(spark)
        dataframe.write.mode("overwrite").json(str(output))
    finally:
        spark.stop()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "output",
        nargs="?",
        default="data/zone_registry.json",
        help="Spark JSON output directory (default: data/zone_registry.json)",
    )
    args = parser.parse_args()
    export_zone_registry(args.output)


if __name__ == "__main__":
    main()
