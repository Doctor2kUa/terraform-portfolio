# Core Function Structure

A serverless function platform for packaging, documenting, and deploying Python functions as AWS Lambda services. The repository contains reusable function conventions, a shared Lambda runtime wrapper, generated OpenAPI documentation, and Terraform infrastructure for API Gateway, Lambda, SQS, S3, IAM, and CloudWatch.

This project is designed around a simple contract: every function owns its business logic, input schema, output schema, requirements, and tests, while the platform handles execution, packaging, deployment, file transport, logging, and infrastructure.

## What This Project Demonstrates

- Serverless platform design on AWS Lambda, API Gateway, SQS, and S3
- Infrastructure as Code with Terraform modules
- GitHub Actions CI/CD for selective function builds and deployment
- Python function standardization with Pydantic schemas
- Shared runtime wrapper for HTTP and SQS event handling
- Dependency isolation using Lambda layers
- Auto-generated OpenAPI documentation from function schemas
- Scalable repository structure for many small automation functions

## Repository Snapshot

| Area | Count |
| --- | ---: |
| Published function folders | 59 |
| Development function folders | 100 |
| Terraform modules | 6 |
| OpenAPI paths generated | 98 |
| Main deployment workflow size | 561 lines |

## Architecture

```text
Developer function
  main.py
  requirements.txt
  tests/
      |
      v
GitHub Actions
  detects changed public_functions/*
  copies shared wrapper
  builds Lambda code zip
  builds dependency layer zip
  uploads artifacts to S3
      |
      v
Terraform
  reads generated variables.tfvars.json
  provisions API Gateway paths
  provisions Lambda functions
  provisions Lambda dependency layers
  provisions per-function SQS queues
  provisions shared executor queue
  provisions S3 bucket, IAM, and logging
      |
      v
AWS Runtime
  API Gateway GET/POST
  SQS-triggered execution
  Lambda wrapper
  user-defined main_func
  executor queue callback
```

## Core Concepts

### Function Contract

Each function is a standalone Python package with a small required interface:

```text
public_functions/<function_name>/
  main.py
  requirements.txt
  tests/
```

The function must expose:

```python
InputDataSchema
OutputDataSchema
main_func
```

`InputDataSchema` and `OutputDataSchema` are Pydantic models. They make each function self-describing, testable, and suitable for automatic OpenAPI generation.

### Shared Lambda Wrapper

The shared wrapper in `function_wrapper/` is copied into each function during CI. It provides the AWS Lambda entrypoint and common platform behavior:

- Detects API Gateway REST events
- Detects API Gateway HTTP API v2 events
- Detects SQS events
- Runs async function logic safely inside Lambda
- Wraps inputs and outputs in platform metadata
- Captures logs
- Converts file payloads between base64 and S3 references
- Sends completed SQS results to the executor queue

The Lambda handler lives at:

```text
function_wrapper/lambda_function.py
```

The common execution pipeline lives at:

```text
function_wrapper/_system/services.py
```

## Runtime Behavior

### GET Requests

GET requests return function metadata:

- Function description from `main_func.__doc__`
- Input schema
- Output schema
- Test case metadata, when available

This makes each deployed function introspectable.

### POST Requests

POST requests execute the function directly through API Gateway. The wrapper:

1. Parses request JSON.
2. Adapts legacy and newer request formats.
3. Restores file inputs from S3 references when needed.
4. Validates input with `InputDataSchema`.
5. Calls `main_func`.
6. Serializes `OutputDataSchema`.
7. Converts large file outputs to S3-backed references.

### SQS Events

SQS events support async workflow execution. The wrapper:

1. Reads each SQS record.
2. Parses the function input package.
3. Executes the function.
4. Packages output, metadata, logs, and errors.
5. Sends the result to the shared executor queue.

## CI/CD Pipeline

Deployment is handled by:

```text
.github/workflows/deploy_lambda_v2.yml
```

The workflow runs on pushes to versioned branches:

```text
version/core-*
version/core-prv?-?-?
```

### Pipeline Stages

1. Detect changed function folders under `public_functions/`.
2. Notify the registry that function builds started.
3. Build only added or modified functions.
4. Copy the shared wrapper into each changed function.
5. Install dependencies into a Lambda layer directory.
6. Zip dependencies into `<function>-layer.zip`.
7. Zip source code into `<function>-package.zip`.
8. Upload build artifacts to the configured S3 artifact bucket.
9. Generate `variables.tfvars.json` for Terraform.
10. Run Terraform init, format check, validate, plan, and apply.
11. Notify the registry after build and deployment success.
12. Notify the registry when functions are deleted.

The artifact bucket is configured with:

```yaml
S3_BUCKET: ${{ secrets.S3_BUCKET }}
```

## Terraform Infrastructure

Terraform code lives in:

```text
terraform/aws_functions/functions/
```

The deployment is split into reusable modules:

| Module | Purpose |
| --- | --- |
| `api_gateway` | Creates REST API, function paths, GET/POST methods, Lambda proxy integrations, and stage logging |
| `lambda` | Creates Lambda function, IAM role, event source mapping, CloudWatch log group, and runtime permissions |
| `sqs` | Creates per-function SQS queues and shared executor queue |
| `s3` | Creates runtime S3 bucket with public access blocked, versioning config, and AES256 encryption |
| `logging` | Creates API Gateway logging resources |
| `iam_apigw_sqs` | Creates IAM resources for API Gateway/SQS integration patterns |

Terraform consumes a generated function map:

```json
{
  "function_list": {
    "function-name": {
      "lambda_handler": "lambda_function.lambda_handler",
      "lambda_runtime": "python3.11",
      "lambda_zip_path": "artifacts/<branch>/<function>-package.zip",
      "lambda_layer_zip_path": "artifacts/<branch>/<function>-layer.zip"
    }
  }
}
```

For every function in `function_list`, Terraform provisions:

- Lambda function
- Lambda dependency layer
- SQS queue
- SQS event source mapping
- API Gateway route
- IAM policies
- CloudWatch log group

## OpenAPI Documentation

The `openapi/` directory contains tooling and generated API documentation:

```text
openapi/collect_requirements.py
openapi/get_openapi_docs.py
openapi/openapi.json
openapi/openapi.yaml
openapi/redoc.html
```

The generator scans function directories, imports their schemas, reads docstrings, and creates OpenAPI documentation from Pydantic models.

Generate docs:

```bash
python openapi/collect_requirements.py
pip install -r openapi/all_requirements.txt
python openapi/get_openapi_docs.py
```

## Local Function Development

Create or modify a function under `develop_functions/` first, then publish it under `public_functions/` when it is ready for deployment.

Expected function shape:

```python
from pydantic import BaseModel, Field


class InputDataSchema(BaseModel):
    text: str = Field(..., description="Input text")


class OutputDataSchema(BaseModel):
    result: str = Field(..., description="Processed result")


async def main_func(input_data: InputDataSchema) -> OutputDataSchema:
    """Process text and return a result."""
    return OutputDataSchema(result=input_data.text.upper())
```

Run a function locally:

```bash
PYTHONPATH=. python main.py
```

Run tests:

```bash
PYTHONPATH=. pytest tests -v -s -x -W ignore::DeprecationWarning
```

## File Handling

The platform supports file transport through S3-backed references. Function fields can opt into returning executor file URLs by adding `EXECUTOR_FILE_URL` to a Pydantic field description:

```python
class InputDataSchema(BaseModel):
    file_url: str = Field(..., description="File URL. EXECUTOR_FILE_URL")
```

The wrapper then knows whether to restore a file as content or pass a URL-style reference through to the function.

## Security and Configuration

Important runtime values should be provided through GitHub Secrets or GitHub Variables:

| Name | Recommended Storage | Purpose |
| --- | --- | --- |
| `S3_BUCKET` | Secret or variable | Deployment artifact bucket |
| `AWS_ACCESS_KEY_ID` | Secret | AWS access key, if not using OIDC |
| `AWS_SECRET_ACCESS_KEY` | Secret | AWS secret key, if not using OIDC |
| `AWS_REGION` | Variable | Deployment region |
| `TF_STATE_BUCKET` | Variable | Terraform remote state bucket |
| `DOMAIN_SUFFIX` | Variable | Function registry domain suffix |

Recommended improvement: replace long-lived AWS access keys with GitHub OIDC and an AWS IAM role.

## Engineering Decisions

- Functions are small and schema-driven, making them easy to document and test.
- Shared wrapper code keeps platform concerns out of business logic.
- Dependencies are deployed as Lambda layers to keep code packages smaller and easier to inspect.
- Terraform receives generated input from CI, allowing infrastructure to follow the function registry automatically.
- API Gateway and SQS are both supported so functions can be called synchronously or as part of async workflows.

## Portfolio Highlights

This project shows full-stack DevOps ownership of a serverless automation platform:

- Designed the function contract and runtime wrapper around Pydantic schemas.
- Built CI/CD that selectively builds only changed Lambda functions.
- Separated Lambda source packages from dependency layers.
- Automated infrastructure provisioning with Terraform modules.
- Integrated API Gateway, SQS, Lambda, S3, IAM, and CloudWatch.
- Generated OpenAPI documentation from function code instead of maintaining docs manually.
- Improved deployment hygiene by moving artifact bucket configuration to GitHub Secrets and removing mutating Terraform formatting from CI.

## Known Improvement Areas

- Switch GitHub Actions AWS authentication from static keys to OIDC.
- Move non-secret environment constants to GitHub Variables.
- Remove tracked Python cache files and generated build artifacts from Git history.
- Make deletion behavior fully Terraform-driven instead of only notifying the registry.
- Add PR-only Terraform plans and protected environment approval before production apply.
- Pin GitHub Actions by commit SHA for stricter supply-chain control.
- Add automated tests for wrapper behavior and Terraform module validation.

