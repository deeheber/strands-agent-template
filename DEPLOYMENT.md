# Deployment Guide

## Prerequisites

- Python, [uv](https://docs.astral.sh/uv/), and Node.js at the [required versions](#versions), and AWS CLI v2.
- Docker running and able to build `linux/arm64` images.
- AWS credentials for CDK deployment and permission to invoke the deployed runtime.
- Access to the selected Bedrock model. Follow the [Bedrock model access instructions](https://docs.aws.amazon.com/bedrock/latest/userguide/model-access.html), including any first-use requirements for Anthropic models.
- Enable [CloudWatch Transaction Search](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/observability-configure.html) in the deployment account and region for unified trace storage.

### Versions

These files set the required versions and the default model:

| Tool or setting | Set in |
| --- | --- |
| Python | [`agent/.python-version`](agent/.python-version) |
| uv | `required-version` in [`agent/pyproject.toml`](agent/pyproject.toml) |
| Node.js | [`cdk/.nvmrc`](cdk/.nvmrc) |
| Default model | `DEFAULT_MODEL_ID` in [`agent/src/agentcore_app.py`](agent/src/agentcore_app.py) |

### AWS Region

These examples use `us-west-2`. Check [AgentCore region availability](https://docs.aws.amazon.com/bedrock-agentcore/latest/devguide/agentcore-regions.html) and model availability before choosing another region.

```bash
export AWS_REGION=us-west-2
export AWS_DEFAULT_REGION=us-west-2
aws sts get-caller-identity
```

Check that the returned account is where you intend to deploy. Set `AWS_PROFILE` first if using a named profile.

## Configuration

To override the [default model](#versions), copy `agent/.env.example` to `agent/.env` and set `BEDROCK_MODEL_ID` to a tool-capable Bedrock model ID.

CDK reads `agent/.env` automatically. Local runs need [`--env-file .env`](agent/README.md#configuration).

Shell variables take precedence over the file. Empty or whitespace-only model values use the default. `LOG_LEVEL` configures local logging; the deployed runtime uses INFO.

CDK no longer reads `cdk/.env`. In older forks, move its model settings to `agent/.env`.

## Deploy

From the repository root, with the region set as above:

```bash
cd cdk
npm ci
npx cdk bootstrap  # Once per AWS account/region
npm run cdk:deploy
```

This creates or updates `StrandsAgentStack`. Save the `RuntimeArn` and `RuntimeId` outputs.

## Smoke Test

Set `RUNTIME_ARN` to the deployment output:

```bash
RUNTIME_ARN="<RuntimeArn output>"
aws bedrock-agentcore invoke-agent-runtime \
  --region us-west-2 \
  --agent-runtime-arn "$RUNTIME_ARN" \
  --qualifier DEFAULT \
  --content-type application/json \
  --cli-binary-format raw-in-base64-out \
  --cli-read-timeout 180 \
  --payload '{"prompt":"Use unit_converter to convert 100 c to f."}' \
  response.json
cat response.json
```

Expect JSON like this; wording varies:

```json
{"status":"success","response":"100°C = 212°F.\n"}
```

Check both `status` and the answer; HTTP success alone is not enough. You can also ask `Use letter_counter to count r in strawberry.` and expect 3.

## Logs and Troubleshooting

To follow one request across logs and traces, see [OBSERVABILITY.md](OBSERVABILITY.md). To tail the logs, use the `RuntimeId` output:

```bash
RUNTIME_ID="<RuntimeId output>"
aws logs tail "/aws/bedrock-agentcore/runtimes/${RUNTIME_ID}-DEFAULT" \
  --region us-west-2 --since 10m --follow
```

- Build failure: check `docker ps` and the CDK build output.
- Access denied: check the active AWS identity, deployment permissions, and Bedrock model access.
- `status: "error"`: inspect the runtime logs for the underlying exception.

## Customize and Redeploy

After [changing the agent](agent/README.md#adding-tools), run the [development checks](CONTRIBUTING.md#checks), then repeat `npm run cdk:deploy` and the smoke test.

## Cleanup

From the repository root:

```bash
cd cdk
npm run cdk:destroy
```

This removes the runtime and its IAM resources.
