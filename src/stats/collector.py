# src/stats/collector.py

from typing import List

from src.models import Game
from src.io_handler import IOHandler
from src.constants import *

def collect_games(io_handler: IOHandler) -> List[Game]:
    """读取所有半庄对局，返回 Game 实例列表"""
    filenames = [f for f in io_handler.list_dir() if f.endswith(".json") and f != "nickname_list.json"]
    filenames.sort()
    games: List[Game] = []
    for filename in filenames:
        data = io_handler.load_json(filename)
        if not data:
            continue
        if data.get("游戏类型") == GAME_TYPE_HANCHAN:
            games.append(Game.from_dict(data))
    return games

def collect_players(games: List[Game]) -> List[str]:
    """获取所有玩家"""
    players = set()
    for game in games:
        players.update(game.players.values())
    return list(players)