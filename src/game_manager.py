# src/game_manager.py

from typing import Optional

from src.models import Game, GameState
from src.io_handler import IOHandler
from src.round_manager import RoundManager
from src.constants import *

class GameManager:
    def __init__(self):
        self.io = IOHandler(DATA_DIR)
        self.game: Optional[Game] = None

    def start_game(self):
        """加载或创建新游戏"""
        if self.io.confirm_action("是否载入未完成的对局[是(y)/否(default)]：", 'y'):
            self._load_game()
        else:
            self._new_game()

    def run(self):
        """主游戏循环"""
        if not self.game:
            self.io.display_message("游戏未初始化！")
            return

        is_game_over = False
        while not is_game_over:
            # 当前局次信息和回退对局
            self.io.display_round_start(self.game.get_current_state())
            self._handle_rollback()
            
            # 开始一局游戏
            round_mgr = RoundManager(self.game, self.io)
            cont_dealer, is_draw, round_over = round_mgr.play_round()

            # 更新下一局的状态
            if round_over:
                next_state, is_game_over = self._prepare_next_round(cont_dealer, is_draw)
                self.game.update_current_state(next_state)
                self._save_progress()

        self._end_game()

    def _new_game(self):
        name, game_type, rule = self.io.setup_new_game()
        players = self.io.setup_players()
        
        # 玩家列表的顺序决定了东1局的座位
        player_list = [players[SEAT_EAST], players[SEAT_SOUTH], players[SEAT_WEST], players[SEAT_NORTH]]

        self.game = Game(
            name=name,
            game_type=game_type,
            rule=rule,
            players=players
        )
        
        initial_state = GameState(
            scores={name: 25000 for name in player_list}
        )
        self.game.history.append(initial_state)
        
        self.io.display_message("\n对局开始!")
        self._save_progress()

    def _load_game(self):
        while True:
            game_name = self.io.get_input("输入对局名称：")
            game_data = self.io.load_json(f"{game_name}.json")
            history_data = self.io.load_json(f"{game_name}_his.json")
            if game_data and history_data:
                self.game = Game.from_dict(game_data, history_data)
                self.io.display_message("对局已载入！")
                break
            else:
                self.io.display_message("对局不存在！")

    def _handle_rollback(self):
        while self.io.confirm_action("开始记录本局，或回退至上一局[开始记录(default)/回退(b)]：", 'b'):
            if len(self.game.history) <= 1:
                self.io.display_message("\n已经到头了，无法回退！")
                break
            self.game.history.pop()
            self.game.round_results.pop()
            self._save_progress()
            self.io.display_message("已回退一局。")
            self.io.display_round_start(self.game.get_current_state())

    def _prepare_next_round(self, cont_dealer: bool, is_draw: bool) -> bool:
        """根据本局结果更新下一局状态，并判断游戏是否结束"""
        next_state = self.game.get_current_state()

        if not cont_dealer: next_state.round_num += 1
        if cont_dealer or is_draw: next_state.honba += 1
        else: next_state.honba = 0

        # 南入/西入后达到30000点立即结束
        if max(next_state.scores.values()) >= 30000:
            if self.game.game_type == GAME_TYPE_HANCHAN:
                if next_state.wind == WIND_WEST: return next_state, True
            if self.game.game_type == GAME_TYPE_TONPU:
                if next_state.wind == WIND_SOUTH: return next_state, True
        
        # 判断击飞后游戏是否结束
        if min(next_state.scores.values()) < 0:
            if self.game.rule == RULE_MAJSOUL: return next_state, True
            if self.game.rule == RULE_OTHER:
                if self.io.confirm_action("\n已有玩家被击飞，游戏是否继续？[是(default)/否(n)]：", 'n'):
                    return next_state, True
        
        # 判断南4/东4的1位庄家连庄时是否结束
        if cont_dealer:
            if self._check_end_all_last(next_state):
                return next_state, True

        # 更换场风并判断游戏是否结束
        if next_state.round_num > 4:
            next_state.round_num = 1
            if self.game.game_type == GAME_TYPE_HANCHAN:
                if next_state.wind == WIND_EAST: next_state.wind = WIND_SOUTH
                elif next_state.wind == WIND_SOUTH:
                    return next_state, self._check_end_wind_change(next_state)
                elif next_state.wind == WIND_WEST: return next_state, True # 西入后到西4必结束
            elif self.game.game_type == GAME_TYPE_TONPU:
                if next_state.wind == WIND_EAST:
                    return next_state, self._check_end_wind_change(next_state)
                elif next_state.wind == WIND_SOUTH: return next_state, True # 南入后到南4必结束

        return next_state, False
    
    def _check_end_all_last(self, state: GameState) -> bool:
        """all_last的1位庄家连庄时是否结束"""

        # 判断是否满足all_last时1位为庄家的条件
        end_wind = WIND_SOUTH if self.game.game_type == GAME_TYPE_HANCHAN else WIND_EAST
        if state.wind != end_wind: return False
        if state.round_num != 4: return False
        scores = list(state.scores.values())
        if max(scores) < 30000: return False
        if scores[-1] <= max(scores[:-1]): return False

        if self.game.rule == RULE_M_LEAGUE: return False
        elif self.game.rule == RULE_MAJSOUL: return True
        elif self.game.rule == RULE_OTHER:
            return self.io.confirm_action("All last时1位连庄，游戏是否继续？[是(default)/否(n)]", "n")

    def _check_end_wind_change(self, state: GameState) -> bool:
        """all_last庄家下庄时检查是否结束"""

        # 达到30000点，必定结束
        if max(state.scores.values()) >= 30000:
            return True
        
        # 未达到30000点，检查是否需要西入/南入
        if self.game.rule == RULE_M_LEAGUE:
            return True
        if self.game.rule == RULE_MAJSOUL:
            state.wind = WIND_WEST if self.game.game_type == GAME_TYPE_HANCHAN else WIND_SOUTH
            return False
        if self.io.confirm_action("\n还未有玩家达到30000分，是否西(南)入？[是(y)/否(default)]：", 'y'):
            state.wind = WIND_WEST if self.game.game_type == GAME_TYPE_HANCHAN else WIND_SOUTH
            return False
        
        return True

    def _end_game(self):
        final_state = self.game.get_current_state()
        
        # 结算立直棒
        if final_state.riichi_sticks > 0:
            max_score = max(final_state.scores.values())

            top_players = [
                player for player, score in final_state.scores.items() 
                if score == max_score
            ]
            
            total_riichi_points = final_state.riichi_sticks * 1000

            if len(top_players) > 1:
                self.io.display_message(
                    f"\n有 {len(top_players)} 位玩家同为一位，"
                    f"剩余的 {total_riichi_points} 点立直棒将被平分。"
                )
                # 因为概率太小，默认不出现3人同分1位的情况
                points_per_player = total_riichi_points // len(top_players)
                
                for player in top_players:
                    final_state.scores[player] += points_per_player
            elif len(top_players) == 1:
                final_state.scores[top_players[0]] += total_riichi_points

            final_state.riichi_sticks = 0
            
        self.game.final_scores = final_state.scores
        self.io.display_message(f"\n对局结束!\n\n最终点数：{self.game.final_scores}\n")
        
        # 保存最终结果并删除历史文件
        self.io.dump_json(self.game.to_dict(), f"{self.game.name}.json")
        self.io.remove_file(self.game.name)

    def _save_progress(self):
        if self.game:
            self.io.dump_json(self.game.to_dict(), f"{self.game.name}.json")
            self.io.dump_json(self.game.history_to_list_dict(), f"{self.game.name}_his.json")