# CloudUseCase
# Real-Time Webhook Ingestion Pipeline using AWS

## Overview

Modern applications often expose real-time events through **HTTP webhooks**. Without a proper ingestion pipeline, these events may be lost, delayed, or processed inconsistently. This project implements a **scalable serverless ingestion architecture on AWS** to reliably capture webhook events, stream them through a messaging layer, and store them in a data warehouse for analytics.

The pipeline receives **JSON webhook payloads**, validates them, publishes them to a **real-time streaming platform**, and delivers them to **Amazon Redshift** for analytical querying.

---

# Architecture

Client → API Gateway → Lambda → Kinesis Data Stream → Firehose → S3 → Redshift Serverless

### Architecture Layers

| Layer              | AWS Service         | Purpose                               |
| ------------------ | ------------------- | ------------------------------------- |
| Webhook Endpoint   | API Gateway         | Receives HTTP webhook events          |
| Processing         | AWS Lambda          | Validates payload and publishes event |
| Pub/Sub            | Kinesis Data Stream | Real-time streaming ingestion         |
| Streaming Delivery | Kinesis Firehose    | Buffers and loads data                |
| Staging            | Amazon S3           | Temporary storage and backup          |
| Data Warehouse     | Redshift Serverless | Analytical data storage               |
| Monitoring         | CloudWatch          | Logs and metrics                      |

---

# Event Flow

1. Client sends a webhook request containing a JSON payload.
2. API Gateway receives the HTTP request.
3. Lambda validates the payload structure.
4. Lambda publishes the event to Kinesis Data Stream.
5. Firehose reads records from Kinesis.
6. Firehose buffers records and stores them in S3.
7. Firehose loads the data into Redshift Serverless.
8. Data becomes available for analytics queries.

---

# Project Structure

```
webhook-ingestion-pipeline/
│
├── lambda/
│   └── webhook_handler.py
├── sql/
│   └── create_table.sql
├── test/
└── README.md
```

---

# Technologies Used

* Amazon API Gateway
* AWS Lambda
* Amazon Kinesis Data Streams
* Amazon Kinesis Firehose
* Amazon S3
* Amazon Redshift Serverless
* Amazon CloudWatch
* Python (Lambda runtime)

---

# Implementation Guide

## Phase 1 – Webhook Listener

### Create IAM Role for Lambda

Attach the following policies:

* AWSLambdaBasicExecutionRole
* AmazonKinesisFullAccess

Role name:

```
lambda-webhook-role
```

---

### Create Lambda Function

Configuration

| Setting        | Value               |
| -------------- | ------------------- |
| Function Name  | webhook-handler     |
| Runtime        | Python 3.x          |
| Execution Role | lambda-webhook-role |

---

### Lambda Function Code

 
---

## Phase 2 – Webhook Endpoint

Create an **HTTP API** using API Gateway.

Route configuration:

```
POST /webhook
```

Integration:

```
Lambda → webhook-handler
```

Example endpoint:

```
https://abc123.execute-api.ap-south-1.amazonaws.com/webhook
```

---

# Phase 3 – Pub/Sub Layer

Create a **Kinesis Data Stream**.

Configuration:

| Property      | Value          |
| ------------- | -------------- |
| Stream Name   | webhook-stream |
| Capacity Mode | On-demand      |

Purpose:

Acts as a **real-time streaming buffer between ingestion and storage layers.**

---

# Phase 4 – Staging Storage

Create an **S3 bucket** for staging and backup.

Example name:

```
webhook-staging-bucket
```

Purpose:

* Stores buffered records from Firehose
* Provides backup for failed records

---

# Phase 5 – Data Warehouse Setup

Create **Redshift Serverless**.

Configuration:

| Setting   | Value             |
| --------- | ----------------- |
| Workgroup | webhook-analytics |
| Namespace | webhook-namespace |
| Database  | dev               |

Enable **public access** for testing.

---

### Create Table in Redshift

Run in Query Editor:

```sql
CREATE TABLE public.payments (
    transaction_id VARCHAR(50),
    event_type VARCHAR(50),
    event_time TIMESTAMP,
    amount INT,
    status VARCHAR(20)
);
```

---

# Phase 6 – Streaming Delivery with Firehose

Create **Kinesis Firehose Delivery Stream**.

### Source

```
Kinesis Data Stream → webhook-stream
```

### Destination

```
Amazon Redshift
```

Configuration

| Property  | Value             |
| --------- | ----------------- |
| Workgroup | webhook-analytics |
| Database  | dev               |
| Table     | public.payments   |

---

### S3 Backup Configuration

Select the staging bucket created earlier.

---

### COPY Command Options

```
FORMAT AS JSON 'auto'
TIMEFORMAT 'auto'
TRUNCATECOLUMNS
BLANKSASNULL
EMPTYASNULL
```

These options allow Firehose to **automatically map JSON fields into table columns.**

---

# Security Configuration

Enable Redshift connectivity.

Add inbound rule:

| Type     | Port | Source    |
| -------- | ---- | --------- |
| Redshift | 5439 | 0.0.0.0/0 |

(Note: For testing only.)

---

# Testing the Pipeline

Use curl to simulate a webhook event.

```
curl -X POST "https://abc123.execute-api.ap-south-1.amazonaws.com/webhook" \
-H "Content-Type: application/json" \
-d '{
"transaction_id":"TXN101",
"event_type":"payment",
"event_time":"2026-02-16 12:00:00",
"amount":500,
"status":"SUCCESS"
}'
```

---

# Validate Data in Redshift

Run query:

```
SELECT * FROM public.payments;
```

Expected output:

| transaction_id | event_type | event_time | amount | status  |
| -------------- | ---------- | ---------- | ------ | ------- |
| TXN101         | payment    | 2026-02-16 | 500    | SUCCESS |

---

# Monitoring and Reliability

## CloudWatch

Used for:

* Lambda execution logs
* Firehose delivery logs

---

## Firehose Metrics

Important metrics:

* DeliveryToS3.Success
* DeliveryToRedshift.Success

---

## S3 Backup

If records fail to load into Redshift, they are stored in S3:

```
s3://webhook-staging-bucket/failed/
```

This enables **data recovery and replay.**

---

# Key Benefits of This Architecture

* Fully serverless architecture
* Scalable event ingestion
* Near real-time analytics
* Built-in reliability with S3 backup
* Automated schema mapping

---

# Future Improvements

Possible enhancements include:

* Schema validation using AWS Glue Schema Registry
* Dead-letter queues for failed events
* Event enrichment using Lambda or Glue Streaming
* Data quality checks before warehouse ingestion
* Dashboarding using Amazon QuickSight

---

# Conclusion

This project demonstrates a **real-time data ingestion architecture using AWS serverless services**. The pipeline reliably captures webhook events, streams them through Kinesis, and loads them into Redshift for analytics. The architecture is scalable, fault-tolerant, and suitable for real-world event-driven applications such as **payment processing, user activity tracking, and event monitoring systems.**

---
