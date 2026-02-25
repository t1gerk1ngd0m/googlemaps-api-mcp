# MCP Server Boilerplate
このリポジトリは[MCPサーバー開発大全](https://amzn.asia/d/fSfVuSq)の第一章をもとに、MCPサーバーの開発のためのboilerplateとして作成しました。  
誤植や既に古くなっている設定はよしなにアレンジしています。

## ローカル環境で有用な設定
### エイリアス設定
`~/.bashrc` or `~/.zshrc` or `~/.config/fish/config.fish` に下記を追加
```bash
alias mcp="python -m src.server"
alias mcptest="python -m pytest tests/ -v"
alias mcpformat="black src/ tests/ --line-length=100"
alias mcplint="ruff check src/ tests/"
alias mcpdev="MCP_LOG_LEVEL=DEBUG python -m src.server"
```

### プロジェクト環境の自動有効化
- bash or zsh
`~/.bashrc` or `~/.zshrc` に下記を追加
```bash
cd(){
    builtin cd "$@"
    if [[ -f .venv/bin/activate ]]; then
        source .venv/bin/activate
    fi
}
```

- fish
`~/.config/fish/config.fish`に下記を追加
```bash
function cd
    builtin cd $argv
    if test -f .venv/bin/activate.fish
        source .venv/bin/activate.fish
    end
end
```
