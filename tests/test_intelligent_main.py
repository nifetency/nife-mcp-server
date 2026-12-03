"""Regression tests for the schema-driven stdio server."""
import asyncio

from nife_mcp_server.intelligent_main import IntelligentNifeMCPServer


def test_dynamic_mutation_uses_environment_token(monkeypatch):
    """Mutations should work with the token configured for the stdio process."""
    captured_tokens = []

    class FakeClient:
        def __init__(self, access_token):
            captured_tokens.append(access_token)

        def execute_query(self, query):
            return {"data": {"deploy": {"id": "deployment-1"}}}

    monkeypatch.setenv("NIFE_ACCESS_TOKEN", "environment-token")
    monkeypatch.setattr("nife_mcp_server.intelligent_main.NifeGraphQLClient", FakeClient)
    server = IntelligentNifeMCPServer()
    server.schema_manager.schema_loaded = True
    server.schema_manager.mutations_cache = {
        "deploy": {
            "args": [{"name": "input"}],
            "type": {"kind": "OBJECT", "name": "DeployResult"},
        }
    }

    result = asyncio.run(server._handle_dynamic_mutation("deploy", {"input": {"name": "demo"}}))

    assert result["success"] is True
    assert captured_tokens == ["environment-token"]

    server._generate_tools()
    assert server.tools["mutation_deploy"]["inputSchema"]["required"] == ["input"]
