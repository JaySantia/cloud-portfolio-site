Chapter 4 Python tests

After taking a short break for Thanksgiving downtime, I was ready to get back to work with a fiery vigor. 

When revisiting the cloud resume challenge page, the next step was making tests with Python. Despite my familiarity with python and python tests, this initially seemed like an intimidating task because it pertained to my AWS architecture to some extent, the actual extent, I wasn't sure yet. 

What I knew:

I wanted to test my python in Git and not on my personal PC despite seeing many others do the opposite . I personally don't care to run tests on my computer if a temp container is available. Luckily this means that Git was a great place to run my code. 

I'll have to use Git later in the resume challenge, so I'm kind of skipping ahead but, hopefully that'll pay off later. 

Running python tests really isn't that hard. However, getting the code to pass all of the tests is the more difficult part from my experience. 


What I didn't know, yet:

Is this going to be hard and time consuming despite only covering tests in this chapter? Not that I mind, I've just run into that scenario before, where I think I'm completing something simple but it turns into a long, multistep process. 

What tests do I actually need to run besides incrementing?


The test requirements:

1. Does the code start a new counter if one isn't created yet and increment to one?
	Yes, again I already know that through my own troubleshooting but we're going to write a test for it anyway. 

2. Does the code increment?
	Well, yes and we know that because during the previous chapter, we saw that during every visit, the increment number increased by one. Despite ME knowing that, I still have to show the world that it works through python checks. It's the name of the game. 

3. Does the counter keep on incrementing after one?
	Of course it does, but let's write some tests!

Should I add an additional tests?

In order to test the lambda function, I created a new .py file in my git with the lambda code inside. 

-------------------------------------------------------------------------------------------------------
import json # json is a lightweight data interchange format 
import boto3
# collection of classes, code, helpers, scripts (the object is when you create an instance, brush your OOP) aka SDK “software development kit”

dynamodb = boto3.resource ("dynamodb") #Opens a connection to DynamoDB
table = dynamodb.Table ("VisitorCounter") # The connection was opened with the above, now we need a target

def lambda_handler(event, context): # Demonstrates a simple HTTP endpoint using API Gateway. You have full access to the request and response payload, including headers and status code.
    response = table.update_item( 
        #Table update item is a method that updates an item in the table
        Key={"number_count": 0},
        #The key is the primary key of the item you want to update in the respective DynamoDB table 
        UpdateExpression="ADD visits :inc", #ADD is a keyword in DynamoDB, visits is the name of the attribute, inc is the increment
        ExpressionAttributeValues={":inc": 1},
        ReturnValues="UPDATED_NEW", # Returns the updated value of the attribute (DynamoDB-ism, it's a parameter of 'update_item" in line 6)
    )
    visits = int(response["Attributes"]["visits"])
    return {
        "statusCode": 200,
        "body": json.dumps({"visits": visits}), # json.dumps converts a Python object into a json string
    }

-------------------------------------------------------------------------------------------------------


Second, I created a second file in the main repository that's name begins with 'tests_' to house the lambda tests. 


-------------------------------------------------------------------------------------------------------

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
        yield lambda_invocation  # pause here, test runs
                                 # teardown starts here
                                 

def test_first_visit_returns_1(lf):
    result = lf.lambda_handler({}, None)
    assert result["statusCode"] == 200
    assert json.loads(result["body"])["visits"] == 1


def test_counter_increments(lf):
    lf.lambda_handler({}, None)
    result = lf.lambda_handler({}, None)
    assert json.loads(result["body"])["visits"] == 2


def test_existing_count_is_respected(lf):
    lf.table.put_item(Item={"number_count": 0, "visits": 41})
    result = lf.lambda_handler({}, None)
    assert json.loads(result["body"])["visits"] == 42


-------------------------------------------------------------------------------------------------------

Side note, why even use monkeypatch?
For the purposes of running these tests, monkeypatch changes the code that's being executed without modifying the original source code during unit testing. Personally, I'm okay with running it here in Git because this is an isolated test, but I know it can cause issues in CI/CD pipelines or is present outside tests
Third, I created another file to house the workflow itself for the test. 

*** Of note, I used the actions/checkout@v4 in the workflow because my repo is small. If I wanted to only call the necessary folders inside the repo for the workflow (when/if it's bigger) I'd use the following code instead following actions/checkout@v4
- uses: actions/checkout@v4
  with:
    sparse-checkout: |
      lambda_function.py
      test_lambda_invocation.py
    sparse-checkout-cone-mode: false


CONT'D:

I have three files in Git now; lambda function, test and workflow.

The lambda invocation function houses the function exactly like it is in AWS. Second, the test file loads the tools needed to test the function through imports, i.e., the test doc lists 'import lambda_invocation' which imports the invocation itself into the test! The test file also builds the fake world for the lambda function to be able to operate in, as well as qc'ing the results of the test. Lastly, the workflow file starts the simulated machine for the test file and the lambda function itself to run on, and the result are stored in the actions tab on Git.

Upon the initial test, it failed because of another capitalization issue. I've had these issues in the past before. I'm learning to keep more consistent naming habits as a consequence of these small, but annoying setbacks. After fixing the capitalization issues, the test ran successfully. After getting a successful test run, I changed the lambda test file to throw a bad test to see what an unsuccessful test looked like. When committing and rerunning with the bad test, as expected, it failed which was great because that's exactly what I wanted to see. After the successful, 'failure', I went back into the test lambda file and adjusted the code to be the original, successful code again. After committing a third time, tests ran successfully again. 

Overall, I created three files; lambda_invocation, the test, and the workflow. The test called for the lambda invocation and they ran successfully in the workflow. ON TO THE NEXT!