import json # json is a lightweight data interchange format 
import boto3 # collection of classes, code, helpers, scripts (the object is when you create an instance, brush your OOP) aka SDK “software development kit”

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
