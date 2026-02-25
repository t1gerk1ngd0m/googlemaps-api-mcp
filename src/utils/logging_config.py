import logging
import sys
from pathlib import Path
from datetime import datetime


def setup_logging(level: str = "INFO", log_to_file: bool = True) -> logging.Logger:
    """MCPサーバー用のロギング設定
    Args:
        level (str): ログレベル (例: "DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")
        log_to_file (bool): ログをファイルに保存するかどうか
        
    RETURNS:
        設定済みのloggerインスタンス
    """

    # ログディレクトリの作成
    log_dir = Path("logs")
    log_dir.mkdir(exist_ok=True)

    # フォーマッターの設定
    formatter = logging.Formatter(
        "%(asctime)s - %(name)s - %(levelname)s - [%(filename)s:%(lineno)d] - %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S",
    )

    # ルートロガーの設定
    logger = logging.getLogger("mcp_server")
    logger.setLevel(level)

    # コンソールハンドラーの設定
    console_handler = logging.StreamHandler(sys.stdout)
    console_handler.setLevel(level)
    console_handler.setFormatter(formatter)
    logger.addHandler(console_handler)

    # ファイルハンドラーの設定(日付ごとにローテーション)
    if log_to_file:
        log_file = log_dir / f"mcp-server-{datetime.now().strftime('%Y%m%d')}.log"
        file_handler = logging.FileHandler(log_file, encoding="utf-8")
        file_handler.setLevel(level)
        file_handler.setFormatter(formatter)
        logger.addHandler(file_handler)

    return logger


logger = setup_logging(level="DEBUG")
