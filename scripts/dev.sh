#!/bin/bash
# 開発サーバー起動スクリプト

echo "Starting MCP Development Server..."

# 環境変数設定
export MCP_LOG_LEVEL=DEBUG
export ENABLE_REMOTE_DEBUG=true

# 仮想環境の有効化
source .venv/bin/activate

# サーバー起動
echo "Server starting with debug mode enabled..."
python -m src.server
