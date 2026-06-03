import boto3
import json
import os
from datetime import datetime, timezone

BUCKET_NAME = "afza-documents-bucket"

DOWNLOAD_FOLDER = "downloads"
METADATA_FILE = "metadata.json"

s3 = boto3.client("s3")

os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)

# ----------------------------
# Load local metadata
# ----------------------------
if os.path.exists(METADATA_FILE):
    with open(METADATA_FILE, "r") as f:
        local_metadata = json.load(f)
else:
    local_metadata = {}

# ----------------------------
# Get S3 objects
# ----------------------------
response = s3.list_objects_v2(Bucket=BUCKET_NAME)

s3_files = set()

if "Contents" in response:

    for obj in response["Contents"]:

        file_name = obj["Key"]
        s3_files.add(file_name)

        head = s3.head_object(
            Bucket=BUCKET_NAME,
            Key=file_name
        )

        metadata = head.get("Metadata", {})

        # ----------------------------
        # SAFE S3 timestamp parsing
        # ----------------------------
        s3_updated_at_raw = metadata.get(
            "updatedat",
            obj["LastModified"].isoformat()
        )

        try:
            s3_updated_at = datetime.fromisoformat(
                s3_updated_at_raw.replace("Z", "+00:00")
            )
        except:
            s3_updated_at = obj["LastModified"]

        if s3_updated_at.tzinfo is None:
            s3_updated_at = s3_updated_at.replace(tzinfo=timezone.utc)

        local_path = os.path.join(DOWNLOAD_FOLDER, file_name)

        local_entry = local_metadata.get(file_name)

        should_download = False

        # CASE 1: new file
        if not local_entry:
            should_download = True

        # CASE 2: file missing locally
        elif not os.path.exists(local_path):
            should_download = True

        else:
            # CASE 3: compare timestamps safely
            try:
                local_updated = datetime.fromisoformat(
                    local_entry["updatedAt"].replace("Z", "+00:00")
                )
            except:
                local_updated = datetime.min.replace(tzinfo=timezone.utc)

            if local_updated.tzinfo is None:
                local_updated = local_updated.replace(tzinfo=timezone.utc)

            if s3_updated_at > local_updated:
                should_download = True

        # ----------------------------
        # DOWNLOAD FILE
        # ----------------------------
        if should_download:

            print(f"Downloading {file_name}")

            os.makedirs(
                os.path.dirname(local_path),
                exist_ok=True
            )

            s3.download_file(
                BUCKET_NAME,
                file_name,
                local_path
            )

            local_metadata[file_name] = {
                "updatedAt": s3_updated_at.astimezone(timezone.utc).isoformat(),
                "owner": metadata.get("owner", "unknown")
            }

        else:
            print(f"Skipping {file_name}")

# ----------------------------
# DELETE files removed from S3
# ----------------------------
local_files = set(local_metadata.keys())

deleted_files = local_files - s3_files

for file_name in deleted_files:

    local_path = os.path.join(DOWNLOAD_FOLDER, file_name)

    print(f"Deleting local file: {file_name}")

    if os.path.exists(local_path):
        os.remove(local_path)

    del local_metadata[file_name]

# ----------------------------
# SAVE metadata
# ----------------------------
with open(METADATA_FILE, "w") as f:
    json.dump(local_metadata, f, indent=4)

print("\nSync Complete")