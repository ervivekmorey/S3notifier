AWS S3 Event-Driven Email Notifier

📋 Overview

This project demonstrates a serverless event-driven architecture using AWS Lambda, Amazon S3, and Amazon SNS.

The system automatically detects when a file is uploaded to a specific S3 bucket and triggers a Lambda function. This function processes the file metadata and pushes a notification to an SNS topic, delivering a formatted email alert to the administrator.

🏗 Architecture

This workflow relies entirely on managed services, ensuring high scalability and near-zero idle costs.

graph LR
    User([User]) -- Uploads File --> S3[Amazon S3 Bucket]
    S3 -- Triggers Event --> Lambda[AWS Lambda Function]
    Lambda -- Publishes Message --> SNS[Amazon SNS Topic]
    SNS -- Delivers Email --> Email[Admin Email]


🛠 Tech Stack

Language: Python 3.9+

Compute: AWS Lambda

Storage: Amazon S3

Messaging: Amazon SNS

Permissions: AWS IAM (Least Privilege Model)

🚀 How It Works

Trigger: A user uploads a file (PUT/POST) to the monitored S3 bucket.

Event: S3 generates an event JSON object containing file metadata (Key, Size, Source).

Process: The Lambda function:

Decodes the URL-encoded filename (e.g., converting My%20File.txt to My File.txt).

Constructs a user-friendly email message.

Notify: Lambda publishes the message to an SNS Topic.

Deliver: SNS broadcasts the message to all subscribed endpoints (Email).

💡 Key Challenges & Solutions

During the development of this project, I encountered and solved a specific cross-region architectural challenge.

The Problem: My Lambda function was deployed in ap-south-1 (Mumbai), but my SNS Topic existed in us-east-1 (N. Virginia). The default boto3 client initialization failed to locate the ARN, resulting in an InvalidParameter error.

The Solution:
I modified the Boto3 client instantiation to explicitly target the region where the SNS resource resides, regardless of where the Lambda is executing.

# The Fix: Explicitly defining region_name
sns = boto3.client('sns', region_name='us-east-1')


⚙️ Setup & Deployment

Create SNS Topic: Create a Standard SNS topic and subscribe your email address. Confirm the subscription.

Create IAM Role: Create a role with AWSLambdaBasicExecutionRole and a custom inline policy allowing sns:Publish on your specific Topic ARN.

Deploy Lambda: * Upload the lambda_function.py.

Set Environment Variable SNS_TOPIC_ARN to your topic's ARN.

Configure Trigger: Add an S3 trigger to the function, selecting All object create events.

🔒 Security

Environment Variables: Sensitive ARNs are not hardcoded in the source logic.

Least Privilege: The IAM role is scoped strictly to allow logging and publishing only to the specific SNS topic, preventing unauthorized access to other resources.
