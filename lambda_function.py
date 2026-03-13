import json
import boto3
import base64

kinesis = boto3.client('kinesis')

STREAM_NAME = "webhook-stream"

def lambda_handler(event, context):

    print("Lambda triggered")
    print("Incoming event:", json.dumps(event))

    try:
        # API Gateway sends body as string
        body = json.loads(event["body"])
        print("Parsed request body:", body)

        required_fields = [
            "transaction_id",
            "event_type",
            "event_time",
            "amount",
            "status"
        ]

        print("Validating required fields...")

        for field in required_fields:
            if field not in body:
                print(f"Validation failed: Missing field {field}")
                return {
                    "statusCode": 400,
                    "body": json.dumps({"error": f"Missing field {field}"})
                }

        print("Validation successful")

        print("Sending record to Kinesis stream:", STREAM_NAME)

        response = kinesis.put_record(
            StreamName=STREAM_NAME,
            Data=json.dumps(body),
            PartitionKey=body["transaction_id"]
        )

        print("Kinesis response received")
        print("ShardId:", response["ShardId"])
        print("SequenceNumber:", response["SequenceNumber"])

        return {
            "statusCode": 200,
            "body": json.dumps({
                "message": "Event sent to Kinesis",
                "sequenceNumber": response["SequenceNumber"]
            })
        }

    except Exception as e:

        print("Error occurred in Lambda")
        print(str(e))

        return {
            "statusCode": 500,
            "body": json.dumps({"error": str(e)})
        }