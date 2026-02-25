import asyncio
from importlib.metadata import version

import mcp.types as types
from mcp.server import Server


async def test_installation():
    """MCPインストールの検証"""
    print("MCPインストールテスト開始...")

    # MCPバージョンの確認
    mcp_version = version("mcp")
    print(f"☑︎ MCPバージョン: {mcp_version}")

    # サーバー作成のテスト
    try:
        server = Server("test-server")
        print("☑︎ MCP server initialized successfully.")
    except Exception as e:
        print(f"☒ Failed to initialize MCP server: {e}")
        return

    # ツール登録のテスト
    @server.list_tools()
    async def handle_list_tools() -> list[types.Tool]:  # type: ignore
        """利用可能なツールを返す"""
        return [
            types.Tool(
                name="test_tool",
                description="テスト用ツール",
                inputSchema={
                    "type": "object",
                    "properties": {},
                },
            )
        ]

    @server.call_tool()
    async def handle_call_tool(  # type: ignore
        name: str, arguments: dict[str, object] | None
    ) -> list[types.TextContent]:
        """ツール呼び出しを処理する"""
        if name == "test_tool":
            return [types.TextContent(type="text", text="Hello MCP!")]
        raise ValueError(f"Unknown tool: {name}")

    print("☑︎ ツール登録成功")
    print("\nインストール完了！MCPサーバー開発の準備ができました。")


if __name__ == "__main__":
    asyncio.run(test_installation())
