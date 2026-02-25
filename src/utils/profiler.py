import cProfile
import pstats
from contextlib import contextmanager
from pathlib import Path


@contextmanager
def profile(name: str = "profile", top_n: int = 10):
    """コードブロックのプロファイリングをコンテキストマネージャー。

    Args:
        name (str): プロファイル結果のファイル名
        top_n (int): 表示する上位N個の結果
    """
    profiler = cProfile.Profile()
    profiler.enable()

    try:
        yield profiler
    finally:
        profiler.disable()
        
        # 結果の集計
        stats = pstats.Stats(profiler)
        stats.strip_dirs()
        stats.sort_stats("cumulative")
        
        # コンソールに出力
        print(f"\n=== Performance Profile: {name} ===")
        stats.print_stats(top_n)
        
        # ファイルに保存（詳細分析用）
        profile_dir = Path("profiles")
        profile_dir.mkdir(exist_ok=True)
        stats.dump_stats(profile_dir / f"{name}.prof")
