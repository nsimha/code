import os
import uuid

import boto3
from fastapi import FastAPI, HTTPException
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

TABLE_NAME = os.environ.get("TABLE_NAME", "products")
AWS_REGION = os.environ.get("AWS_REGION", "us-east-1")
DYNAMODB_ENDPOINT = os.environ.get("DYNAMODB_ENDPOINT_URL")

dynamodb = boto3.resource(
    "dynamodb",
    region_name=AWS_REGION,
    endpoint_url=DYNAMODB_ENDPOINT,
)

app = FastAPI()


def get_table():
    return dynamodb.Table(TABLE_NAME)


# Auto-create table in local dev mode
if DYNAMODB_ENDPOINT:
    try:
        dynamodb.create_table(
            TableName=TABLE_NAME,
            KeySchema=[{"AttributeName": "product_id", "KeyType": "HASH"}],
            AttributeDefinitions=[{"AttributeName": "product_id", "AttributeType": "S"}],
            BillingMode="PAY_PER_REQUEST",
        )
    except dynamodb.meta.client.exceptions.ResourceInExistsException:
        pass


class ProductIn(BaseModel):
    name: str
    price: float
    description: str = ""


@app.get("/api/products")
def list_products():
    result = get_table().scan()
    return result["Items"]


@app.post("/api/products", status_code=201)
def add_product(product: ProductIn):
    item = {
        "product_id": str(uuid.uuid4()),
        "name": product.name,
        "price": str(product.price),
        "description": product.description,
    }
    get_table().put_item(Item=item)
    return item


@app.delete("/api/products/{product_id}")
def delete_product(product_id: str):
    get_table().delete_item(Key={"product_id": product_id})
    return {"deleted": product_id}


app.mount("/", StaticFiles(directory="static", html=True), name="static")
