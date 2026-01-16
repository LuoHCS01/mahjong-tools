# src/stats/run_stats.py

from src.io_handler import IOHandler
from src.models import Game
from src.constants import *
from src.stats.collector import collect_games, collect_players
from src.stats.analyzer import detailed_stats, big_wins, point_flows, yakus_ratio, rare_yaku_stat
from src.stats.visualizer import player_location_trend, game_point_trend
from src.stats.excel_utils import excel_writer

import pandas as pd
import os

def run_pipeline(output_dir: str = STATS_DIR):
    # 1. 初始化 IO
    io_handler = IOHandler(DATA_DIR)

    # 2. 收集数据
    games: list[Game] = collect_games(io_handler)
    players: list[str] = collect_players(games)

    # 3. 详细数据统计表
    stats_df = detailed_stats(games, players)

    # 按总场数区分常客和游客
    reg_th = 15
    reg_players = stats_df.columns[stats_df.loc["总场数"] >= reg_th].tolist()
    occ_players = stats_df.columns[stats_df.loc["总场数"] < reg_th].tolist()

    # 生成 Excel 文件
    sheets = {
        "常客玩家": stats_df[reg_players],
        "游客玩家": stats_df[occ_players]
    }
    excel_writer(os.path.join(output_dir, STATS_DETAIL), sheets)
    io_handler.display_message(f"已生成文件 {STATS_DETAIL}")

    # 4. 大牌统计
    big_wins_df = big_wins(games)
    sheets = {"合集": big_wins_df}

    # 每个常客玩家单独输出
    for player in reg_players:
        player_df = big_wins_df[big_wins_df["胡牌者"] == player].drop(columns=["胡牌者"])
        player_df.index = range(1, len(player_df) + 1)
        sheets[player] = player_df

    # 生成 Excel 文件
    excel_writer(os.path.join(output_dir, STATS_BIG_WIN), sheets)
    io_handler.display_message(f"已生成文件 {STATS_BIG_WIN}")
    
    # 5. 玩家间点数移动
    flow_dfs = point_flows(games, reg_players, players)
    excel_writer(os.path.join(output_dir, STATS_FLOW), flow_dfs)
    io_handler.display_message(f"已生成文件 {STATS_FLOW}")

    # 6. 役种频率表
    yakus_df = yakus_ratio(games)
    sheets = {"役种频率一览": yakus_df}
    excel_writer(os.path.join(output_dir, STATS_YAKU), sheets)
    io_handler.display_message(f"已生成文件 {STATS_YAKU}")

    # 7. 稀有役种统计
    rare_yaku_df = rare_yaku_stat(games)
    sheets = {"稀有役种统计": rare_yaku_df}
    excel_writer(os.path.join(output_dir, STATS_RARE_YAKU), sheets)
    io_handler.display_message(f"已生成文件 {STATS_RARE_YAKU}")

    # 8. 顺位趋势图
    figs = player_location_trend(games, players, reg_players)
    with open(os.path.join(output_dir, STATS_LOC), "w", encoding="utf-8") as f:
        for fig in figs:
            f.write(fig.to_html(full_html=False, include_plotlyjs="cdn"))
    io_handler.display_message(f"已生成文件 {STATS_LOC}")

    # 9. 点数趋势图
    figs = game_point_trend(games)
    with open(os.path.join(output_dir, STATS_POINTS), "w", encoding="utf-8") as f:
        for fig in figs:
            f.write(fig.to_html(full_html=False, include_plotlyjs="cdn"))
    io_handler.display_message(f"已生成文件 {STATS_POINTS}")

if __name__ == "__main__":
    run_pipeline()