from aws_cdk import (
    CfnOutput,
    RemovalPolicy,
    Stack,
    aws_dynamodb as dynamodb,
    aws_ecr as ecr,
    aws_iam as iam,
    aws_apprunner as apprunner,
)
from constructs import Construct


class ProductAppStack(Stack):
    def __init__(self, scope: Construct, id: str, **kwargs):
        super().__init__(scope, id, **kwargs)

        # DynamoDB table
        table = dynamodb.Table(
            self,
            "ProductsTable",
            table_name="products",
            partition_key=dynamodb.Attribute(
                name="product_id",
                type=dynamodb.AttributeType.STRING,
            ),
            billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,
            removal_policy=RemovalPolicy.DESTROY,
        )

        # ECR repository for the Docker image
        repo = ecr.Repository(
            self,
            "ProductAppRepo",
            repository_name="product-app",
            removal_policy=RemovalPolicy.DESTROY,
            empty_on_delete=True,
        )

        # Role that allows App Runner to pull images from ECR
        access_role = iam.Role(
            self,
            "AppRunnerAccessRole",
            assumed_by=iam.ServicePrincipal("build.apprunner.amazonaws.com"),
            managed_policies=[
                iam.ManagedPolicy.from_aws_managed_policy_name(
                    "service-role/AWSAppRunnerServicePolicyForECRAccess"
                )
            ],
        )

        # Role that the running container uses to call DynamoDB
        instance_role = iam.Role(
            self,
            "AppRunnerInstanceRole",
            assumed_by=iam.ServicePrincipal("tasks.apprunner.amazonaws.com"),
        )
        table.grant_read_write_data(instance_role)

        # App Runner service
        service = apprunner.CfnService(
            self,
            "ProductAppService",
            service_name="product-app",
            source_configuration=apprunner.CfnService.SourceConfigurationProperty(
                authentication_configuration=apprunner.CfnService.AuthenticationConfigurationProperty(
                    access_role_arn=access_role.role_arn,
                ),
                auto_deployments_enabled=True,
                image_repository=apprunner.CfnService.ImageRepositoryProperty(
                    image_identifier=f"{repo.repository_uri}:latest",
                    image_repository_type="ECR",
                    image_configuration=apprunner.CfnService.ImageConfigurationProperty(
                        port="8000",
                        runtime_environment_variables=[
                            apprunner.CfnService.KeyValuePairProperty(
                                name="TABLE_NAME",
                                value=table.table_name,
                            ),
                            apprunner.CfnService.KeyValuePairProperty(
                                name="AWS_REGION",
                                value=self.region,
                            ),
                        ],
                    ),
                ),
            ),
            instance_configuration=apprunner.CfnService.InstanceConfigurationProperty(
                instance_role_arn=instance_role.role_arn,
            ),
        )

        CfnOutput(self, "ECRRepo", value=repo.repository_uri, description="Push your Docker image here")
        CfnOutput(self, "AppURL", value=f"https://{service.attr_service_url}", description="App Runner URL")
