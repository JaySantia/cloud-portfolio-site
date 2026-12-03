import importlib
import json
import boto3
import pytest
from moto import mock_aws


@pytest.fixture  
def lf(monkeypatch):  # setup
    # Fake credentials so boto3 can never reach your real AWS account
    monkeypatch.setenv("AWS_DEFAULT_REGION", "us-east-1") # setup: fake AWS starts
    monkeypatch.setenv("AWS_ACCESS_KEY_ID", "testing") # setup: fake AWS starts
    monkeypatch.setenv("AWS_SECRET_ACCESS_KEY", "testing") # setup: fake AWS starts

    with mock_aws():  # everything inside talks to a fake in-memory AWS
        boto3.resource("dynamodb").create_table(  # setup
            TableName="VisitorCounter",
            KeySchema=[{"AttributeName": "number_count", "KeyType": "HASH"}],
            AttributeDefinitions=[{"AttributeName": "number_count", "AttributeType": "N"}],
            BillingMode="PAY_PER_REQUEST",
        )
        import lambda_invocation  # setup
        importlib.reload(lambda_invocation)  # re-run its top-level code against the fresh fake table
        yield lambda_invocation  # ← pause here, test runs
                                 # ← teardown starts here
                                 #   (no lines written, but the with block ends)

def test_first_visit_returns_1(lf):
    result = lf.lambda_handler({}, None)
    assert result["statusCode"] == 200
    assert json.loads(result["body"])["visits"] == 3


def test_counter_increments(lf):
    lf.lambda_handler({}, None)
    result = lf.lambda_handler({}, None)
    assert json.loads(result["body"])["visits"] == 2


def test_existing_count_is_respected(lf):
    lf.table.put_item(Item={"number_count": 0, "visits": 41})
    result = lf.lambda_handler({}, None)
    assert json.loads(result["body"])["visits"] == 42
