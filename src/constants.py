# src/constants.py

from pathlib import Path

# 文件和目录
DATA_DIR = Path(__file__).resolve().parents[1] / "data"
DATA_DIR.mkdir(exist_ok=True)
NICKNAME_FILE = "nickname_list"

# 统计数据
STATS_DIR = Path(__file__).resolve().parents[1] / "stat"
STATS_DIR.mkdir(exist_ok=True)
STATS_DETAIL = "详细数据.xlsx"
STATS_BIG_WIN = "大牌统计.xlsx"
STATS_FLOW = "玩家间点数移动.xlsx"
STATS_YAKU = "役种频率一览.xlsx"
STATS_RARE_YAKU = "稀有役种统计.xlsx"
STATS_LOC = "玩家顺位走势.html"
STATS_POINTS = "各局点数变化趋势.html"

# 游戏类型
GAME_TYPE_HANCHAN = "半庄"
GAME_TYPE_TONPU = "东风"

# 游戏规则
RULE_M_LEAGUE = "M规"
RULE_MAJSOUL = "雀魂"
RULE_OTHER = "其他"

# 游戏场次
WIND_EAST = "东"
WIND_SOUTH = "南"
WIND_WEST = "西"

# 风位
SEAT_EAST = "东家"
SEAT_SOUTH = "南家"
SEAT_WEST = "西家"
SEAT_NORTH = "北家"
SEATS = [SEAT_EAST, SEAT_SOUTH, SEAT_WEST, SEAT_NORTH]

# 玩家ID映射
PLAYER_IDS = {"1": SEAT_EAST, "2": SEAT_SOUTH, "3": SEAT_WEST, "4": SEAT_NORTH}

# 流局类型
DRAW_TYPE_EXHAUSTIVE = "荒牌流局"
DRAW_TYPE_ABORTIVE = "其他途中流局"

# 役种
YAKU = {
    "lz": "立直",
    "zm": "门前清自摸和",
    "dy": "断幺九",
    "ph": "平和",
    "mf": "门风牌",
    "cf": "场风牌",
    "b": "白",
    "f": "发",
    "z": "中",
    "yf": "一发",
    "ybk": "一杯口",
    "haid": "海底捞月",
    "hed": "河底捞鱼",
    "ls": "岭上开花",
    "qg": "抢杠",
    "ssts": "三色同顺",
    "yq": "一气通贯",
    "qd": "七对子",
    "dd": "对对和",
    "sanak": "三暗刻",
    "xsy": "小三元",
    "hq": "混全带幺九",
    "hlt": "混老头",
    "dbl": "两立直",
    "sstk": "三色同刻",
    "sangz": "三杠子",
    "hys": "混一色",
    "cq": "纯全带幺九",
    "lbk": "二杯口",
    "qys": "清一色",
    "ljmg": "流局满贯",
    "siak": "四暗刻",
    "gs": "国士无双",
    "dsy": "大三元",
    "xsx": "小四喜",
    "zys": "字一色",
    "lys": "绿一色",
    "qlt": "清老头",
    "jl": "九莲宝灯",
    "th": "天和",
    "dh": "地和",
    "sigz": "四杠子",
    "sd": "四暗刻单骑",
    "gsssm": "国士无双十三面",
    "dsx": "大四喜",
    "czjl": "纯正九莲宝灯"
}
YAKU_STR = """
    一番: 断幺九(dy), 门风牌(mf), 场风牌(cf), 白(b), 发(f), 中(z), 海底捞月(haid), 河底捞鱼(hed), 岭上开花(ls), 抢杠(qg)
    一番(门前清限定): 立直(lz), 门前清自摸和(zm), 平和(ph), 一发(yf), 一杯口(ybk)
    两番: 七对子(qd), 对对和(dd), 三暗刻(sanak), 小三元(xsy), 混老头(hlt), 两立直(dbl), 三色同刻(sstk), 三杠子(sangz)
    两番(食下): 三色同顺(ssts), 一气通贯(yq), 混全带幺九(hq)
    三至六番: 混一色(hys), 纯全带幺九(cq), 二杯口(lbk), 清一色(qys), 流局满贯(ljmg)
    役满: 四暗刻(siak), 国士无双(gs), 大三元(dsy), 小四喜(xsx), 字一色(zys), 绿一色(lys), 清老头(qlt), 九莲宝灯(jl), 天和(th), 地和(dh), 四杠子(sigz)
    役满(部分规则计双倍): 四暗刻单骑(sd), 国士无双十三面(gsssm), 大四喜(dsx), 纯正九莲宝灯(czjl)
"""

RARE_YAKU = [
    "海底捞月",
    "河底捞鱼",
    "岭上开花",
    "抢杠",
    "三暗刻",
    "小三元",
    "混全带幺九",
    "混老头",
    "两立直",
    "三色同刻",
    "三杠子",
    "纯全带幺九",
    "二杯口",
    "清一色",
    "四暗刻",
    "国士无双",
    "大三元",
    "小四喜",
    "字一色",
    "绿一色",
    "清老头",
    "九莲宝灯",
    "天和",
    "地和",
    "四杠子",
    "四暗刻单骑",
    "国士无双十三面",
    "大四喜",
    "纯正九莲宝灯",
]