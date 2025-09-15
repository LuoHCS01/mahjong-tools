# src/stats/visualizer.py

import plotly.express as px
import pandas as pd
from typing import List

from src.models import Game

def player_location_trend(games: List[Game], players: List[str], reg_players: List[str]):
    """玩家顺位趋势（同分时并列更高位次）"""
    played_games = {p: [] for p in players}
    locations = {p: [] for p in players}

    for game in games:
        # 按分数降序
        final_points = sorted(game.final_scores.items(), key=lambda x: x[1], reverse=True)

        ranks = {}
        prev_score = None
        prev_rank = 0
        for i, (player, score) in enumerate(final_points, start=1):
            if score == prev_score:
                rank = prev_rank  # 同分 -> 保持上一位的 rank
            else:
                rank = i
            ranks[player] = rank
            prev_score = score
            prev_rank = rank

        for player, rank in ranks.items():
            played_games[player].append(game.name)
            locations[player].append(rank)

    figs = []
    for player in reg_players:
        fig = px.line(
            x=played_games[player],
            y=locations[player],
            width=min(len(played_games[player]) * 100 + 200, 1680),
            height=250
        )
        fig.update_traces(mode="markers+lines")
        fig.update_layout(
            title=f"玩家 {player} 的顺位走势",
            xaxis_title="场次",
            yaxis_title="顺位",
            yaxis=dict(
                range=[0, 5],
                tickmode="array",
                tickvals=[1, 2, 3, 4],
                ticktext=["1", "2", "3", "4"],
                autorange="reversed"
            )
        )
        figs.append(fig)
    return figs

def game_point_trend(games: List[Game]):
    """各局点数趋势图"""
    figs = []
    for game in games:
        players = list(game.players.values())
        point_df = pd.DataFrame(index=[r.round_name for r in game.round_results] + ["完场"], columns=players)
        for player in players:
            for rnd in game.round_results:
                point_df.at[rnd.round_name, player] = rnd.scores_before[player]
            point_df.at["完场", player] = game.final_scores[player]

        fig = px.line(point_df, x=point_df.index, y=players, height=500)
        fig.update_traces(mode="markers+lines")
        fig.update_layout(title=f"对局 {game.name} 的点数变化趋势", xaxis_title="场次", yaxis_title="点数")
        figs.append(fig)
    figs.reverse()
    return figs