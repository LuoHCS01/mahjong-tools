# src/scoring.py

import math
from typing import Tuple

from src.io_handler import IOHandler
from src.constants import *

def parse_fan_input(fan_str: str) -> Tuple[int, int]:
    """解析番数输入，返回 (番数, 役满倍数)"""
    if fan_str.endswith("bym") or fan_str.endswith("倍役满"):
        yakuman = int(fan_str[:-3])
        return 0, yakuman
    else:
        fan = int(fan_str)
        return fan, 0

def calculate_points(is_tsumo: bool, yakuman: int, fan: int, fu: int, rule: str) -> Tuple[int, int]:
    """计算基础点数 (子家, 庄家)"""
    io = IOHandler(DATA_DIR)

    if yakuman > 0:
        base_points = 8000 * yakuman
        return (base_points, 2 * base_points) if is_tsumo else (4 * base_points, 6 * base_points)

    if fan >= 13: # 累计役满
        if rule == RULE_M_LEAGUE: base_points = 6000
        elif rule == RULE_MAJSOUL: base_points = 8000
        elif rule == RULE_OTHER:
            if io.confirm_action("\n是否计累计役满[是(y)/否(default)]:", 'y'):
                base_points = 8000
            else: base_points = 6000
    elif fan >= 11: # 三倍满
        base_points = 6000
    elif fan >= 8: # 倍满
        base_points = 4000
    elif fan >= 6: # 跳满
        base_points = 3000
    elif fan >= 5: # 满贯
        base_points = 2000
    else: # 4番及以下
        base_points = min(fu * (2 ** (fan + 2)), 2000)
        
        # 切上满贯
        if base_points == 1920: # 4番30符 / 3番60符
            if rule in RULE_M_LEAGUE: base_points = 2000
            elif rule == RULE_OTHER:
                if not io.confirm_action("\n是否计切上满贯[是(default)/否(n)]：", 'n'):
                    base_points = 2000

    if is_tsumo:
        child_payment = math.ceil(base_points / 100) * 100
        dealer_payment = math.ceil(base_points * 2 / 100) * 100
    else:
        child_payment = math.ceil(base_points * 4 / 100) * 100
        dealer_payment = math.ceil(base_points * 6 / 100) * 100
    
    return child_payment, dealer_payment