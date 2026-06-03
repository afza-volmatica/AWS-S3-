import boto3
import os

session = boto3.Session()

print("Profile:", session.profile_name)
print("Region:", session.region_name)
print("Credentials:", session.get_credentials())

BUCKET_NAME = "afza-documents-bucket"


s3 = boto3.client("s3")

# Create local folder
os.makedirs("downloads", exist_ok=True)

# Get all files from bucket
response = s3.list_objects_v2(Bucket=BUCKET_NAME)

if "Contents" not in response:
    print("Bucket is empty.")
else:
    for obj in response["Contents"]:
        file_name = obj["Key"]

        # Skip folders
        if file_name.endswith("/"):
            continue

        local_path = os.path.join("downloads", file_name)

        # Create subfolders if needed
        os.makedirs(os.path.dirname(local_path), exist_ok=True)

        print(f"Downloading {file_name}...")

        s3.download_file(
            BUCKET_NAME,
            file_name,
            local_path
        )

    print("All files downloaded successfully!")