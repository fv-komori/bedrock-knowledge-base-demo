"""Main stack for Bedrock Knowledge Base Demo infrastructure."""

from aws_cdk import (
    Stack,
    RemovalPolicy,
    CfnOutput,
    Duration,
    aws_s3 as s3,
    aws_dynamodb as dynamodb,
    aws_iam as iam,
)
from constructs import Construct


class BedrockKnowledgeBaseStack(Stack):
    """Stack for Bedrock Knowledge Base infrastructure."""

    def __init__(
        self,
        scope: Construct,
        construct_id: str,
        environment: str = "dev",
        **kwargs,
    ) -> None:
        """Initialize the stack.

        Args:
            scope: CDK app scope
            construct_id: Stack identifier
            environment: Environment name (dev, staging, prod)
            **kwargs: Additional stack arguments
        """
        super().__init__(scope, construct_id, **kwargs)

        env_name = environment
        project_name = "bedrock-kb-demo"

        # S3 Bucket for document storage
        self.documents_bucket = s3.Bucket(
            self,
            "DocumentsBucket",
            bucket_name=f"{project_name}-documents-{env_name}",
            versioned=True,
            encryption=s3.BucketEncryption.S3_MANAGED,
            block_public_access=s3.BlockPublicAccess.BLOCK_ALL,
            removal_policy=RemovalPolicy.RETAIN,
            auto_delete_objects=False,
            lifecycle_rules=[
                s3.LifecycleRule(
                    id="DeleteOldVersions",
                    noncurrent_version_expiration=Duration.days(90),
                    enabled=True,
                )
            ],
        )

        # DynamoDB Table for feedback data
        self.feedback_table = dynamodb.Table(
            self,
            "FeedbackTable",
            table_name=f"{project_name}-feedback-{env_name}",
            partition_key=dynamodb.Attribute(
                name="feedbackId",
                type=dynamodb.AttributeType.STRING,
            ),
            sort_key=dynamodb.Attribute(
                name="timestamp",
                type=dynamodb.AttributeType.NUMBER,
            ),
            billing_mode=dynamodb.BillingMode.PAY_PER_REQUEST,
            removal_policy=RemovalPolicy.RETAIN,
        )

        # Global Secondary Index for querying by question ID
        self.feedback_table.add_global_secondary_index(
            index_name="QuestionIdIndex",
            partition_key=dynamodb.Attribute(
                name="questionId",
                type=dynamodb.AttributeType.STRING,
            ),
            sort_key=dynamodb.Attribute(
                name="timestamp",
                type=dynamodb.AttributeType.NUMBER,
            ),
        )

        # IAM Role for Lambda functions (to be used in future phases)
        self.lambda_execution_role = iam.Role(
            self,
            "LambdaExecutionRole",
            role_name=f"{project_name}-lambda-execution-{env_name}",
            assumed_by=iam.ServicePrincipal("lambda.amazonaws.com"),
            managed_policies=[
                iam.ManagedPolicy.from_aws_managed_policy_name(
                    "service-role/AWSLambdaBasicExecutionRole"
                ),
            ],
        )

        # Grant permissions to Lambda role
        self.documents_bucket.grant_read(self.lambda_execution_role)
        self.feedback_table.grant_read_write_data(self.lambda_execution_role)

        # Grant Bedrock permissions to Lambda role
        self.lambda_execution_role.add_to_policy(
            iam.PolicyStatement(
                effect=iam.Effect.ALLOW,
                actions=[
                    "bedrock:InvokeModel",
                    "bedrock:InvokeModelWithResponseStream",
                    "bedrock:Retrieve",
                    "bedrock:RetrieveAndGenerate",
                ],
                resources=["*"],
            )
        )

        # CloudFormation Outputs
        CfnOutput(
            self,
            "DocumentsBucketName",
            value=self.documents_bucket.bucket_name,
            description="S3 bucket for storing documents",
        )

        CfnOutput(
            self,
            "FeedbackTableName",
            value=self.feedback_table.table_name,
            description="DynamoDB table for feedback data",
        )

        CfnOutput(
            self,
            "LambdaExecutionRoleArn",
            value=self.lambda_execution_role.role_arn,
            description="IAM role for Lambda function execution",
        )
