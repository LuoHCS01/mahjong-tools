# src/io_handler.py

import json
import os
from typing import Dict, Any, Tuple

from src.models import GameState
from src.constants import *

class IOHandler:
    def __init__(self, out_dir: str):
        self.out_dir = out_dir
        if not os.path.exists(out_dir):
            os.makedirs(out_dir)

    # --- File Operations ---
    def list_dir(self) -> Any:
        try:
            filenames = os.listdir(self.out_dir)
            return filenames
        except FileNotFoundError:
            return None

    def load_json(self, filename: str) -> Any:
        try:
            with open(os.path.join(self.out_dir, filename), "r", encoding="utf-8") as f:
                return json.load(f)
        except FileNotFoundError:
            return None

    def dump_json(self, data: Any, filename: str):
        with open(os.path.join(self.out_dir, filename), "w", encoding="utf-8") as f:
            json.dump(data, f, indent=4, ensure_ascii=False)
            
    def remove_file(self, filename: str):
        path = os.path.join(self.out_dir, f"{filename}_his.json")
        if os.path.exists(path):
            os.remove(path)

    # --- User Interaction ---
    @staticmethod
    def get_input(prompt: str) -> str:
        print(prompt, end="")
        return input()

    @staticmethod
    def display_message(message: str):
        print(message)

    @staticmethod
    def display_round_start(state: GameState):
        print(f"\n========================= {state.get_round_name()} =========================\n")
        print(f"当前点数：{state.scores}，立直棒：{state.riichi_sticks}根\n")

    def confirm_action(self, prompt: str, confirm_char: str = 'y') -> bool:
        return self.get_input(prompt).lower() == confirm_char

    # --- Game Setup ---
    def setup_new_game(self) -> Tuple[str, str, str]:
        game_name = self.get_input("输入对局名称：")

        # 是否覆盖已存在的记录
        while self.load_json(f"{game_name}.json"):
            if self.confirm_action("对局已存在，是否覆盖对局[是(y)/否(default)]："): break
            game_name = self.get_input("输入对局名称：")
        
        game_type_char = self.get_input("输入对局类型[半庄(default)/东风(e)]：")
        game_type = GAME_TYPE_TONPU if game_type_char == 'e' else GAME_TYPE_HANCHAN
        
        rule_char = self.get_input("输入对局规则[M规(default)/雀魂(q)/其他(o)]：")
        if rule_char == 'q':
            game_rule = RULE_MAJSOUL
        elif rule_char == 'o':
            game_rule = RULE_OTHER
        else:
            game_rule = RULE_M_LEAGUE
        
        return game_name, game_type, game_rule
        
    def setup_players(self) -> Dict[str, str]:
        nickname_data = self.load_json(f"{NICKNAME_FILE}.json")
        if nickname_data is None:
            nickname_data = {"玩家": {}, "新玩家编号": 0}

        while True:
            game_players = {}
            print("输入玩家昵称：")
            for loc in SEATS:
                player_nickname = self.get_input(f"{loc}：")
                if player_nickname in nickname_data["玩家"]:
                    game_players[loc] = nickname_data["玩家"][player_nickname]
                else:
                    player_fullname = self.get_input(f"输入新玩家全名（留空则用编号记录）：")
                    if not player_fullname:
                        player_fullname = f"玩家{nickname_data['新玩家编号']:03d}"
                        nickname_data["新玩家编号"] += 1
                    else:
                        nickname_data["玩家"][player_nickname] = player_fullname
                    game_players[loc] = player_fullname
            
            self.display_message(str({k: v for k, v in game_players.items()}))
            if not self.confirm_action("玩家全名是否正确？[是(default)/否(n)]：", 'n'):
                break
        
        self.dump_json(nickname_data, f"{NICKNAME_FILE}.json")
        return game_players

    # --- Round Interaction ---
    def get_win_details(self) -> Tuple:
        while True:
            try:
                yaku_input = self.get_input(f"役种（用空格分隔）{YAKU_STR}").split(" ")
                yaku = [YAKU[h] for h in yaku_input]
                break
            except KeyError:
                self.display_message("输入有误，请重新输入！")
        
        dora = int(self.get_input("Dora："))
        aka = int(self.get_input("Aka："))
        ura = int(self.get_input("Ura："))
        fan_str = str(self.get_input("番数[x番(x)/x倍役满(xbym)]："))
        fu = int(self.get_input("符数："))
        
        return yaku, dora, aka, ura, fan_str, fu