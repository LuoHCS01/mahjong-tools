# src/stats/analyzer.py

import pandas as pd
from typing import List, Dict

from src.models import Game
from src.scoring import parse_fan_input, calculate_points
from src.constants import *

def detailed_stats(games: List[Game], players: List[str]) -> pd.DataFrame:
    """生成详细数据统计表"""
    data_index = [
        "总场数", "总局数", "总得点", "素点", "一位率", "二位率", "三位率", "四位率", "被飞率", "平均顺位", "最高点数",
        "胡牌率", "自摸率", "放铳率", "立直率", "立直胡率", "立直铳率", "平均打点", "立直打点", "平均铳点",
        "打点效率", "铳点损失", "净打点", "被炸率", "被炸点", "局收支", "悬赏牌", "中里率", "里2数", "里3+数", "一发率"
    ]
    stat_df = pd.DataFrame(0.0, index=data_index, columns=players)

    # 辅助计数表
    aux_index = [
        "局数", "胡牌数", "自摸数", "放铳数", "立直数", "立直胡牌数", "立直放铳数",
        "总打点", "立直打点", "总铳点", "坐庄数", "被炸数", "被炸点",
        "表宝牌数", "赤宝牌数", "里宝牌数", "中里次数", "里2数", "里3+数", "一发数"
    ]
    stat_aux = pd.DataFrame(0.0, index=aux_index, columns=players)

    # 总得点及位次（考虑同分时平分马点）
    reward = [50, 10, -10, -30]  # 半庄战马点, 参考 M-League 规则
    stat_df.loc["最高点数"] = -1e9

    for game in games:
        # 按得点降序排序
        final_points = sorted(game.final_scores.items(), key=lambda x: x[1], reverse=True)
        
        # 将同分的玩家分组
        score_to_players = {}
        for player, point in final_points:
            score_to_players.setdefault(point, []).append(player)
        
        # 按分数从高到低遍历
        sorted_scores = sorted(score_to_players.keys(), reverse=True)
        current_index = 0  # 奖励点索引起始
        for score in sorted_scores:
            players_with_score = score_to_players[score]
            num_players = len(players_with_score)
            # 平均分配奖励点
            avg_reward = sum(reward[current_index:current_index + num_players]) / num_players
            for player in players_with_score:
                stat_df.at["总场数", player] += 1
                stat_df.at["总得点", player] += score * 0.001 - 30 + avg_reward
                stat_df.at["素点", player] += score * 0.001 - 25
                # 顺位率累加
                stat_df.at[["一位率", "二位率", "三位率", "四位率"][current_index], player] += 1
                if score < 0:
                    stat_df.at["被飞率", player] += 1
                stat_df.at["最高点数", player] = max(stat_df.at["最高点数", player], score)
            current_index += num_players  # 奖励点索引移动

    # 计算比例
    stat_df.loc[["一位率", "二位率", "三位率", "四位率", "被飞率"]] /= (stat_df.loc["总场数"] + 1e-15)
    stat_df.loc["平均顺位"] = (
        stat_df.loc["一位率"] * 1 + stat_df.loc["二位率"] * 2 +
        stat_df.loc["三位率"] * 3 + stat_df.loc["四位率"] * 4
    )

    # 统计其他数据
    for game in games:
        for rnd in game.round_results:
            # 根据 round_name 判断庄家
            dealer = list(game.players.values())[int(rnd.round_name[1]) - 1]
            stat_aux.at["坐庄数", dealer] += 1

            for player in game.players.values():
                stat_aux.at["局数", player] += 1
            for player in rnd.riichi_players:
                stat_aux.at["立直数", player] += 1

            for win in rnd.wins:
                # 胡牌、放铳统计
                wp = win.winner
                lp = win.loser if not win.is_tsumo else None
                if wp in rnd.riichi_players:
                    stat_aux.at["立直胡牌数", wp] += 1
                    stat_aux.at["立直打点", wp] += win.points
                if lp in rnd.riichi_players:
                    stat_aux.at["立直放铳数", lp] += 1
                stat_aux.at["胡牌数", wp] += 1
                stat_aux.at["总打点", wp] += win.points
                if win.is_tsumo:
                    stat_aux.at["自摸数", wp] += 1
                    if win.points >= 7900 and dealer != wp:
                        stat_aux.at["被炸数", dealer] += 1
                        stat_aux.at["被炸点", dealer] += win.points
                else:
                    stat_aux.at["放铳数", lp] += 1
                    stat_aux.at["总铳点", lp] += win.points
                
                # 宝牌统计
                stat_aux.at["表宝牌数", wp] += win.dora
                stat_aux.at["赤宝牌数", wp] += win.aka
                stat_aux.at["里宝牌数", wp] += win.ura
                if win.ura > 0:
                    stat_aux.at["中里次数", wp] += 1
                if win.ura == 2:
                    stat_aux.at["里2数", wp] += 1
                if win.ura >= 3:
                    stat_aux.at["里3+数", wp] += 1
                if "一发" in win.yaku:
                    stat_aux.at["一发数", wp] += 1

    # 汇总
    stat_df.loc["总局数"] = stat_aux.loc["局数"]
    stat_df.loc["胡牌率"] = stat_aux.loc["胡牌数"] / (stat_aux.loc["局数"] + 1e-15)
    stat_df.loc["自摸率"] = stat_aux.loc["自摸数"] / (stat_aux.loc["胡牌数"] + 1e-15)
    stat_df.loc["放铳率"] = stat_aux.loc["放铳数"] / (stat_aux.loc["局数"] + 1e-15)
    stat_df.loc["立直率"] = stat_aux.loc["立直数"] / (stat_aux.loc["局数"] + 1e-15)
    stat_df.loc["立直胡率"] = stat_aux.loc["立直胡牌数"] / (stat_aux.loc["立直数"] + 1e-15)
    stat_df.loc["立直铳率"] = stat_aux.loc["立直放铳数"] / (stat_aux.loc["立直数"] + 1e-15)
    stat_df.loc["平均打点"] = stat_aux.loc["总打点"] / (stat_aux.loc["胡牌数"] + 1e-15)
    stat_df.loc["立直打点"] = stat_aux.loc["立直打点"] / (stat_aux.loc["立直胡牌数"] + 1e-15)
    stat_df.loc["平均铳点"] = stat_aux.loc["总铳点"] / (stat_aux.loc["放铳数"] + 1e-15)
    stat_df.loc["打点效率"] = stat_df.loc["胡牌率"] * stat_df.loc["平均打点"]
    stat_df.loc["铳点损失"] = stat_df.loc["放铳率"] * stat_df.loc["平均铳点"]
    stat_df.loc["净打点"] = stat_df.loc["打点效率"] - stat_df.loc["铳点损失"]
    stat_df.loc["被炸率"] = stat_aux.loc["被炸数"] / (stat_aux.loc["坐庄数"] + 1e-15)
    stat_df.loc["被炸点"] = stat_aux.loc["被炸点"] / (stat_aux.loc["被炸数"] + 1e-15)
    stat_df.loc["局收支"] = stat_df.loc["素点"] * 1000 / stat_df.loc["总局数"]
    stat_df.loc["悬赏牌"] = (stat_aux.loc["表宝牌数"] + stat_aux.loc["赤宝牌数"] + stat_aux.loc["里宝牌数"]) / (stat_aux.loc["胡牌数"] + 1e-15)
    stat_df.loc["中里率"] = stat_aux.loc["中里次数"] / (stat_aux.loc["立直胡牌数"] + 1e-15)
    stat_df.loc["里2数"] = stat_aux.loc["里2数"]
    stat_df.loc["里3+数"] = stat_aux.loc["里3+数"]
    stat_df.loc["一发率"] = stat_aux.loc["一发数"] / (stat_aux.loc["立直胡牌数"] + 1e-15)

    # 小数点处理
    round0 = ["总场数", "总局数", "最高点数", "平均打点", "立直打点", "平均铳点",
              "打点效率", "铳点损失", "净打点", "被炸点", "局收支", "里2数", "里3+数"]
    stat_df.loc[round0] = stat_df.loc[round0].round(0)
    round1 = ["总得点", "素点"]
    stat_df.loc[round1] = stat_df.loc[round1].round(1)
    round2 = ["平均顺位"]
    stat_df.loc[round2] = stat_df.loc[round2].round(2)
    round4 = ["一位率", "二位率", "三位率", "四位率", "被飞率", "胡牌率", "自摸率", "放铳率",
              "立直率", "立直胡率", "立直铳率", "被炸率", "悬赏牌", "中里率", "一发率"]
    stat_df.loc[round4] = stat_df.loc[round4].round(4)

    stat_df = stat_df[stat_df.loc["总得点"].sort_values(ascending=False).index]
    return stat_df

def big_wins(games: List[Game]) -> pd.DataFrame:
    """跳满及以上大牌统计"""
    columns = ["半庄名称", "场次", "胡牌者", "是否庄家", "是否自摸", "役种", "宝牌", "赤宝牌", "里宝牌", "番数", "打点"]
    big_wins_df = pd.DataFrame(columns=columns)
    for game in games:
        for rnd in game.round_results:
            dealer = list(game.players.values())[int(rnd.round_name[1]) - 1]
            for win in rnd.wins:
                is_dealer = "是" if win.winner == dealer else "否"
                if ((is_dealer == "是" and win.points >= 18000) or (is_dealer == "否" and win.points >= 12000)):
                    big_wins_df.loc[len(big_wins_df) + 1] = [
                        game.name, rnd.round_name, win.winner, is_dealer, "是" if win.is_tsumo else "否",
                        ", ".join(win.yaku), win.dora, win.aka, win.ura, win.fan, win.points
                    ]
    return big_wins_df

def point_flows(games: List[Game], target_players: List[str], other_players: List[str]) -> Dict[str, pd.DataFrame]:
    """统计每对玩家之间放铳和自摸的点数"""
    columns = [
        "总场数", "总局数",
        "荣胡数", "荣胡收点", "平均荣胡收点",
        "放铳数", "放铳失点", "平均放铳失点",
        "自摸数", "自摸收点", "平均自摸收点",
        "被摸数", "被摸失点", "平均被摸失点"
    ]
    flow_dfs = {
        target_p: pd.DataFrame(
            0.0,
            index=[other_p for other_p in other_players if other_p != target_p],
            columns=columns
        )
        for target_p in target_players
    }

    for game in games:
        # 统计总场数和总局数
        players = game.players.values()
        for target_p in players:
            if target_p not in target_players: continue
            for other_p in players:
                if other_p not in other_players: continue
                if target_p == other_p: continue
                flow_dfs[target_p].loc[other_p, "总场数"] += 1
                flow_dfs[target_p].loc[other_p, "总局数"] += len(game.round_results)

        for rnd in game.round_results:
            dealer = list(game.players.values())[int(rnd.round_name[1]) - 1]
            for win in rnd.wins:
                winner = win.winner
                points = win.points

                if not win.is_tsumo:
                    loser = win.loser
                    if winner in target_players and loser in other_players:
                        flow_dfs[winner].loc[loser, "荣胡数"] += 1
                        flow_dfs[winner].loc[loser, "荣胡收点"] += points
                    if winner in other_players and loser in target_players:
                        flow_dfs[loser].loc[winner, "放铳数"] += 1
                        flow_dfs[loser].loc[winner, "放铳失点"] += points
                else:
                    # 手动定义可能有切上满贯时的得点
                    fan, yakuman = parse_fan_input(win.fan)
                    fu = win.fu
                    if winner != dealer:
                        if points == 7900: child_pay, dealer_pay = 2000, 3900
                        elif points == 8000: child_pay, dealer_pay = 2000, 4000
                        else:
                            child_pay, dealer_pay = calculate_points(True, yakuman, fan, fu, game.rule)
                    else:
                        if points == 11700: child_pay, dealer_pay = 3900, 3900
                        elif points == 12000: child_pay, dealer_pay = 4000, 4000
                        else:
                            child_pay, dealer_pay = calculate_points(True, yakuman, fan, fu, game.rule)
                    
                    # 统计自摸收点
                    for p in list(game.players.values()):
                        if p == winner: continue
                        if winner in target_players and p in other_players:
                            flow_dfs[winner].loc[p, "自摸数"] += 1
                        if winner in other_players and p in target_players:
                            flow_dfs[p].loc[winner, "被摸数"] += 1
                        if winner == dealer:
                            if winner in target_players and p in other_players:
                                flow_dfs[winner].loc[p, "自摸收点"] += dealer_pay
                            if winner in other_players and p in target_players:
                                flow_dfs[p].loc[winner, "被摸失点"] += dealer_pay
                        else:
                            if p == dealer:
                                if winner in target_players and p in other_players:
                                    flow_dfs[winner].loc[p, "自摸收点"] += dealer_pay
                                if winner in other_players and p in target_players:
                                    flow_dfs[p].loc[winner, "被摸失点"] += dealer_pay
                            else:
                                if winner in target_players and p in other_players:
                                    flow_dfs[winner].loc[p, "自摸收点"] += child_pay
                                if winner in other_players and p in target_players:
                                    flow_dfs[p].loc[winner, "被摸失点"] += child_pay

    # 计算平均荣胡/自摸点数
    for target_p in target_players:
        flow_dfs[target_p]["平均荣胡收点"] = flow_dfs[target_p]["荣胡收点"] / (flow_dfs[target_p]["荣胡数"] + 1e-15)
        flow_dfs[target_p]["平均放铳失点"] = flow_dfs[target_p]["放铳失点"] / (flow_dfs[target_p]["放铳数"] + 1e-15)
        flow_dfs[target_p]["平均自摸收点"] = flow_dfs[target_p]["自摸收点"] / (flow_dfs[target_p]["自摸数"] + 1e-15)
        flow_dfs[target_p]["平均被摸失点"] = flow_dfs[target_p]["被摸失点"] / (flow_dfs[target_p]["被摸数"] + 1e-15)
        flow_dfs[target_p][columns] = flow_dfs[target_p][columns].round(0)

        # 按照总局数降序排列
        flow_dfs[target_p] = flow_dfs[target_p][flow_dfs[target_p]["总场数"] > 0]
        flow_dfs[target_p] = flow_dfs[target_p].sort_values(by="总局数", ascending=False)

    return flow_dfs

def yakus_ratio(games: List[Game]) -> pd.DataFrame:
    """役种出现频率"""
    yakus_list = list(YAKU.values())
    ratio_df = pd.DataFrame(0.0, index=["总局数", "胡牌数"] + yakus_list, columns=["次数", "局数占比", "胡牌占比"])

    for game in games:
        for rnd in game.round_results:
            ratio_df.at["总局数", "次数"] += 1
            ratio_df.at["胡牌数", "次数"] += len(rnd.wins)
            for win in rnd.wins:
                for yaku in set(win.yaku) & set(yakus_list):
                    ratio_df.at[yaku, "次数"] += 1

    ratio_df["局数占比"] = ratio_df["次数"] / ratio_df.at["总局数", "次数"] * 100
    ratio_df["胡牌占比"] = ratio_df["次数"] / ratio_df.at["胡牌数", "次数"] * 100

    # 清理无法计算的格子
    ratio_df.loc["总局数", ["局数占比", "胡牌占比"]] = float("-inf")
    ratio_df.loc["胡牌数", ["胡牌占比"]] = float("-inf")
    return ratio_df.round(2)

def rare_yaku_stat(games: List[Game]) -> pd.DataFrame:
    """稀有役种胡牌统计"""
    columns = ["半庄名称", "场次", "胡牌者", "是否庄家", "是否自摸", "役种", "宝牌", "赤宝牌", "里宝牌", "番数", "打点"]
    rare_yaku_df = pd.DataFrame(columns=columns)
    for game in games:
        for rnd in game.round_results:
            dealer = list(game.players.values())[int(rnd.round_name[1]) - 1]
            for win in rnd.wins:
                is_dealer = "是" if win.winner == dealer else "否"
                if set(win.yaku) & set(RARE_YAKU):
                    rare_yaku_df.loc[len(rare_yaku_df) + 1] = [
                        game.name, rnd.round_name, win.winner, is_dealer, "是" if win.is_tsumo else "否",
                        ", ".join(win.yaku), win.dora, win.aka, win.ura, win.fan, win.points
                    ]
    return rare_yaku_df