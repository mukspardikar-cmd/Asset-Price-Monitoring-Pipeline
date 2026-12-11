
import boto3
import json
import os
import logging
from datetime import date


BUCKET_NAME = "mukta-asset-price-monitoring"


def upload_to_s3(data, asset_type):
    """Upload raw API response as JSON to AWS S3."""

    if data is None:
        logging.warning("No %s data available for S3 upload", asset_type)
        return False

    s3 = boto3.client(
        "s3",
        region_name=os.getenv("AWS_DEFAULT_REGION", "ap-south-1")
    )

    today = date.today().isoformat()

    file_key = f"raw/{asset_type}/{asset_type}_{today}.json"

    try:
        s3.put_object(
            Bucket=BUCKET_NAME,
            Key=file_key,
            Body=json.dumps(data, indent=2),
            ContentType="application/json"
        )

        logging.info("Uploaded %s data to S3: %s", asset_type, file_key)
        print(f"Uploaded successfully: {file_key}")

        return True

    except Exception:
        logging.exception("S3 upload failed for %s", asset_type)
        return False
