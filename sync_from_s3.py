import boto3
import json
import os

BUCKET_NAME = "afza-documents-bucket"

DOWNLOAD_FOLDER = "downloads"
METADATA_FILE = "metadata.json"

s3 = boto3.client("s3")

os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

# Load local metadata
if os.path.exists(METADATA_FILE):
    with open(METADATA_FILE, "r") as f:
        local_metadata = json.load(f)
else:
    local_metadata = {}

response = s3.list_objects_v2(
    Bucket=BUCKET_NAME
)

for obj in response.get("Contents", []):

    file_name = obj["Key"]

    head = s3.head_object(
        Bucket=BUCKET_NAME,
        Key=file_name
    )

    s3_metadata = head.get("Metadata", {})
    s3_updated_at = s3_metadata.get("updatedat")

    should_download = False

    if file_name not in local_metadata:
        should_download = True

    elif (
        s3_updated_at >
        local_metadata[file_name]["updatedAt"]
    ):
        should_download = True

    if should_download:

        print(f"Downloading {file_name}")

        local_path = os.path.join(
            DOWNLOAD_FOLDER,
            file_name
        )

        s3.download_file(
            BUCKET_NAME,
            file_name,
            local_path
        )

        local_metadata[file_name] = {
            "updatedAt": s3_updated_at,
            "owner": s3_metadata.get("owner")
        }

    else:
        print(f"Skipping {file_name}")

with open(METADATA_FILE, "w") as f:
    json.dump(
        local_metadata,
        f,
        indent=4
    )

print("Sync Complete")