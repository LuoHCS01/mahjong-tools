# src/round_manager.py

from typing import Tuple, Dict, List
import copy

from src.models import Game, GameState, RoundResult, WinResult
from src.io_handler import IOHandler
from src.scoring import calculate_points, parse_fan_input
from src.constants import *

class RoundManager:
    def __init__(self, game: Game, io: IOHandler):
        self.game = game
        self.io = io

    def play_round(self) -> Tuple[bool, bool, bool]:
        """进行一局游戏，返回(庄家是否连庄, 是否流局, 本局是否结束)"""
        current_state = self.game.get_current_state()
        
        # 记录局前点数
        scores_before = copy.deepcopy(current_state.scores)

        # 1. 立直
        riichi_players_ids = self.io.get_input("\n立直家（用空格分隔）[东家(1)，南家(2)，西家(3), 北家(4)]：")
        riichi_players = current_state.get_players_by_ids(riichi_players_ids)
        for player in riichi_players:
            current_state.scores[player] -= 1000
        current_state.riichi_sticks += len(riichi_players)

        # 2. 流局判断
        if self.io.confirm_action("是否流局[是(y)/否(default)]：", 'y'):
            is_dealer_tenpai, round_over = self._handle_draw(current_state)
            if round_over:
                self._finalize_round(current_state, scores_before, riichi_players, [], True)
            return is_dealer_tenpai, True, True
            
        # 3. 和牌处理
        dealer_won, round_over = self._handle_win(current_state, riichi_players, scores_before)
        return dealer_won, False, round_over

    def _handle_draw(self, state: GameState) -> Tuple[bool, bool]:
        """处理流局逻辑，返回(是否连庄, 本局是否结束)"""
        draw_type = self.io.get_input("流局类型[荒牌流局(default)/其他途中流局(o)]：")
        
        if draw_type != 'o': # 荒牌流局
            tenpai_players_ids = self.io.get_input("听牌者（用空格分隔）[东家(1)，南家(2)，西家(3), 北家(4)]：")
            tenpai_players = state.get_players_by_ids(tenpai_players_ids)
            
            num_tenpai = len(tenpai_players)
            if 0 < num_tenpai < 4:
                payment_per_noten = 3000 // (4 - num_tenpai)
                gain_per_tenpai = 3000 // num_tenpai
                all_players = list(state.scores.keys())
                for player in all_players:
                    if player in tenpai_players:
                        state.scores[player] += gain_per_tenpai
                    else:
                        state.scores[player] -= payment_per_noten
            
            return state.dealer in tenpai_players, True
        
        else: # 途中流局
            if self.game.rule == RULE_M_LEAGUE:
                self.io.display_message("M规没有途中流局，请检查！")
                return False, False
            return True, True # 途中流局需要连庄

    def _handle_win(self, state: GameState, riichi_players: List[str], scores_before: Dict) -> Tuple[bool, bool]:
        """处理和牌逻辑，返回(庄家是否和牌, 本局是否结束)"""
        winner_ids = self.io.get_input("胡牌者（一炮多响用空格分隔）[东家(1)，南家(2)，西家(3), 北家(4)]：")
        winners = state.get_players_by_ids(winner_ids)
        
        if not winners:
            self.io.display_message("未流局时必有玩家胡牌，请检查！")
            return False, False

        loser_id = self.io.get_input("放铳者（留空表示自摸）[东家(1)/南家(2)/西家(3)/北家(4)]：")
        is_tsumo = not loser_id
        loser = "" if is_tsumo else state.get_player_by_id(loser_id)

        # 规则检查
        if self.game.rule == RULE_M_LEAGUE and len(winners) > 1:
            self.io.display_message("M规不支持一炮多响，请检查！")
            return False, False
        if len(winners) > 1 and is_tsumo:
            self.io.display_message("一炮多响必有玩家放铳，请检查！")
            return False, False
        if loser in winners:
            self.io.display_message("胡牌玩家不可能放铳，请检查！")
            return False, False

        win_results = []
        # 按出牌顺序结算（头跳）
        sorted_winners = self._sort_winners_for_multi_ron(winners, loser)

        # 立直棒和本场费的头跳处理
        initial_riichi_sticks = state.riichi_sticks
        initial_honba_fee = state.honba * 300
        
        for i, winner_name in enumerate(sorted_winners):
            self.io.display_message(f"\n记录玩家 [{winner_name}] 的和牌信息:")
            
            riichi_bonus = initial_riichi_sticks * 1000 if i == 0 else 0
            honba_bonus = initial_honba_fee if i == 0 else 0
            
            win_result = self._process_single_win(winner_name, is_tsumo, loser, state, riichi_bonus, honba_bonus)
            win_results.append(win_result)

        state.riichi_sticks = 0 # 所有立直棒被清空
        
        self._finalize_round(state, scores_before, riichi_players, win_results, False)
        
        dealer_won = any(winner == state.dealer for winner in winners)
        return dealer_won, True

    def _process_single_win(self, winner_name: str, is_tsumo: bool, loser_name: str, state: GameState, riichi_bonus: int, honba_bonus: int) -> WinResult:
        yaku, dora, aka, ura, fan_str, fu = self.io.get_win_details()
        fan, yakuman = parse_fan_input(fan_str)
        
        # 计算点数
        child_pay, dealer_pay = calculate_points(is_tsumo, yakuman, fan, fu, self.game.rule)

        total_points = 0
        is_dealer_win = (winner_name == state.dealer)

        if is_tsumo:
            if is_dealer_win:
                total_points = 3 * dealer_pay
                for name, score in state.scores.items():
                    if name != winner_name:
                        state.scores[name] -= (dealer_pay + state.honba * 100)
            else: # 子家自摸
                total_points = 2 * child_pay + dealer_pay
                for name, score in state.scores.items():
                    if name == state.dealer:
                        state.scores[name] -= (dealer_pay + state.honba * 100)
                    elif name != winner_name:
                        state.scores[name] -= (child_pay + state.honba * 100)
        else: # 荣和
            total_points = dealer_pay if is_dealer_win else child_pay
            state.scores[loser_name] -= (total_points + honba_bonus)

        state.scores[winner_name] += (total_points + riichi_bonus + honba_bonus)
        self.io.display_message(f"打点: {total_points}")
        
        return WinResult(
            winner=winner_name, is_tsumo=is_tsumo, loser=loser_name, yaku=yaku, 
            dora=dora, aka=aka, ura=ura, fan=fan_str, fu=fu, points=total_points
        )
    
    def _sort_winners_for_multi_ron(self, winners: List[str], loser: str) -> List[str]:
        if len(winners) <= 1:
            return winners
        
        # 找到放铳者和和牌者在初始座位中的索引
        all_players = list(self.game.players.values())
        loser_idx = all_players.index(loser)
        
        # 计算每个和牌者相对于放铳者的距离
        winner_distances = []
        for winner in winners:
            winner_idx = all_players.index(winner)
            distance = (winner_idx - loser_idx + 4) % 4
            winner_distances.append((winner, distance))

        # 按距离排序，距离小的（下家）优先
        winner_distances.sort(key=lambda x: x[1])
        return [w[0] for w in winner_distances]

    def _finalize_round(self, final_state: GameState, scores_before: Dict, riichi_players: List, wins: List, is_draw: bool):
        round_result = RoundResult(
            round_name=final_state.get_round_name(),
            riichi_players=riichi_players,
            wins=wins,
            is_draw=is_draw,
            scores_before=scores_before,
            scores_after=copy.deepcopy(final_state.scores)
        )
        self.game.round_results.append(round_result)
        self.game.history.append(final_state)