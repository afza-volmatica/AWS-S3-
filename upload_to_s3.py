import os
import boto3
from datetime import datetime, timezone

BUCKET_NAME = "afza-documents-bucket"
UPLOAD_FOLDER = "upload_files"

s3 = boto3.client("s3")

for filename in os.listdir(UPLOAD_FOLDER):

    file_path = os.path.join(UPLOAD_FOLDER, filename)

    if not os.path.isfile(file_path):
        continue

    print(f"Uploading {filename}")

    s3.upload_file(
        file_path,
        BUCKET_NAME,
        filename,
        ExtraArgs={
            "Metadata": {
                "owner": "Afza",
                "updatedat": datetime.now(
                    timezone.utc
                ).isoformat(),
                "version": "1",
                "source": "local-machine"
            }
        }
    )

print("Upload Complete")
