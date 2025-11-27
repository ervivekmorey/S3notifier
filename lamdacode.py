import json
import boto3
import urllib.parse
import os

# --------------------------------------------------------------------------
# CONFIGURATION
# --------------------------------------------------------------------------
# Ideally, these are set in the Lambda Environment Variables settings.
# This prevents hardcoding sensitive ARNs or Account IDs in source code.
#
# REGION: specific region required if SNS is in a different region than Lambda.
# --------------------------------------------------------------------------

TOPIC_ARN = os.environ.get('SNS_TOPIC_ARN') 
TARGET_REGION = os.environ.get('SNS_REGION', 'us-east-1')

# Initialize SNS client
# We explicitly specify region to handle cross-region triggers (e.g., Lambda in Mumbai, SNS in N. Virginia)
sns = boto3.client('sns', region_name=TARGET_REGION)

def lambda_handler(event, context):
    try:
        # Log event for debugging (viewable in CloudWatch)
        # print("Received event: " + json.dumps(event, indent=2))

        for record in event['Records']:
            # 1. Parse S3 Event Data
            bucket_name = record['s3']['bucket']['name']
            
            # S3 encodes filenames (e.g., 'Hello World' -> 'Hello+World'). We must decode it.
            file_key = record['s3']['object']['key']
            file_name = urllib.parse.unquote_plus(file_key)
            file_size = record['s3']['object'].get('size', 0)

            # 2. Construct Notification
            subject = f"Alert: New File Uploaded to {bucket_name}"
            message = (
                f"Hello,\n\n"
                f"A new object has been detected in your S3 bucket.\n\n"
                f"--------------------------------------------------\n"
                f"Bucket: {bucket_name}\n"
                f"File:   {file_name}\n"
                f"Size:   {file_size} bytes\n"
                f"Region: {record['awsRegion']}\n"
                f"--------------------------------------------------\n"
            )

            # 3. Publish to SNS
            response = sns.publish(
                TopicArn=TOPIC_ARN,
                Message=message,
                Subject=subject
            )
            
            print(f"Success: Notification sent for {file_name}. Message ID: {response['MessageId']}")

        return {
            'statusCode': 200,
            'body': json.dumps('Notifications processed successfully')
        }

    except Exception as e:
        print(f"Error processing S3 event: {str(e)}")
        raise e
