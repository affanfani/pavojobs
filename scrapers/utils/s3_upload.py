import boto3
import logging
from botocore.exceptions import ClientError
from typing import Optional

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)

def upload_to_s3(file_path: str, bucket: str, key: str) -> Optional[str]:
    """
    Upload a file to an S3 bucket and return the S3 URI.
    
    Args:
        file_path (str): Local path to the file to upload
        bucket (str): Name of the S3 bucket
        key (str): S3 object key (path in the bucket)
    
    Returns:
        Optional[str]: S3 URI if successful, None if upload fails
    """
    try:
        # Initialize S3 client
        s3_client = boto3.client('s3')
        
        # Upload file
        logger.info(f"Uploading file {file_path} to s3://{bucket}/{key}")
        s3_client.upload_file(file_path, bucket, key)
        
        # Construct and return the S3 URI
        s3_uri = f"s3://{bucket}/{key}"
        logger.info(f"Successfully uploaded file to {s3_uri}")
        return s3_uri
        
    except FileNotFoundError:
        logger.error(f"The file {file_path} was not found")
        return None
        
    except ClientError as e:
        logger.error(f"AWS S3 error occurred: {str(e)}")
        return None
        
    except Exception as e:
        logger.error(f"Unexpected error occurred during upload: {str(e)}")
        return None

# Example usage
"""
result = upload_to_s3(
    file_path='/tmp/hello.txt',
    bucket='my-bucket-name',
    key='path/to/hello.txt'
)

if result:
    print(f"File uploaded successfully to {result}")
else:
    print("Upload failed")
"""
