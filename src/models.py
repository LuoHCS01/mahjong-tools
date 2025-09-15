# src/models.py

from dataclasses import dataclass, field
from typing import Dict, List, Any
import copy

from src.constants import *

@dataclass
class WinResult:
    winner: str
    is_tsumo: bool
    loser: str = ""
    yaku: List[str] = field(default_factory=list)
    dora: int = 0
    aka: int = 0
    ura: int = 0
    fan: str = "" # 可以是 "1" (1番) 或 "1bym" (1倍役满)
    fu: int = 0
    points: int = 0

    def to_dict(self):
        if self.fan.endswith("倍役满"): fan = self.fan
        elif not self.fan.endswith("bym"): fan = int(self.fan)
        else: fan = f"{self.fan[:-3]}倍役满"
        return {
            "胡牌者": self.winner,
            "是否自摸": "是" if self.is_tsumo else "否",
            "放铳者": self.loser,
            "役种": self.yaku,
            "Dora": self.dora,
            "Aka": self.aka,
            "Ura": self.ura,
            "番数": fan,
            "符数": self.fu,
            "打点": self.points
        }

@dataclass
class RoundResult:
    round_name: str
    riichi_players: List[str]
    wins: List[WinResult]
    is_draw: bool
    scores_before: Dict[str, int]
    scores_after: Dict[str, int]

    def to_dict(self):
        return {
            "场次": self.round_name,
            "立直家": self.riichi_players,
            "胡牌": [win.to_dict() for win in self.wins],
            "局前点数": self.scores_before,
            "局后点数": self.scores_after,
        }

@dataclass
class GameState:
    wind: str = "东"
    round_num: int = 1
    honba: int = 0
    riichi_sticks: int = 0
    scores: Dict[str, int] = field(default_factory=dict)
    
    @property
    def dealer(self) -> str:
        """根据当前局数获取庄家姓名"""
        player_names = list(self.scores.keys())
        dealer_index = (self.round_num - 1) % 4
        return player_names[dealer_index]

    def get_round_name(self) -> str:
        return f"{self.wind}{self.round_num}局{self.honba}本场"

    def get_player_by_id(self, player_id: str) -> str:
        """根据相对位置(1-4)获取玩家全名"""
        player_names = list(self.scores.keys())
        
        index = (self.round_num + int(player_id) - 2) % 4
        return player_names[index]
    
    def get_players_by_ids(self, player_ids_str: str) -> List[str]:
        if not player_ids_str:
            return []
        return [self.get_player_by_id(pid) for pid in player_ids_str.split(" ")]


@dataclass
class Game:
    name: str
    game_type: str
    rule: str
    players: Dict[str, str] # { "东家": "张三", ... }
    round_results: List[RoundResult] = field(default_factory=list)
    final_scores: Dict[str, int] = field(default_factory=dict)
    
    # 历史状态，用于回退，不写入最终json
    history: List[GameState] = field(default_factory=list, repr=False)

    @classmethod
    def from_dict(cls, data: Dict, history_data: List[Dict] = []):
        game = cls(
            name=data["名称"],
            game_type=data["游戏类型"],
            rule=data["规则"],
            players=data["玩家"],
            final_scores=data.get("最终点数", {})
        )
        game.round_results = [
            RoundResult(
                round_name=r["场次"],
                riichi_players=r["立直家"],
                wins=[WinResult(**{
                    "winner": w["胡牌者"],
                    "is_tsumo": w["是否自摸"] == "是",
                    "loser": w.get("放铳者", ""),
                    "yaku": w["役种"],
                    "dora": w["Dora"],
                    "aka": w["Aka"],
                    "ura": w["Ura"],
                    "fan": str(w["番数"]),
                    "fu": w["符数"],
                    "points": w["打点"]
                }) for w in r["胡牌"]],
                is_draw=not r["胡牌"],
                scores_before=r["局前点数"],
                scores_after=r["局后点数"]
            ) for r in data["对局结果"]
        ]
        game.history = [GameState(**hs) for hs in history_data]
        return game

    def to_dict(self):
        return {
            "名称": self.name,
            "游戏类型": self.game_type,
            "规则": self.rule,
            "玩家": self.players,
            "对局结果": [res.to_dict() for res in self.round_results],
            "最终点数": self.final_scores,
        }

    def history_to_list_dict(self):
        return [vars(gs) for gs in self.history]
        
    def get_current_state(self) -> GameState:
        return copy.deepcopy(self.history[-1])
    
    def update_current_state(self, next_state: GameState):
        self.history[-1] = next_state