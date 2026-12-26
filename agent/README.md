# Strands Agent

To run the agent locally, follow the [quick start](../README.md#quick-start).

## Configuration

To change the model or log level, copy `.env.example` to `.env` in `agent/`, edit it, and run from there:

```bash
uv run --env-file .env python src/agentcore_app.py
```

Without `--env-file`, local runs ignore `.env`. CDK deployments pick up its model setting automatically; see [deployment configuration](../DEPLOYMENT.md#configuration).

## Adding Tools

Add a tool in `src/tools/`, following `custom_tools.py`:

```python
from strands import tool


@tool
def greet(name: str) -> str:
    """Greet someone by name."""
    return f"Hello, {name}!"
```

Export it from `src/tools/__init__.py`, import it in `src/agentcore_app.py`, and add it to the `tools` list in `get_agent()`. Remove any demo tools you do not need, and test your tool in `tests/test_tools/`.

The custom `unit_converter` supports `c`/`f`, `km`/`mi`, and `kg`/`lb`.

The SDK `python_repl` runs each call in a fresh interpreter. Code has the agent process's filesystem, network, and AWS permissions, locally or in the deployed AgentCore session. It adds no isolation.

Ask `Use python_repl to print 42 * 137.` and expect 5754.

## Development

See the [development checks](../CONTRIBUTING.md#checks).
