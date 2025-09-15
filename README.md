# 日本立直麻将对局记录与数据统计

## 概述

本项目实现了一个面向 **日本立直麻将** 的完整对局记录、点数计算与数据统计的命令行式交互系统。该系统能够交互式地记录单局及整场对局数据，自动计算胡牌点数，支持多种规则（M规、雀魂等），并生成丰富的统计报表与趋势图。

## 项目结构

```
├── main.py # 游戏入口
├── run_stats.py # 统计流程入口
└── src/
  ├── constants.py # 游戏常量与配置
  ├── models.py # 核心数据类与序列化接口
  ├── io_handler.py # 文件与终端交互
  ├── scoring.py # 点数计算模块
  ├── round_manager.py # 单局游戏逻辑
  ├── game_manager.py # 完整游戏流程控制
  └── stats/
    ├── collector.py # 对局与玩家数据收集
    ├── analyzer.py # 统计分析模块
    ├── visualizer.py # 图表生成模块
    └── excel_utils.py # Excel 工具函数
├── data/ # 玩家/对局数据存放目录
└── stats/ # 统计数据输出目录
```

## 快速开始

```bash
# 克隆项目
git clone https://github.com/LuoHCS01/mahjong-tools.git
cd mahjong-stats

# 安装依赖
pip install -r requirements.txt

# 启动游戏
python main.py

# 生成统计数据表
python run_stats.py
```