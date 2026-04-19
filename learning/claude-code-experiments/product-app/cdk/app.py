import aws_cdk as cdk
from stack import ProductAppStack

app = cdk.App()

ProductAppStack(
    app,
    "ProductAppStack",
    env=cdk.Environment(
        account=app.node.try_get_context("account"),
        region=app.node.try_get_context("region") or "us-east-1",
    ),
)

app.synth()
