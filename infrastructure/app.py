#!/usr/bin/env python3
"""CDK app entry point for Bedrock Knowledge Base Demo."""

import os
import aws_cdk as cdk
from stacks import BedrockKnowledgeBaseStack


app = cdk.App()

# Get environment from context or use default
environment = app.node.try_get_context("environment") or "dev"
aws_region = os.environ.get("AWS_REGION", "us-east-1")
aws_account = os.environ.get("AWS_ACCOUNT_ID", os.environ.get("CDK_DEFAULT_ACCOUNT"))

# Create the main stack
BedrockKnowledgeBaseStack(
    app,
    f"BedrockKnowledgeBaseStack-{environment}",
    environment=environment,
    env=cdk.Environment(
        account=aws_account,
        region=aws_region,
    ),
    description="Infrastructure for Bedrock Knowledge Base Demo (Phase 1)",
    tags={
        "Project": "BedrockKnowledgeBaseDemo",
        "Environment": environment,
        "Phase": "1",
        "ManagedBy": "CDK",
    },
)

app.synth()
