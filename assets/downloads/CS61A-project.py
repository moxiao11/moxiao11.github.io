"""CS 61A Fall 2026: run public tests locally and record results on MoGrade."""
import argparse
from contextlib import ExitStack
import hashlib
import getpass
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parent
SITE = 'https://mograde-hw0.mograde-hw0.workers.dev'
KEY = Path.home() / '.config/mograde/cs61a'
PROJECTS = json.loads(r"""{
  "hog": {
    "id": "cs61a-hog",
    "title": "Hog",
    "code": "P1",
    "directory": "hog",
    "lang": "Python",
    "course": {
      "q0": {
        "title": "熟悉骰子",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q00"
        ],
        "tests": [
          "tests/q00.py::tests.q00.test_dice"
        ]
      },
      "q1": {
        "title": "掷骰子",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q01"
        ],
        "tests": [
          "tests/q01.py::tests.q01.roll_dice_with_test_dice",
          "tests/q01.py::tests.q01.roll_dice"
        ]
      },
      "q2": {
        "title": "零骰规则",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q02"
        ],
        "tests": [
          "tests/q02.py::tests.q02.boar_brawl",
          "tests/q02.py::tests.q02.boar_brawl_examples"
        ]
      },
      "q3": {
        "title": "一个回合",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q03"
        ],
        "tests": [
          "tests/q03.py::tests.q03.take_turn",
          "tests/q03.py::tests.q03.take_turn_examples"
        ]
      },
      "q4": {
        "title": "更新分数",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q04"
        ],
        "tests": [
          "tests/q04.py::tests.q04.sus_fuss",
          "tests/q04.py::tests.q04.sus_fuss_examples"
        ]
      },
      "q5": {
        "title": "模拟对局",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q05"
        ],
        "tests": [
          "tests/q05.py::tests.q05.play",
          "tests/q05.py::tests.q05.play_calls_each_strategy_once_per_turn"
        ]
      },
      "q6": {
        "title": "固定策略",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q06"
        ],
        "tests": [
          "tests/q06.py::tests.q06.always_roll"
        ]
      },
      "q7": {
        "title": "判断固定策略",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q07"
        ],
        "tests": [
          "tests/q07.py::tests.q07.is_always_roll",
          "tests/q07.py::tests.q07.is_always_roll_examples"
        ]
      },
      "q8": {
        "title": "多次取平均",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q08"
        ],
        "tests": [
          "tests/q08.py::tests.q08.make_averaged",
          "tests/q08.py::tests.q08.make_averaged_examples"
        ]
      },
      "q9": {
        "title": "实验比较",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q09"
        ],
        "tests": [
          "tests/q09.py::tests.q09.max_scoring_num_rolls",
          "tests/q09.py::tests.q09.max_scoring_num_rolls_examples"
        ]
      },
      "q10": {
        "title": "零骰策略",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q10"
        ],
        "tests": [
          "tests/q10.py::tests.q10.boar_strategy",
          "tests/q10.py::tests.q10.boar_strategy_examples"
        ]
      },
      "q11": {
        "title": "综合策略",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q11"
        ],
        "tests": [
          "tests/q11.py::tests.q11.sus_strategy",
          "tests/q11.py::tests.q11.sus_strategy_examples"
        ]
      },
      "q12": {
        "title": "自选策略",
        "optional": true,
        "interactive": false,
        "selectors": [
          "q12"
        ],
        "tests": [
          "tests/q12.py::tests.q12.final_strategy"
        ]
      }
    },
    "courseVersion": "cs61a-fa26-hog-course-cfe41411fc68",
    "extra": {
      "q1": {
        "title": "掷骰子",
        "optional": false,
        "tests": [
          "extra_hog.py::test_q1_001",
          "extra_hog.py::test_q1_002",
          "extra_hog.py::test_q1_003",
          "extra_hog.py::test_q1_004",
          "extra_hog.py::test_q1_005",
          "extra_hog.py::test_q1_006",
          "extra_hog.py::test_q1_007",
          "extra_hog.py::test_q1_008",
          "extra_hog.py::test_q1_009",
          "extra_hog.py::test_q1_010",
          "extra_hog.py::test_q1_011",
          "extra_hog.py::test_q1_012",
          "extra_hog.py::test_q1_013",
          "extra_hog.py::test_q1_014",
          "extra_hog.py::test_q1_015",
          "extra_hog.py::test_q1_016",
          "extra_hog.py::test_q1_017",
          "extra_hog.py::test_q1_018",
          "extra_hog.py::test_q1_019",
          "extra_hog.py::test_q1_020",
          "extra_hog.py::test_q1_021",
          "extra_hog.py::test_q1_022",
          "extra_hog.py::test_q1_023",
          "extra_hog.py::test_q1_024",
          "extra_hog.py::test_q1_025",
          "extra_hog.py::test_q1_026",
          "extra_hog.py::test_q1_027",
          "extra_hog.py::test_q1_028",
          "extra_hog.py::test_q1_029",
          "extra_hog.py::test_q1_030",
          "extra_hog.py::test_q1_031",
          "extra_hog.py::test_q1_032",
          "extra_hog.py::test_q1_033",
          "extra_hog.py::test_q1_034",
          "extra_hog.py::test_q1_035",
          "extra_hog.py::test_q1_036",
          "extra_hog.py::test_q1_037"
        ],
        "labels": [
          "耗尽本轮骰子 · [2]",
          "耗尽本轮骰子 · [1]",
          "耗尽本轮骰子 · [2, 3]",
          "耗尽本轮骰子 · [1, 3]",
          "耗尽本轮骰子 · [2, 1]",
          "耗尽本轮骰子 · [2, 3, 4]",
          "耗尽本轮骰子 · [1, 3, 4]",
          "耗尽本轮骰子 · [2, 1, 4]",
          "耗尽本轮骰子 · [2, 3, 1]",
          "耗尽本轮骰子 · [2, 3, 4, 5]",
          "耗尽本轮骰子 · [1, 3, 4, 5]",
          "耗尽本轮骰子 · [2, 3, 1, 5]",
          "耗尽本轮骰子 · [2, 3, 4, 1]",
          "耗尽本轮骰子 · [2, 3, 4, 5, 6]",
          "耗尽本轮骰子 · [1, 3, 4, 5, 6]",
          "耗尽本轮骰子 · [2, 3, 1, 5, 6]",
          "耗尽本轮骰子 · [2, 3, 4, 5, 1]",
          "耗尽本轮骰子 · [2, 3, 4, 5, 6, 2]",
          "耗尽本轮骰子 · [1, 3, 4, 5, 6, 2]",
          "耗尽本轮骰子 · [2, 3, 4, 1, 6, 2]",
          "耗尽本轮骰子 · [2, 3, 4, 5, 6, 1]",
          "耗尽本轮骰子 · [2, 3, 4, 5, 6, 2, 3]",
          "耗尽本轮骰子 · [1, 3, 4, 5, 6, 2, 3]",
          "耗尽本轮骰子 · [2, 3, 4, 1, 6, 2, 3]",
          "耗尽本轮骰子 · [2, 3, 4, 5, 6, 2, 1]",
          "耗尽本轮骰子 · [2, 3, 4, 5, 6, 2, 3, 4]",
          "耗尽本轮骰子 · [1, 3, 4, 5, 6, 2, 3, 4]",
          "耗尽本轮骰子 · [2, 3, 4, 5, 1, 2, 3, 4]",
          "耗尽本轮骰子 · [2, 3, 4, 5, 6, 2, 3, 1]",
          "耗尽本轮骰子 · [2, 3, 4, 5, 6, 2, 3, 4, 5]",
          "耗尽本轮骰子 · [1, 3, 4, 5, 6, 2, 3, 4, 5]",
          "耗尽本轮骰子 · [2, 3, 4, 5, 1, 2, 3, 4, 5]",
          "耗尽本轮骰子 · [2, 3, 4, 5, 6, 2, 3, 4, 1]",
          "耗尽本轮骰子 · [2, 3, 4, 5, 6, 2, 3, 4, 5, 6]",
          "耗尽本轮骰子 · [1, 3, 4, 5, 6, 2, 3, 4, 5, 6]",
          "耗尽本轮骰子 · [2, 3, 4, 5, 6, 1, 3, 4, 5, 6]",
          "耗尽本轮骰子 · [2, 3, 4, 5, 6, 2, 3, 4, 5, 1]"
        ],
        "selectors": []
      },
      "q2": {
        "title": "零骰规则",
        "optional": false,
        "tests": [
          "extra_hog.py::test_q2_001",
          "extra_hog.py::test_q2_002",
          "extra_hog.py::test_q2_003",
          "extra_hog.py::test_q2_004",
          "extra_hog.py::test_q2_005",
          "extra_hog.py::test_q2_006",
          "extra_hog.py::test_q2_007",
          "extra_hog.py::test_q2_008",
          "extra_hog.py::test_q2_009",
          "extra_hog.py::test_q2_010",
          "extra_hog.py::test_q2_011",
          "extra_hog.py::test_q2_012",
          "extra_hog.py::test_q2_013",
          "extra_hog.py::test_q2_014",
          "extra_hog.py::test_q2_015",
          "extra_hog.py::test_q2_016",
          "extra_hog.py::test_q2_017",
          "extra_hog.py::test_q2_018",
          "extra_hog.py::test_q2_019",
          "extra_hog.py::test_q2_020"
        ],
        "labels": [
          "比分 0 对 0",
          "比分 3 对 6",
          "比分 30 对 9",
          "比分 14 对 40",
          "比分 98 对 82",
          "比分 41 对 93",
          "比分 72 对 7",
          "比分 25 对 99",
          "比分 89 对 11",
          "比分 99 对 99",
          "比分 5 对 23",
          "比分 10 对 10",
          "比分 8 对 35",
          "比分 13 对 70",
          "比分 18 对 1",
          "比分 95 对 77",
          "比分 7 对 56",
          "比分 67 对 3",
          "比分 1 对 90",
          "比分 42 对 60"
        ],
        "selectors": []
      },
      "q3": {
        "title": "一个回合",
        "optional": false,
        "tests": [
          "extra_hog.py::test_q3_001",
          "extra_hog.py::test_q3_002",
          "extra_hog.py::test_q3_003",
          "extra_hog.py::test_q3_004",
          "extra_hog.py::test_q3_005",
          "extra_hog.py::test_q3_006",
          "extra_hog.py::test_q3_007",
          "extra_hog.py::test_q3_008",
          "extra_hog.py::test_q3_009",
          "extra_hog.py::test_q3_010",
          "extra_hog.py::test_q3_011",
          "extra_hog.py::test_q3_012",
          "extra_hog.py::test_q3_013",
          "extra_hog.py::test_q3_014",
          "extra_hog.py::test_q3_015",
          "extra_hog.py::test_q3_016",
          "extra_hog.py::test_q3_017",
          "extra_hog.py::test_q3_018",
          "extra_hog.py::test_q3_019",
          "extra_hog.py::test_q3_020"
        ],
        "labels": [
          "零骰与两骰 · 0 对 0",
          "零骰与两骰 · 3 对 6",
          "零骰与两骰 · 30 对 9",
          "零骰与两骰 · 14 对 40",
          "零骰与两骰 · 98 对 82",
          "零骰与两骰 · 41 对 93",
          "零骰与两骰 · 72 对 7",
          "零骰与两骰 · 25 对 99",
          "零骰与两骰 · 89 对 11",
          "零骰与两骰 · 99 对 99",
          "零骰与两骰 · 5 对 23",
          "零骰与两骰 · 10 对 10",
          "零骰与两骰 · 8 对 35",
          "零骰与两骰 · 13 对 70",
          "零骰与两骰 · 18 对 1",
          "零骰与两骰 · 95 对 77",
          "零骰与两骰 · 7 对 56",
          "零骰与两骰 · 67 对 3",
          "零骰与两骰 · 1 对 90",
          "零骰与两骰 · 42 对 60"
        ],
        "selectors": []
      },
      "q4": {
        "title": "更新分数",
        "optional": false,
        "tests": [
          "extra_hog.py::test_q4_001",
          "extra_hog.py::test_q4_002",
          "extra_hog.py::test_q4_003",
          "extra_hog.py::test_q4_004",
          "extra_hog.py::test_q4_005",
          "extra_hog.py::test_q4_006",
          "extra_hog.py::test_q4_007",
          "extra_hog.py::test_q4_008",
          "extra_hog.py::test_q4_009",
          "extra_hog.py::test_q4_010",
          "extra_hog.py::test_q4_011",
          "extra_hog.py::test_q4_012",
          "extra_hog.py::test_q4_013",
          "extra_hog.py::test_q4_014",
          "extra_hog.py::test_q4_015",
          "extra_hog.py::test_q4_016",
          "extra_hog.py::test_q4_017",
          "extra_hog.py::test_q4_018",
          "extra_hog.py::test_q4_019",
          "extra_hog.py::test_q4_020",
          "extra_hog.py::test_q4_021",
          "extra_hog.py::test_q4_022",
          "extra_hog.py::test_q4_023",
          "extra_hog.py::test_q4_024",
          "extra_hog.py::test_q4_025",
          "extra_hog.py::test_q4_026",
          "extra_hog.py::test_q4_027",
          "extra_hog.py::test_q4_028",
          "extra_hog.py::test_q4_029",
          "extra_hog.py::test_q4_030",
          "extra_hog.py::test_q4_031",
          "extra_hog.py::test_q4_032",
          "extra_hog.py::test_q4_033",
          "extra_hog.py::test_q4_034",
          "extra_hog.py::test_q4_035",
          "extra_hog.py::test_q4_036",
          "extra_hog.py::test_q4_037",
          "extra_hog.py::test_q4_038",
          "extra_hog.py::test_q4_039",
          "extra_hog.py::test_q4_040",
          "extra_hog.py::test_q4_041",
          "extra_hog.py::test_q4_042",
          "extra_hog.py::test_q4_043",
          "extra_hog.py::test_q4_044",
          "extra_hog.py::test_q4_045",
          "extra_hog.py::test_q4_046",
          "extra_hog.py::test_q4_047",
          "extra_hog.py::test_q4_048",
          "extra_hog.py::test_q4_049",
          "extra_hog.py::test_q4_050",
          "extra_hog.py::test_q4_051",
          "extra_hog.py::test_q4_052",
          "extra_hog.py::test_q4_053",
          "extra_hog.py::test_q4_054",
          "extra_hog.py::test_q4_055",
          "extra_hog.py::test_q4_056",
          "extra_hog.py::test_q4_057",
          "extra_hog.py::test_q4_058",
          "extra_hog.py::test_q4_059",
          "extra_hog.py::test_q4_060",
          "extra_hog.py::test_q4_061",
          "extra_hog.py::test_q4_062",
          "extra_hog.py::test_q4_063",
          "extra_hog.py::test_q4_064",
          "extra_hog.py::test_q4_065",
          "extra_hog.py::test_q4_066",
          "extra_hog.py::test_q4_067",
          "extra_hog.py::test_q4_068",
          "extra_hog.py::test_q4_069",
          "extra_hog.py::test_q4_070",
          "extra_hog.py::test_q4_071"
        ],
        "labels": [
          "因数个数与更新 · 2",
          "因数个数与更新 · 3",
          "因数个数与更新 · 4",
          "因数个数与更新 · 5",
          "因数个数与更新 · 6",
          "因数个数与更新 · 7",
          "因数个数与更新 · 8",
          "因数个数与更新 · 9",
          "因数个数与更新 · 10",
          "因数个数与更新 · 11",
          "因数个数与更新 · 12",
          "因数个数与更新 · 13",
          "因数个数与更新 · 14",
          "因数个数与更新 · 15",
          "因数个数与更新 · 16",
          "因数个数与更新 · 17",
          "因数个数与更新 · 18",
          "因数个数与更新 · 19",
          "因数个数与更新 · 20",
          "因数个数与更新 · 21",
          "因数个数与更新 · 22",
          "因数个数与更新 · 23",
          "因数个数与更新 · 24",
          "因数个数与更新 · 25",
          "因数个数与更新 · 26",
          "因数个数与更新 · 27",
          "因数个数与更新 · 28",
          "因数个数与更新 · 29",
          "因数个数与更新 · 30",
          "因数个数与更新 · 31",
          "因数个数与更新 · 32",
          "因数个数与更新 · 33",
          "因数个数与更新 · 34",
          "因数个数与更新 · 35",
          "因数个数与更新 · 36",
          "因数个数与更新 · 37",
          "因数个数与更新 · 38",
          "因数个数与更新 · 39",
          "因数个数与更新 · 40",
          "因数个数与更新 · 41",
          "因数个数与更新 · 42",
          "因数个数与更新 · 43",
          "因数个数与更新 · 44",
          "因数个数与更新 · 45",
          "因数个数与更新 · 46",
          "因数个数与更新 · 47",
          "因数个数与更新 · 48",
          "因数个数与更新 · 49",
          "因数个数与更新 · 50",
          "因数个数与更新 · 51",
          "因数个数与更新 · 52",
          "因数个数与更新 · 53",
          "因数个数与更新 · 54",
          "因数个数与更新 · 55",
          "因数个数与更新 · 56",
          "因数个数与更新 · 57",
          "因数个数与更新 · 58",
          "因数个数与更新 · 59",
          "因数个数与更新 · 60",
          "因数个数与更新 · 61",
          "因数个数与更新 · 62",
          "因数个数与更新 · 63",
          "因数个数与更新 · 64",
          "因数个数与更新 · 65",
          "因数个数与更新 · 66",
          "因数个数与更新 · 67",
          "因数个数与更新 · 68",
          "因数个数与更新 · 69",
          "因数个数与更新 · 70",
          "因数个数与更新 · 71",
          "因数个数与更新 · 72"
        ],
        "selectors": []
      },
      "q5": {
        "title": "模拟对局",
        "optional": false,
        "tests": [
          "extra_hog.py::test_q5_001",
          "extra_hog.py::test_q5_002",
          "extra_hog.py::test_q5_003",
          "extra_hog.py::test_q5_004",
          "extra_hog.py::test_q5_005",
          "extra_hog.py::test_q5_006",
          "extra_hog.py::test_q5_007",
          "extra_hog.py::test_q5_008",
          "extra_hog.py::test_q5_009",
          "extra_hog.py::test_q5_010",
          "extra_hog.py::test_q5_011",
          "extra_hog.py::test_q5_012",
          "extra_hog.py::test_q5_013",
          "extra_hog.py::test_q5_014",
          "extra_hog.py::test_q5_015",
          "extra_hog.py::test_q5_016",
          "extra_hog.py::test_q5_017",
          "extra_hog.py::test_q5_018",
          "extra_hog.py::test_q5_019",
          "extra_hog.py::test_q5_020"
        ],
        "labels": [
          "目标 4 · 玩家 0 先达到",
          "目标 4 · 玩家 1 先达到",
          "目标 5 · 玩家 0 先达到",
          "目标 5 · 玩家 1 先达到",
          "目标 6 · 玩家 0 先达到",
          "目标 6 · 玩家 1 先达到",
          "目标 7 · 玩家 0 先达到",
          "目标 7 · 玩家 1 先达到",
          "目标 8 · 玩家 0 先达到",
          "目标 8 · 玩家 1 先达到",
          "目标 9 · 玩家 0 先达到",
          "目标 9 · 玩家 1 先达到",
          "目标 10 · 玩家 0 先达到",
          "目标 10 · 玩家 1 先达到",
          "目标 11 · 玩家 0 先达到",
          "目标 11 · 玩家 1 先达到",
          "目标 12 · 玩家 0 先达到",
          "目标 12 · 玩家 1 先达到",
          "目标 13 · 玩家 0 先达到",
          "目标 13 · 玩家 1 先达到"
        ],
        "selectors": []
      },
      "q6": {
        "title": "固定策略",
        "optional": false,
        "tests": [
          "extra_hog.py::test_q6_001",
          "extra_hog.py::test_q6_002",
          "extra_hog.py::test_q6_003",
          "extra_hog.py::test_q6_004",
          "extra_hog.py::test_q6_005",
          "extra_hog.py::test_q6_006",
          "extra_hog.py::test_q6_007",
          "extra_hog.py::test_q6_008",
          "extra_hog.py::test_q6_009",
          "extra_hog.py::test_q6_010",
          "extra_hog.py::test_q6_011",
          "extra_hog.py::test_q6_012",
          "extra_hog.py::test_q6_013",
          "extra_hog.py::test_q6_014",
          "extra_hog.py::test_q6_015",
          "extra_hog.py::test_q6_016",
          "extra_hog.py::test_q6_017",
          "extra_hog.py::test_q6_018",
          "extra_hog.py::test_q6_019",
          "extra_hog.py::test_q6_020",
          "extra_hog.py::test_q6_021",
          "extra_hog.py::test_q6_022",
          "extra_hog.py::test_q6_023",
          "extra_hog.py::test_q6_024",
          "extra_hog.py::test_q6_025",
          "extra_hog.py::test_q6_026",
          "extra_hog.py::test_q6_027",
          "extra_hog.py::test_q6_028",
          "extra_hog.py::test_q6_029",
          "extra_hog.py::test_q6_030",
          "extra_hog.py::test_q6_031",
          "extra_hog.py::test_q6_032",
          "extra_hog.py::test_q6_033"
        ],
        "labels": [
          "固定 0 枚 · 当前 0 分",
          "固定 0 枚 · 当前 49 分",
          "固定 0 枚 · 当前 99 分",
          "固定 1 枚 · 当前 0 分",
          "固定 1 枚 · 当前 49 分",
          "固定 1 枚 · 当前 99 分",
          "固定 2 枚 · 当前 0 分",
          "固定 2 枚 · 当前 49 分",
          "固定 2 枚 · 当前 99 分",
          "固定 3 枚 · 当前 0 分",
          "固定 3 枚 · 当前 49 分",
          "固定 3 枚 · 当前 99 分",
          "固定 4 枚 · 当前 0 分",
          "固定 4 枚 · 当前 49 分",
          "固定 4 枚 · 当前 99 分",
          "固定 5 枚 · 当前 0 分",
          "固定 5 枚 · 当前 49 分",
          "固定 5 枚 · 当前 99 分",
          "固定 6 枚 · 当前 0 分",
          "固定 6 枚 · 当前 49 分",
          "固定 6 枚 · 当前 99 分",
          "固定 7 枚 · 当前 0 分",
          "固定 7 枚 · 当前 49 分",
          "固定 7 枚 · 当前 99 分",
          "固定 8 枚 · 当前 0 分",
          "固定 8 枚 · 当前 49 分",
          "固定 8 枚 · 当前 99 分",
          "固定 9 枚 · 当前 0 分",
          "固定 9 枚 · 当前 49 分",
          "固定 9 枚 · 当前 99 分",
          "固定 10 枚 · 当前 0 分",
          "固定 10 枚 · 当前 49 分",
          "固定 10 枚 · 当前 99 分"
        ],
        "selectors": []
      },
      "q7": {
        "title": "判断固定策略",
        "optional": false,
        "tests": [
          "extra_hog.py::test_q7_001",
          "extra_hog.py::test_q7_002",
          "extra_hog.py::test_q7_003",
          "extra_hog.py::test_q7_004",
          "extra_hog.py::test_q7_005",
          "extra_hog.py::test_q7_006",
          "extra_hog.py::test_q7_007",
          "extra_hog.py::test_q7_008",
          "extra_hog.py::test_q7_009",
          "extra_hog.py::test_q7_010",
          "extra_hog.py::test_q7_011",
          "extra_hog.py::test_q7_012",
          "extra_hog.py::test_q7_013",
          "extra_hog.py::test_q7_014",
          "extra_hog.py::test_q7_015",
          "extra_hog.py::test_q7_016",
          "extra_hog.py::test_q7_017",
          "extra_hog.py::test_q7_018",
          "extra_hog.py::test_q7_019",
          "extra_hog.py::test_q7_020"
        ],
        "labels": [
          "只有 (0, 3) 改变选择",
          "只有 (3, 3) 改变选择",
          "只有 (0, 4) 改变选择",
          "只有 (4, 4) 改变选择",
          "只有 (0, 5) 改变选择",
          "只有 (5, 5) 改变选择",
          "只有 (0, 6) 改变选择",
          "只有 (6, 6) 改变选择",
          "只有 (0, 7) 改变选择",
          "只有 (7, 7) 改变选择",
          "只有 (0, 8) 改变选择",
          "只有 (8, 8) 改变选择",
          "只有 (0, 9) 改变选择",
          "只有 (9, 9) 改变选择",
          "只有 (0, 10) 改变选择",
          "只有 (10, 10) 改变选择",
          "只有 (0, 11) 改变选择",
          "只有 (11, 11) 改变选择",
          "只有 (0, 12) 改变选择",
          "只有 (12, 12) 改变选择"
        ],
        "selectors": []
      },
      "q8": {
        "title": "多次取平均",
        "optional": false,
        "tests": [
          "extra_hog.py::test_q8_001",
          "extra_hog.py::test_q8_002",
          "extra_hog.py::test_q8_003",
          "extra_hog.py::test_q8_004",
          "extra_hog.py::test_q8_005",
          "extra_hog.py::test_q8_006",
          "extra_hog.py::test_q8_007",
          "extra_hog.py::test_q8_008",
          "extra_hog.py::test_q8_009",
          "extra_hog.py::test_q8_010",
          "extra_hog.py::test_q8_011",
          "extra_hog.py::test_q8_012",
          "extra_hog.py::test_q8_013",
          "extra_hog.py::test_q8_014",
          "extra_hog.py::test_q8_015",
          "extra_hog.py::test_q8_016",
          "extra_hog.py::test_q8_017",
          "extra_hog.py::test_q8_018",
          "extra_hog.py::test_q8_019",
          "extra_hog.py::test_q8_020"
        ],
        "labels": [
          "连续求两次均值 · 每次 1 项",
          "连续求两次均值 · 每次 2 项",
          "连续求两次均值 · 每次 3 项",
          "连续求两次均值 · 每次 4 项",
          "连续求两次均值 · 每次 5 项",
          "连续求两次均值 · 每次 6 项",
          "连续求两次均值 · 每次 7 项",
          "连续求两次均值 · 每次 8 项",
          "连续求两次均值 · 每次 9 项",
          "连续求两次均值 · 每次 10 项",
          "连续求两次均值 · 每次 11 项",
          "连续求两次均值 · 每次 12 项",
          "连续求两次均值 · 每次 13 项",
          "连续求两次均值 · 每次 14 项",
          "连续求两次均值 · 每次 15 项",
          "连续求两次均值 · 每次 16 项",
          "连续求两次均值 · 每次 17 项",
          "连续求两次均值 · 每次 18 项",
          "连续求两次均值 · 每次 19 项",
          "连续求两次均值 · 每次 20 项"
        ],
        "selectors": []
      },
      "q9": {
        "title": "实验比较",
        "optional": false,
        "tests": [
          "extra_hog.py::test_q9_001",
          "extra_hog.py::test_q9_002",
          "extra_hog.py::test_q9_003",
          "extra_hog.py::test_q9_004",
          "extra_hog.py::test_q9_005",
          "extra_hog.py::test_q9_006",
          "extra_hog.py::test_q9_007",
          "extra_hog.py::test_q9_008",
          "extra_hog.py::test_q9_009",
          "extra_hog.py::test_q9_010",
          "extra_hog.py::test_q9_011",
          "extra_hog.py::test_q9_012",
          "extra_hog.py::test_q9_013",
          "extra_hog.py::test_q9_014",
          "extra_hog.py::test_q9_015",
          "extra_hog.py::test_q9_016",
          "extra_hog.py::test_q9_017",
          "extra_hog.py::test_q9_018",
          "extra_hog.py::test_q9_019",
          "extra_hog.py::test_q9_020",
          "extra_hog.py::test_q9_021",
          "extra_hog.py::test_q9_022",
          "extra_hog.py::test_q9_023",
          "extra_hog.py::test_q9_024"
        ],
        "labels": [
          "周期 [1] · 1 次",
          "周期 [1] · 3 次",
          "周期 [1] · 9 次",
          "周期 [2] · 1 次",
          "周期 [2] · 3 次",
          "周期 [2] · 9 次",
          "周期 [5] · 1 次",
          "周期 [5] · 3 次",
          "周期 [5] · 9 次",
          "周期 [1, 4] · 2 次",
          "周期 [1, 4] · 6 次",
          "周期 [1, 4] · 18 次",
          "周期 [2, 1, 6] · 3 次",
          "周期 [2, 1, 6] · 9 次",
          "周期 [2, 1, 6] · 27 次",
          "周期 [6, 5, 1, 4] · 4 次",
          "周期 [6, 5, 1, 4] · 12 次",
          "周期 [6, 5, 1, 4] · 36 次",
          "周期 [1, 1, 4] · 3 次",
          "周期 [1, 1, 4] · 9 次",
          "周期 [1, 1, 4] · 27 次",
          "周期 [3, 4, 5, 6] · 4 次",
          "周期 [3, 4, 5, 6] · 12 次",
          "周期 [3, 4, 5, 6] · 36 次"
        ],
        "selectors": []
      },
      "q10": {
        "title": "零骰策略",
        "optional": false,
        "tests": [
          "extra_hog.py::test_q10_001",
          "extra_hog.py::test_q10_002",
          "extra_hog.py::test_q10_003",
          "extra_hog.py::test_q10_004",
          "extra_hog.py::test_q10_005",
          "extra_hog.py::test_q10_006",
          "extra_hog.py::test_q10_007",
          "extra_hog.py::test_q10_008",
          "extra_hog.py::test_q10_009",
          "extra_hog.py::test_q10_010",
          "extra_hog.py::test_q10_011",
          "extra_hog.py::test_q10_012",
          "extra_hog.py::test_q10_013",
          "extra_hog.py::test_q10_014",
          "extra_hog.py::test_q10_015",
          "extra_hog.py::test_q10_016",
          "extra_hog.py::test_q10_017",
          "extra_hog.py::test_q10_018",
          "extra_hog.py::test_q10_019",
          "extra_hog.py::test_q10_020",
          "extra_hog.py::test_q10_021",
          "extra_hog.py::test_q10_022",
          "extra_hog.py::test_q10_023",
          "extra_hog.py::test_q10_024",
          "extra_hog.py::test_q10_025",
          "extra_hog.py::test_q10_026",
          "extra_hog.py::test_q10_027",
          "extra_hog.py::test_q10_028",
          "extra_hog.py::test_q10_029",
          "extra_hog.py::test_q10_030",
          "extra_hog.py::test_q10_031",
          "extra_hog.py::test_q10_032",
          "extra_hog.py::test_q10_033",
          "extra_hog.py::test_q10_034",
          "extra_hog.py::test_q10_035",
          "extra_hog.py::test_q10_036",
          "extra_hog.py::test_q10_037",
          "extra_hog.py::test_q10_038",
          "extra_hog.py::test_q10_039",
          "extra_hog.py::test_q10_040"
        ],
        "labels": [
          "比分 0 对 0 · 阈值 1",
          "比分 0 对 0 · 阈值 2",
          "比分 3 对 6 · 阈值 9",
          "比分 3 对 6 · 阈值 10",
          "比分 30 对 9 · 阈值 1",
          "比分 30 对 9 · 阈值 2",
          "比分 14 对 40 · 阈值 1",
          "比分 14 对 40 · 阈值 2",
          "比分 98 对 82 · 阈值 1",
          "比分 98 对 82 · 阈值 2",
          "比分 41 对 93 · 阈值 24",
          "比分 41 对 93 · 阈值 25",
          "比分 72 对 7 · 阈值 6",
          "比分 72 对 7 · 阈值 7",
          "比分 25 对 99 · 阈值 12",
          "比分 25 对 99 · 阈值 13",
          "比分 89 对 11 · 阈值 24",
          "比分 89 对 11 · 阈值 25",
          "比分 99 对 99 · 阈值 1",
          "比分 99 对 99 · 阈值 2",
          "比分 5 对 23 · 阈值 9",
          "比分 5 对 23 · 阈值 10",
          "比分 10 对 10 · 阈值 3",
          "比分 10 对 10 · 阈值 4",
          "比分 8 对 35 · 阈值 15",
          "比分 8 对 35 · 阈值 16",
          "比分 13 对 70 · 阈值 12",
          "比分 13 对 70 · 阈值 13",
          "比分 18 对 1 · 阈值 24",
          "比分 18 对 1 · 阈值 25",
          "比分 95 对 77 · 阈值 6",
          "比分 95 对 77 · 阈值 7",
          "比分 7 对 56 · 阈值 6",
          "比分 7 对 56 · 阈值 7",
          "比分 67 对 3 · 阈值 21",
          "比分 67 对 3 · 阈值 22",
          "比分 1 对 90 · 阈值 24",
          "比分 1 对 90 · 阈值 25",
          "比分 42 对 60 · 阈值 12",
          "比分 42 对 60 · 阈值 13"
        ],
        "selectors": []
      },
      "q11": {
        "title": "综合策略",
        "optional": false,
        "tests": [
          "extra_hog.py::test_q11_001",
          "extra_hog.py::test_q11_002",
          "extra_hog.py::test_q11_003",
          "extra_hog.py::test_q11_004",
          "extra_hog.py::test_q11_005",
          "extra_hog.py::test_q11_006",
          "extra_hog.py::test_q11_007",
          "extra_hog.py::test_q11_008",
          "extra_hog.py::test_q11_009",
          "extra_hog.py::test_q11_010",
          "extra_hog.py::test_q11_011",
          "extra_hog.py::test_q11_012",
          "extra_hog.py::test_q11_013",
          "extra_hog.py::test_q11_014",
          "extra_hog.py::test_q11_015",
          "extra_hog.py::test_q11_016",
          "extra_hog.py::test_q11_017",
          "extra_hog.py::test_q11_018",
          "extra_hog.py::test_q11_019",
          "extra_hog.py::test_q11_020",
          "extra_hog.py::test_q11_021",
          "extra_hog.py::test_q11_022",
          "extra_hog.py::test_q11_023",
          "extra_hog.py::test_q11_024",
          "extra_hog.py::test_q11_025",
          "extra_hog.py::test_q11_026",
          "extra_hog.py::test_q11_027",
          "extra_hog.py::test_q11_028",
          "extra_hog.py::test_q11_029",
          "extra_hog.py::test_q11_030",
          "extra_hog.py::test_q11_031",
          "extra_hog.py::test_q11_032",
          "extra_hog.py::test_q11_033",
          "extra_hog.py::test_q11_034",
          "extra_hog.py::test_q11_035",
          "extra_hog.py::test_q11_036",
          "extra_hog.py::test_q11_037",
          "extra_hog.py::test_q11_038",
          "extra_hog.py::test_q11_039",
          "extra_hog.py::test_q11_040"
        ],
        "labels": [
          "比分 0 对 0 · 阈值 1",
          "比分 0 对 0 · 阈值 2",
          "比分 3 对 6 · 阈值 9",
          "比分 3 对 6 · 阈值 10",
          "比分 30 对 9 · 阈值 1",
          "比分 30 对 9 · 阈值 2",
          "比分 14 对 40 · 阈值 3",
          "比分 14 对 40 · 阈值 4",
          "比分 98 对 82 · 阈值 1",
          "比分 98 对 82 · 阈值 2",
          "比分 41 对 93 · 阈值 26",
          "比分 41 对 93 · 阈值 27",
          "比分 72 对 7 · 阈值 6",
          "比分 72 对 7 · 阈值 7",
          "比分 25 对 99 · 阈值 12",
          "比分 25 对 99 · 阈值 13",
          "比分 89 对 11 · 阈值 24",
          "比分 89 对 11 · 阈值 25",
          "比分 99 对 99 · 阈值 1",
          "比分 99 对 99 · 阈值 2",
          "比分 5 对 23 · 阈值 12",
          "比分 5 对 23 · 阈值 13",
          "比分 10 对 10 · 阈值 3",
          "比分 10 对 10 · 阈值 4",
          "比分 8 对 35 · 阈值 15",
          "比分 8 对 35 · 阈值 16",
          "比分 13 对 70 · 阈值 16",
          "比分 13 对 70 · 阈值 17",
          "比分 18 对 1 · 阈值 24",
          "比分 18 对 1 · 阈值 25",
          "比分 95 对 77 · 阈值 6",
          "比分 95 对 77 · 阈值 7",
          "比分 7 对 56 · 阈值 6",
          "比分 7 对 56 · 阈值 7",
          "比分 67 对 3 · 阈值 21",
          "比分 67 对 3 · 阈值 22",
          "比分 1 对 90 · 阈值 28",
          "比分 1 对 90 · 阈值 29",
          "比分 42 对 60 · 阈值 12",
          "比分 42 对 60 · 阈值 13"
        ],
        "selectors": []
      },
      "q12": {
        "title": "自选策略",
        "optional": true,
        "tests": [
          "extra_hog.py::test_q12_001",
          "extra_hog.py::test_q12_002",
          "extra_hog.py::test_q12_003",
          "extra_hog.py::test_q12_004",
          "extra_hog.py::test_q12_005",
          "extra_hog.py::test_q12_006",
          "extra_hog.py::test_q12_007",
          "extra_hog.py::test_q12_008",
          "extra_hog.py::test_q12_009",
          "extra_hog.py::test_q12_010",
          "extra_hog.py::test_q12_011",
          "extra_hog.py::test_q12_012",
          "extra_hog.py::test_q12_013",
          "extra_hog.py::test_q12_014",
          "extra_hog.py::test_q12_015",
          "extra_hog.py::test_q12_016",
          "extra_hog.py::test_q12_017",
          "extra_hog.py::test_q12_018",
          "extra_hog.py::test_q12_019",
          "extra_hog.py::test_q12_020"
        ],
        "labels": [
          "返回值范围 · 比分 0 对 0",
          "返回值范围 · 比分 3 对 6",
          "返回值范围 · 比分 30 对 9",
          "返回值范围 · 比分 14 对 40",
          "返回值范围 · 比分 98 对 82",
          "返回值范围 · 比分 41 对 93",
          "返回值范围 · 比分 72 对 7",
          "返回值范围 · 比分 25 对 99",
          "返回值范围 · 比分 89 对 11",
          "返回值范围 · 比分 99 对 99",
          "返回值范围 · 比分 5 对 23",
          "返回值范围 · 比分 10 对 10",
          "返回值范围 · 比分 8 对 35",
          "返回值范围 · 比分 13 对 70",
          "返回值范围 · 比分 18 对 1",
          "返回值范围 · 比分 95 对 77",
          "返回值范围 · 比分 7 对 56",
          "返回值范围 · 比分 67 对 3",
          "返回值范围 · 比分 1 对 90",
          "返回值范围 · 比分 42 对 60"
        ],
        "selectors": []
      }
    },
    "extraFiles": {
      "extra_hog.py": "dd39b711833fb93df4b9362f2c3c3f5acc388413b4e33d4e0ce0b3bd9078deb1",
      "mograde_cases.py": "b830e26b0c9abb0327a5ed920d2edf8ec5d0700ba9a45de36d4da228f7b03483"
    },
    "extraVersion": "cs61a-fa26-hog-extra-da1bca7d4a33"
  },
  "cats": {
    "id": "cs61a-cats",
    "title": "Cats",
    "code": "P2",
    "directory": "cats",
    "lang": "Python",
    "course": {
      "q1": {
        "title": "选择段落",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q01"
        ],
        "tests": [
          "tests/q01.py::tests.q01.pick",
          "tests/q01.py::tests.q01.pick_examples"
        ]
      },
      "q2": {
        "title": "匹配主题",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q02"
        ],
        "tests": [
          "tests/q02.py::tests.q02.about",
          "tests/q02.py::tests.q02.about_examples"
        ]
      },
      "q3": {
        "title": "准确率",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q03"
        ],
        "tests": [
          "tests/q03.py::tests.q03.accuracy",
          "tests/q03.py::tests.q03.accuracy_examples"
        ]
      },
      "q4": {
        "title": "打字速度",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q04"
        ],
        "tests": [
          "tests/q04.py::tests.q04.wpm",
          "tests/q04.py::tests.q04.wpm_examples"
        ]
      },
      "q5": {
        "title": "自动纠错",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q05"
        ],
        "tests": [
          "tests/q05.py::tests.q05.autocorrect",
          "tests/q05.py::tests.q05.autocorrect_examples"
        ]
      },
      "q6": {
        "title": "替换距离",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q06"
        ],
        "tests": [
          "tests/q06.py::tests.q06.furry_fixes",
          "tests/q06.py::tests.q06.furry_fixes_examples"
        ]
      },
      "q7": {
        "title": "编辑距离",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q07"
        ],
        "tests": [
          "tests/q07.py::tests.q07.minimum_mewtations",
          "tests/q07.py::tests.q07.minimum_mewtations_examples"
        ]
      },
      "q8": {
        "title": "报告进度",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q08"
        ],
        "tests": [
          "tests/q08.py::tests.q08.report_progress",
          "tests/q08.py::tests.q08.report_progress_examples"
        ]
      },
      "q9": {
        "title": "逐词用时",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q09"
        ],
        "tests": [
          "tests/q09.py::tests.q09.time_per_word",
          "tests/q09.py::tests.q09.time_per_word_examples"
        ]
      },
      "q10": {
        "title": "最快输入",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q10"
        ],
        "tests": [
          "tests/q10.py::tests.q10.fastest_words",
          "tests/q10.py::tests.q10.fastest_words_examples"
        ]
      },
      "qec": {
        "title": "缓存距离",
        "optional": true,
        "interactive": true,
        "selectors": [
          "qEC"
        ],
        "tests": [
          "tests/qEC.py::tests.qEC.memo_diff",
          "tests/qEC.py::tests.qEC.memo_diff_examples"
        ]
      }
    },
    "courseVersion": "cs61a-fa26-cats-course-093483a5f3b9",
    "extra": {
      "q1": {
        "title": "选择段落",
        "optional": false,
        "tests": [
          "extra_cats.py::test_q1_001",
          "extra_cats.py::test_q1_002",
          "extra_cats.py::test_q1_003",
          "extra_cats.py::test_q1_004",
          "extra_cats.py::test_q1_005",
          "extra_cats.py::test_q1_006",
          "extra_cats.py::test_q1_007",
          "extra_cats.py::test_q1_008",
          "extra_cats.py::test_q1_009",
          "extra_cats.py::test_q1_010",
          "extra_cats.py::test_q1_011",
          "extra_cats.py::test_q1_012",
          "extra_cats.py::test_q1_013",
          "extra_cats.py::test_q1_014",
          "extra_cats.py::test_q1_015",
          "extra_cats.py::test_q1_016",
          "extra_cats.py::test_q1_017",
          "extra_cats.py::test_q1_018",
          "extra_cats.py::test_q1_019",
          "extra_cats.py::test_q1_020",
          "extra_cats.py::test_q1_021",
          "extra_cats.py::test_q1_022",
          "extra_cats.py::test_q1_023",
          "extra_cats.py::test_q1_024",
          "extra_cats.py::test_q1_025",
          "extra_cats.py::test_q1_026",
          "extra_cats.py::test_q1_027",
          "extra_cats.py::test_q1_028",
          "extra_cats.py::test_q1_029",
          "extra_cats.py::test_q1_030",
          "extra_cats.py::test_q1_031",
          "extra_cats.py::test_q1_032"
        ],
        "labels": [
          "候选 1 段 · 下标 0",
          "候选 1 段 · 下标 1",
          "候选 1 段 · 下标 2",
          "候选 1 段 · 下标 3",
          "候选 2 段 · 下标 0",
          "候选 2 段 · 下标 1",
          "候选 2 段 · 下标 2",
          "候选 2 段 · 下标 3",
          "候选 3 段 · 下标 0",
          "候选 3 段 · 下标 1",
          "候选 3 段 · 下标 2",
          "候选 3 段 · 下标 3",
          "候选 4 段 · 下标 0",
          "候选 4 段 · 下标 1",
          "候选 4 段 · 下标 2",
          "候选 4 段 · 下标 3",
          "候选 5 段 · 下标 0",
          "候选 5 段 · 下标 1",
          "候选 5 段 · 下标 2",
          "候选 5 段 · 下标 3",
          "候选 6 段 · 下标 0",
          "候选 6 段 · 下标 1",
          "候选 6 段 · 下标 2",
          "候选 6 段 · 下标 3",
          "候选 7 段 · 下标 0",
          "候选 7 段 · 下标 1",
          "候选 7 段 · 下标 2",
          "候选 7 段 · 下标 3",
          "候选 8 段 · 下标 0",
          "候选 8 段 · 下标 1",
          "候选 8 段 · 下标 2",
          "候选 8 段 · 下标 3"
        ],
        "selectors": []
      },
      "q2": {
        "title": "匹配主题",
        "optional": false,
        "tests": [
          "extra_cats.py::test_q2_001",
          "extra_cats.py::test_q2_002",
          "extra_cats.py::test_q2_003",
          "extra_cats.py::test_q2_004",
          "extra_cats.py::test_q2_005",
          "extra_cats.py::test_q2_006",
          "extra_cats.py::test_q2_007",
          "extra_cats.py::test_q2_008",
          "extra_cats.py::test_q2_009",
          "extra_cats.py::test_q2_010",
          "extra_cats.py::test_q2_011",
          "extra_cats.py::test_q2_012",
          "extra_cats.py::test_q2_013",
          "extra_cats.py::test_q2_014",
          "extra_cats.py::test_q2_015",
          "extra_cats.py::test_q2_016",
          "extra_cats.py::test_q2_017",
          "extra_cats.py::test_q2_018",
          "extra_cats.py::test_q2_019",
          "extra_cats.py::test_q2_020",
          "extra_cats.py::test_q2_021",
          "extra_cats.py::test_q2_022",
          "extra_cats.py::test_q2_023",
          "extra_cats.py::test_q2_024",
          "extra_cats.py::test_q2_025"
        ],
        "labels": [
          "完整单词 owl · A OWL!",
          "完整单词 owl · (OWL), yes",
          "完整单词 owl · OWLs",
          "完整单词 owl · myOWL",
          "完整单词 owl · OWLs, ocean!",
          "完整单词 sun · A SUN!",
          "完整单词 sun · (SUN), yes",
          "完整单词 sun · SUNs",
          "完整单词 sun · mySUN",
          "完整单词 sun · SUNs, ocean!",
          "完整单词 green · A GREEN!",
          "完整单词 green · (GREEN), yes",
          "完整单词 green · GREENs",
          "完整单词 green · myGREEN",
          "完整单词 green · GREENs, ocean!",
          "完整单词 red · A RED!",
          "完整单词 red · (RED), yes",
          "完整单词 red · REDs",
          "完整单词 red · myRED",
          "完整单词 red · REDs, ocean!",
          "完整单词 tree · A TREE!",
          "完整单词 tree · (TREE), yes",
          "完整单词 tree · TREEs",
          "完整单词 tree · myTREE",
          "完整单词 tree · TREEs, ocean!"
        ],
        "selectors": []
      },
      "q3": {
        "title": "准确率",
        "optional": false,
        "tests": [
          "extra_cats.py::test_q3_001",
          "extra_cats.py::test_q3_002",
          "extra_cats.py::test_q3_003",
          "extra_cats.py::test_q3_004",
          "extra_cats.py::test_q3_005",
          "extra_cats.py::test_q3_006",
          "extra_cats.py::test_q3_007",
          "extra_cats.py::test_q3_008",
          "extra_cats.py::test_q3_009",
          "extra_cats.py::test_q3_010",
          "extra_cats.py::test_q3_011",
          "extra_cats.py::test_q3_012",
          "extra_cats.py::test_q3_013",
          "extra_cats.py::test_q3_014",
          "extra_cats.py::test_q3_015",
          "extra_cats.py::test_q3_016",
          "extra_cats.py::test_q3_017",
          "extra_cats.py::test_q3_018",
          "extra_cats.py::test_q3_019",
          "extra_cats.py::test_q3_020",
          "extra_cats.py::test_q3_021",
          "extra_cats.py::test_q3_022",
          "extra_cats.py::test_q3_023",
          "extra_cats.py::test_q3_024",
          "extra_cats.py::test_q3_025",
          "extra_cats.py::test_q3_026",
          "extra_cats.py::test_q3_027",
          "extra_cats.py::test_q3_028",
          "extra_cats.py::test_q3_029",
          "extra_cats.py::test_q3_030"
        ],
        "labels": [
          "逐词对齐 · '' 和 ''",
          "逐词对齐 · '' 和 'A'",
          "逐词对齐 · '' 和 'a'",
          "逐词对齐 · '' 和 'A b'",
          "逐词对齐 · '' 和 'a b c'",
          "逐词对齐 · 'A' 和 ''",
          "逐词对齐 · 'A' 和 'A'",
          "逐词对齐 · 'A' 和 'a'",
          "逐词对齐 · 'A' 和 'A b'",
          "逐词对齐 · 'A' 和 'a b c'",
          "逐词对齐 · 'a' 和 ''",
          "逐词对齐 · 'a' 和 'A'",
          "逐词对齐 · 'a' 和 'a'",
          "逐词对齐 · 'a' 和 'A b'",
          "逐词对齐 · 'a' 和 'a b c'",
          "逐词对齐 · 'A b' 和 ''",
          "逐词对齐 · 'A b' 和 'A'",
          "逐词对齐 · 'A b' 和 'a'",
          "逐词对齐 · 'A b' 和 'A b'",
          "逐词对齐 · 'A b' 和 'a b c'",
          "逐词对齐 · ' A  b ' 和 ''",
          "逐词对齐 · ' A  b ' 和 'A'",
          "逐词对齐 · ' A  b ' 和 'a'",
          "逐词对齐 · ' A  b ' 和 'A b'",
          "逐词对齐 · ' A  b ' 和 'a b c'",
          "逐词对齐 · 'a b! c' 和 ''",
          "逐词对齐 · 'a b! c' 和 'A'",
          "逐词对齐 · 'a b! c' 和 'a'",
          "逐词对齐 · 'a b! c' 和 'A b'",
          "逐词对齐 · 'a b! c' 和 'a b c'"
        ],
        "selectors": []
      },
      "q4": {
        "title": "打字速度",
        "optional": false,
        "tests": [
          "extra_cats.py::test_q4_001",
          "extra_cats.py::test_q4_002",
          "extra_cats.py::test_q4_003",
          "extra_cats.py::test_q4_004",
          "extra_cats.py::test_q4_005",
          "extra_cats.py::test_q4_006",
          "extra_cats.py::test_q4_007",
          "extra_cats.py::test_q4_008",
          "extra_cats.py::test_q4_009",
          "extra_cats.py::test_q4_010",
          "extra_cats.py::test_q4_011",
          "extra_cats.py::test_q4_012",
          "extra_cats.py::test_q4_013",
          "extra_cats.py::test_q4_014",
          "extra_cats.py::test_q4_015",
          "extra_cats.py::test_q4_016",
          "extra_cats.py::test_q4_017",
          "extra_cats.py::test_q4_018",
          "extra_cats.py::test_q4_019",
          "extra_cats.py::test_q4_020",
          "extra_cats.py::test_q4_021",
          "extra_cats.py::test_q4_022",
          "extra_cats.py::test_q4_023",
          "extra_cats.py::test_q4_024",
          "extra_cats.py::test_q4_025"
        ],
        "labels": [
          "计入空格 · '' · 0.5 秒",
          "计入空格 · '' · 1 秒",
          "计入空格 · '' · 12 秒",
          "计入空格 · '' · 30 秒",
          "计入空格 · '' · 60 秒",
          "计入空格 · 'a' · 0.5 秒",
          "计入空格 · 'a' · 1 秒",
          "计入空格 · 'a' · 12 秒",
          "计入空格 · 'a' · 30 秒",
          "计入空格 · 'a' · 60 秒",
          "计入空格 · 'Hello!' · 0.5 秒",
          "计入空格 · 'Hello!' · 1 秒",
          "计入空格 · 'Hello!' · 12 秒",
          "计入空格 · 'Hello!' · 30 秒",
          "计入空格 · 'Hello!' · 60 秒",
          "计入空格 · 'a b c' · 0.5 秒",
          "计入空格 · 'a b c' · 1 秒",
          "计入空格 · 'a b c' · 12 秒",
          "计入空格 · 'a b c' · 30 秒",
          "计入空格 · 'a b c' · 60 秒",
          "计入空格 · '  a  ' · 0.5 秒",
          "计入空格 · '  a  ' · 1 秒",
          "计入空格 · '  a  ' · 12 秒",
          "计入空格 · '  a  ' · 30 秒",
          "计入空格 · '  a  ' · 60 秒"
        ],
        "selectors": []
      },
      "q5": {
        "title": "自动纠错",
        "optional": false,
        "tests": [
          "extra_cats.py::test_q5_001",
          "extra_cats.py::test_q5_002",
          "extra_cats.py::test_q5_003",
          "extra_cats.py::test_q5_004",
          "extra_cats.py::test_q5_005",
          "extra_cats.py::test_q5_006",
          "extra_cats.py::test_q5_007",
          "extra_cats.py::test_q5_008",
          "extra_cats.py::test_q5_009",
          "extra_cats.py::test_q5_010",
          "extra_cats.py::test_q5_011",
          "extra_cats.py::test_q5_012",
          "extra_cats.py::test_q5_013",
          "extra_cats.py::test_q5_014",
          "extra_cats.py::test_q5_015",
          "extra_cats.py::test_q5_016",
          "extra_cats.py::test_q5_017",
          "extra_cats.py::test_q5_018",
          "extra_cats.py::test_q5_019",
          "extra_cats.py::test_q5_020",
          "extra_cats.py::test_q5_021",
          "extra_cats.py::test_q5_022",
          "extra_cats.py::test_q5_023",
          "extra_cats.py::test_q5_024"
        ],
        "labels": [
          "阈值与并列 · hat · 上限 0",
          "阈值与并列 · hat · 上限 1",
          "阈值与并列 · hat · 上限 2",
          "阈值与并列 · hat · 上限 3",
          "阈值与并列 · mat · 上限 0",
          "阈值与并列 · mat · 上限 1",
          "阈值与并列 · mat · 上限 2",
          "阈值与并列 · mat · 上限 3",
          "阈值与并列 · cat · 上限 0",
          "阈值与并列 · cat · 上限 1",
          "阈值与并列 · cat · 上限 2",
          "阈值与并列 · cat · 上限 3",
          "阈值与并列 · dots · 上限 0",
          "阈值与并列 · dots · 上限 1",
          "阈值与并列 · dots · 上限 2",
          "阈值与并列 · dots · 上限 3",
          "阈值与并列 · zebra · 上限 0",
          "阈值与并列 · zebra · 上限 1",
          "阈值与并列 · zebra · 上限 2",
          "阈值与并列 · zebra · 上限 3",
          "阈值与并列 · boat · 上限 0",
          "阈值与并列 · boat · 上限 1",
          "阈值与并列 · boat · 上限 2",
          "阈值与并列 · boat · 上限 3"
        ],
        "selectors": []
      },
      "q6": {
        "title": "替换距离",
        "optional": false,
        "tests": [
          "extra_cats.py::test_q6_001",
          "extra_cats.py::test_q6_002",
          "extra_cats.py::test_q6_003",
          "extra_cats.py::test_q6_004",
          "extra_cats.py::test_q6_005",
          "extra_cats.py::test_q6_006",
          "extra_cats.py::test_q6_007",
          "extra_cats.py::test_q6_008",
          "extra_cats.py::test_q6_009",
          "extra_cats.py::test_q6_010",
          "extra_cats.py::test_q6_011",
          "extra_cats.py::test_q6_012",
          "extra_cats.py::test_q6_013",
          "extra_cats.py::test_q6_014",
          "extra_cats.py::test_q6_015",
          "extra_cats.py::test_q6_016",
          "extra_cats.py::test_q6_017",
          "extra_cats.py::test_q6_018",
          "extra_cats.py::test_q6_019",
          "extra_cats.py::test_q6_020",
          "extra_cats.py::test_q6_021",
          "extra_cats.py::test_q6_022",
          "extra_cats.py::test_q6_023",
          "extra_cats.py::test_q6_024",
          "extra_cats.py::test_q6_025",
          "extra_cats.py::test_q6_026",
          "extra_cats.py::test_q6_027",
          "extra_cats.py::test_q6_028",
          "extra_cats.py::test_q6_029",
          "extra_cats.py::test_q6_030",
          "extra_cats.py::test_q6_031",
          "extra_cats.py::test_q6_032",
          "extra_cats.py::test_q6_033",
          "extra_cats.py::test_q6_034",
          "extra_cats.py::test_q6_035",
          "extra_cats.py::test_q6_036",
          "extra_cats.py::test_q6_037",
          "extra_cats.py::test_q6_038",
          "extra_cats.py::test_q6_039",
          "extra_cats.py::test_q6_040",
          "extra_cats.py::test_q6_041",
          "extra_cats.py::test_q6_042",
          "extra_cats.py::test_q6_043",
          "extra_cats.py::test_q6_044",
          "extra_cats.py::test_q6_045",
          "extra_cats.py::test_q6_046",
          "extra_cats.py::test_q6_047",
          "extra_cats.py::test_q6_048",
          "extra_cats.py::test_q6_049",
          "extra_cats.py::test_q6_050",
          "extra_cats.py::test_q6_051",
          "extra_cats.py::test_q6_052"
        ],
        "labels": [
          "'' → '' · 上限 0",
          "'' → '' · 上限 1",
          "'' → '' · 上限 2",
          "'' → '' · 上限 4",
          "'a' → '' · 上限 0",
          "'a' → '' · 上限 1",
          "'a' → '' · 上限 2",
          "'a' → '' · 上限 4",
          "'' → 'abc' · 上限 0",
          "'' → 'abc' · 上限 1",
          "'' → 'abc' · 上限 2",
          "'' → 'abc' · 上限 4",
          "'bird' → 'bird' · 上限 0",
          "'bird' → 'bird' · 上限 1",
          "'bird' → 'bird' · 上限 2",
          "'bird' → 'bird' · 上限 4",
          "'cat' → 'bat' · 上限 0",
          "'cat' → 'bat' · 上限 1",
          "'cat' → 'bat' · 上限 2",
          "'cat' → 'bat' · 上限 4",
          "'kit' → 'kitten' · 上限 0",
          "'kit' → 'kitten' · 上限 1",
          "'kit' → 'kitten' · 上限 2",
          "'kit' → 'kitten' · 上限 4",
          "'cars' → 'car' · 上限 0",
          "'cars' → 'car' · 上限 1",
          "'cars' → 'car' · 上限 2",
          "'cars' → 'car' · 上限 4",
          "'cat' → 'scat' · 上限 0",
          "'cat' → 'scat' · 上限 1",
          "'cat' → 'scat' · 上限 2",
          "'cat' → 'scat' · 上限 4",
          "'ab' → 'ba' · 上限 0",
          "'ab' → 'ba' · 上限 1",
          "'ab' → 'ba' · 上限 2",
          "'ab' → 'ba' · 上限 4",
          "'sand' → 'and' · 上限 0",
          "'sand' → 'and' · 上限 1",
          "'sand' → 'and' · 上限 2",
          "'sand' → 'and' · 上限 4",
          "'abc' → 'bcd' · 上限 0",
          "'abc' → 'bcd' · 上限 1",
          "'abc' → 'bcd' · 上限 2",
          "'abc' → 'bcd' · 上限 4",
          "'toe' → 'tea' · 上限 0",
          "'toe' → 'tea' · 上限 1",
          "'toe' → 'tea' · 上限 2",
          "'toe' → 'tea' · 上限 4",
          "'book' → 'back' · 上限 0",
          "'book' → 'back' · 上限 1",
          "'book' → 'back' · 上限 2",
          "'book' → 'back' · 上限 4"
        ],
        "selectors": []
      },
      "q7": {
        "title": "编辑距离",
        "optional": false,
        "tests": [
          "extra_cats.py::test_q7_001",
          "extra_cats.py::test_q7_002",
          "extra_cats.py::test_q7_003",
          "extra_cats.py::test_q7_004",
          "extra_cats.py::test_q7_005",
          "extra_cats.py::test_q7_006",
          "extra_cats.py::test_q7_007",
          "extra_cats.py::test_q7_008",
          "extra_cats.py::test_q7_009",
          "extra_cats.py::test_q7_010",
          "extra_cats.py::test_q7_011",
          "extra_cats.py::test_q7_012",
          "extra_cats.py::test_q7_013",
          "extra_cats.py::test_q7_014",
          "extra_cats.py::test_q7_015",
          "extra_cats.py::test_q7_016",
          "extra_cats.py::test_q7_017",
          "extra_cats.py::test_q7_018",
          "extra_cats.py::test_q7_019",
          "extra_cats.py::test_q7_020",
          "extra_cats.py::test_q7_021",
          "extra_cats.py::test_q7_022",
          "extra_cats.py::test_q7_023",
          "extra_cats.py::test_q7_024",
          "extra_cats.py::test_q7_025",
          "extra_cats.py::test_q7_026",
          "extra_cats.py::test_q7_027",
          "extra_cats.py::test_q7_028",
          "extra_cats.py::test_q7_029",
          "extra_cats.py::test_q7_030",
          "extra_cats.py::test_q7_031",
          "extra_cats.py::test_q7_032",
          "extra_cats.py::test_q7_033",
          "extra_cats.py::test_q7_034",
          "extra_cats.py::test_q7_035",
          "extra_cats.py::test_q7_036",
          "extra_cats.py::test_q7_037",
          "extra_cats.py::test_q7_038",
          "extra_cats.py::test_q7_039",
          "extra_cats.py::test_q7_040",
          "extra_cats.py::test_q7_041",
          "extra_cats.py::test_q7_042",
          "extra_cats.py::test_q7_043",
          "extra_cats.py::test_q7_044",
          "extra_cats.py::test_q7_045",
          "extra_cats.py::test_q7_046",
          "extra_cats.py::test_q7_047",
          "extra_cats.py::test_q7_048",
          "extra_cats.py::test_q7_049",
          "extra_cats.py::test_q7_050",
          "extra_cats.py::test_q7_051",
          "extra_cats.py::test_q7_052"
        ],
        "labels": [
          "'' → '' · 上限 0",
          "'' → '' · 上限 1",
          "'' → '' · 上限 2",
          "'' → '' · 上限 4",
          "'a' → '' · 上限 0",
          "'a' → '' · 上限 1",
          "'a' → '' · 上限 2",
          "'a' → '' · 上限 4",
          "'' → 'abc' · 上限 0",
          "'' → 'abc' · 上限 1",
          "'' → 'abc' · 上限 2",
          "'' → 'abc' · 上限 4",
          "'bird' → 'bird' · 上限 0",
          "'bird' → 'bird' · 上限 1",
          "'bird' → 'bird' · 上限 2",
          "'bird' → 'bird' · 上限 4",
          "'cat' → 'bat' · 上限 0",
          "'cat' → 'bat' · 上限 1",
          "'cat' → 'bat' · 上限 2",
          "'cat' → 'bat' · 上限 4",
          "'kit' → 'kitten' · 上限 0",
          "'kit' → 'kitten' · 上限 1",
          "'kit' → 'kitten' · 上限 2",
          "'kit' → 'kitten' · 上限 4",
          "'cars' → 'car' · 上限 0",
          "'cars' → 'car' · 上限 1",
          "'cars' → 'car' · 上限 2",
          "'cars' → 'car' · 上限 4",
          "'cat' → 'scat' · 上限 0",
          "'cat' → 'scat' · 上限 1",
          "'cat' → 'scat' · 上限 2",
          "'cat' → 'scat' · 上限 4",
          "'ab' → 'ba' · 上限 0",
          "'ab' → 'ba' · 上限 1",
          "'ab' → 'ba' · 上限 2",
          "'ab' → 'ba' · 上限 4",
          "'sand' → 'and' · 上限 0",
          "'sand' → 'and' · 上限 1",
          "'sand' → 'and' · 上限 2",
          "'sand' → 'and' · 上限 4",
          "'abc' → 'bcd' · 上限 0",
          "'abc' → 'bcd' · 上限 1",
          "'abc' → 'bcd' · 上限 2",
          "'abc' → 'bcd' · 上限 4",
          "'toe' → 'tea' · 上限 0",
          "'toe' → 'tea' · 上限 1",
          "'toe' → 'tea' · 上限 2",
          "'toe' → 'tea' · 上限 4",
          "'book' → 'back' · 上限 0",
          "'book' → 'back' · 上限 1",
          "'book' → 'back' · 上限 2",
          "'book' → 'back' · 上限 4"
        ],
        "selectors": []
      },
      "q8": {
        "title": "报告进度",
        "optional": false,
        "tests": [
          "extra_cats.py::test_q8_001",
          "extra_cats.py::test_q8_002",
          "extra_cats.py::test_q8_003",
          "extra_cats.py::test_q8_004",
          "extra_cats.py::test_q8_005",
          "extra_cats.py::test_q8_006",
          "extra_cats.py::test_q8_007",
          "extra_cats.py::test_q8_008",
          "extra_cats.py::test_q8_009",
          "extra_cats.py::test_q8_010",
          "extra_cats.py::test_q8_011",
          "extra_cats.py::test_q8_012",
          "extra_cats.py::test_q8_013",
          "extra_cats.py::test_q8_014",
          "extra_cats.py::test_q8_015",
          "extra_cats.py::test_q8_016",
          "extra_cats.py::test_q8_017",
          "extra_cats.py::test_q8_018",
          "extra_cats.py::test_q8_019",
          "extra_cats.py::test_q8_020",
          "extra_cats.py::test_q8_021",
          "extra_cats.py::test_q8_022",
          "extra_cats.py::test_q8_023",
          "extra_cats.py::test_q8_024",
          "extra_cats.py::test_q8_025",
          "extra_cats.py::test_q8_026",
          "extra_cats.py::test_q8_027",
          "extra_cats.py::test_q8_028",
          "extra_cats.py::test_q8_029",
          "extra_cats.py::test_q8_030",
          "extra_cats.py::test_q8_031",
          "extra_cats.py::test_q8_032",
          "extra_cats.py::test_q8_033",
          "extra_cats.py::test_q8_034",
          "extra_cats.py::test_q8_035"
        ],
        "labels": [
          "正确前缀 0/1 · 上报一次",
          "正确前缀 1/1 · 上报一次",
          "正确前缀 0/2 · 上报一次",
          "正确前缀 1/2 · 上报一次",
          "正确前缀 2/2 · 上报一次",
          "正确前缀 0/3 · 上报一次",
          "正确前缀 1/3 · 上报一次",
          "正确前缀 2/3 · 上报一次",
          "正确前缀 3/3 · 上报一次",
          "正确前缀 0/4 · 上报一次",
          "正确前缀 1/4 · 上报一次",
          "正确前缀 2/4 · 上报一次",
          "正确前缀 3/4 · 上报一次",
          "正确前缀 4/4 · 上报一次",
          "正确前缀 0/5 · 上报一次",
          "正确前缀 1/5 · 上报一次",
          "正确前缀 2/5 · 上报一次",
          "正确前缀 3/5 · 上报一次",
          "正确前缀 4/5 · 上报一次",
          "正确前缀 5/5 · 上报一次",
          "正确前缀 0/6 · 上报一次",
          "正确前缀 1/6 · 上报一次",
          "正确前缀 2/6 · 上报一次",
          "正确前缀 3/6 · 上报一次",
          "正确前缀 4/6 · 上报一次",
          "正确前缀 5/6 · 上报一次",
          "正确前缀 6/6 · 上报一次",
          "正确前缀 0/7 · 上报一次",
          "正确前缀 1/7 · 上报一次",
          "正确前缀 2/7 · 上报一次",
          "正确前缀 3/7 · 上报一次",
          "正确前缀 4/7 · 上报一次",
          "正确前缀 5/7 · 上报一次",
          "正确前缀 6/7 · 上报一次",
          "正确前缀 7/7 · 上报一次"
        ],
        "selectors": []
      },
      "q9": {
        "title": "逐词用时",
        "optional": false,
        "tests": [
          "extra_cats.py::test_q9_001",
          "extra_cats.py::test_q9_002",
          "extra_cats.py::test_q9_003",
          "extra_cats.py::test_q9_004",
          "extra_cats.py::test_q9_005",
          "extra_cats.py::test_q9_006",
          "extra_cats.py::test_q9_007",
          "extra_cats.py::test_q9_008",
          "extra_cats.py::test_q9_009",
          "extra_cats.py::test_q9_010",
          "extra_cats.py::test_q9_011",
          "extra_cats.py::test_q9_012",
          "extra_cats.py::test_q9_013",
          "extra_cats.py::test_q9_014",
          "extra_cats.py::test_q9_015",
          "extra_cats.py::test_q9_016",
          "extra_cats.py::test_q9_017",
          "extra_cats.py::test_q9_018",
          "extra_cats.py::test_q9_019",
          "extra_cats.py::test_q9_020",
          "extra_cats.py::test_q9_021",
          "extra_cats.py::test_q9_022",
          "extra_cats.py::test_q9_023",
          "extra_cats.py::test_q9_024",
          "extra_cats.py::test_q9_025",
          "extra_cats.py::test_q9_026",
          "extra_cats.py::test_q9_027",
          "extra_cats.py::test_q9_028"
        ],
        "labels": [
          "1 位玩家 · 1 个单词",
          "2 位玩家 · 1 个单词",
          "3 位玩家 · 1 个单词",
          "4 位玩家 · 1 个单词",
          "1 位玩家 · 2 个单词",
          "2 位玩家 · 2 个单词",
          "3 位玩家 · 2 个单词",
          "4 位玩家 · 2 个单词",
          "1 位玩家 · 3 个单词",
          "2 位玩家 · 3 个单词",
          "3 位玩家 · 3 个单词",
          "4 位玩家 · 3 个单词",
          "1 位玩家 · 4 个单词",
          "2 位玩家 · 4 个单词",
          "3 位玩家 · 4 个单词",
          "4 位玩家 · 4 个单词",
          "1 位玩家 · 5 个单词",
          "2 位玩家 · 5 个单词",
          "3 位玩家 · 5 个单词",
          "4 位玩家 · 5 个单词",
          "1 位玩家 · 6 个单词",
          "2 位玩家 · 6 个单词",
          "3 位玩家 · 6 个单词",
          "4 位玩家 · 6 个单词",
          "1 位玩家 · 7 个单词",
          "2 位玩家 · 7 个单词",
          "3 位玩家 · 7 个单词",
          "4 位玩家 · 7 个单词"
        ],
        "selectors": []
      },
      "q10": {
        "title": "最快输入",
        "optional": false,
        "tests": [
          "extra_cats.py::test_q10_001",
          "extra_cats.py::test_q10_002",
          "extra_cats.py::test_q10_003",
          "extra_cats.py::test_q10_004",
          "extra_cats.py::test_q10_005",
          "extra_cats.py::test_q10_006",
          "extra_cats.py::test_q10_007",
          "extra_cats.py::test_q10_008",
          "extra_cats.py::test_q10_009",
          "extra_cats.py::test_q10_010",
          "extra_cats.py::test_q10_011",
          "extra_cats.py::test_q10_012",
          "extra_cats.py::test_q10_013",
          "extra_cats.py::test_q10_014",
          "extra_cats.py::test_q10_015",
          "extra_cats.py::test_q10_016",
          "extra_cats.py::test_q10_017",
          "extra_cats.py::test_q10_018",
          "extra_cats.py::test_q10_019",
          "extra_cats.py::test_q10_020",
          "extra_cats.py::test_q10_021",
          "extra_cats.py::test_q10_022",
          "extra_cats.py::test_q10_023",
          "extra_cats.py::test_q10_024",
          "extra_cats.py::test_q10_025",
          "extra_cats.py::test_q10_026",
          "extra_cats.py::test_q10_027",
          "extra_cats.py::test_q10_028"
        ],
        "labels": [
          "1 位玩家 · 1 个单词",
          "2 位玩家 · 1 个单词",
          "3 位玩家 · 1 个单词",
          "4 位玩家 · 1 个单词",
          "1 位玩家 · 2 个单词",
          "2 位玩家 · 2 个单词",
          "3 位玩家 · 2 个单词",
          "4 位玩家 · 2 个单词",
          "1 位玩家 · 3 个单词",
          "2 位玩家 · 3 个单词",
          "3 位玩家 · 3 个单词",
          "4 位玩家 · 3 个单词",
          "1 位玩家 · 4 个单词",
          "2 位玩家 · 4 个单词",
          "3 位玩家 · 4 个单词",
          "4 位玩家 · 4 个单词",
          "1 位玩家 · 5 个单词",
          "2 位玩家 · 5 个单词",
          "3 位玩家 · 5 个单词",
          "4 位玩家 · 5 个单词",
          "1 位玩家 · 6 个单词",
          "2 位玩家 · 6 个单词",
          "3 位玩家 · 6 个单词",
          "4 位玩家 · 6 个单词",
          "1 位玩家 · 7 个单词",
          "2 位玩家 · 7 个单词",
          "3 位玩家 · 7 个单词",
          "4 位玩家 · 7 个单词"
        ],
        "selectors": []
      },
      "qec": {
        "title": "缓存距离",
        "optional": true,
        "tests": [
          "extra_cats.py::test_qec_001",
          "extra_cats.py::test_qec_002",
          "extra_cats.py::test_qec_003",
          "extra_cats.py::test_qec_004",
          "extra_cats.py::test_qec_005",
          "extra_cats.py::test_qec_006",
          "extra_cats.py::test_qec_007",
          "extra_cats.py::test_qec_008",
          "extra_cats.py::test_qec_009",
          "extra_cats.py::test_qec_010",
          "extra_cats.py::test_qec_011",
          "extra_cats.py::test_qec_012",
          "extra_cats.py::test_qec_013",
          "extra_cats.py::test_qec_014",
          "extra_cats.py::test_qec_015",
          "extra_cats.py::test_qec_016",
          "extra_cats.py::test_qec_017",
          "extra_cats.py::test_qec_018",
          "extra_cats.py::test_qec_019",
          "extra_cats.py::test_qec_020",
          "extra_cats.py::test_qec_021"
        ],
        "labels": [
          "缓存复用与更新 · 长度 1 · 上限 1",
          "缓存复用与更新 · 长度 1 · 上限 2",
          "缓存复用与更新 · 长度 1 · 上限 4",
          "缓存复用与更新 · 长度 2 · 上限 1",
          "缓存复用与更新 · 长度 2 · 上限 2",
          "缓存复用与更新 · 长度 2 · 上限 4",
          "缓存复用与更新 · 长度 3 · 上限 1",
          "缓存复用与更新 · 长度 3 · 上限 2",
          "缓存复用与更新 · 长度 3 · 上限 4",
          "缓存复用与更新 · 长度 4 · 上限 1",
          "缓存复用与更新 · 长度 4 · 上限 2",
          "缓存复用与更新 · 长度 4 · 上限 4",
          "缓存复用与更新 · 长度 5 · 上限 1",
          "缓存复用与更新 · 长度 5 · 上限 2",
          "缓存复用与更新 · 长度 5 · 上限 4",
          "缓存复用与更新 · 长度 6 · 上限 1",
          "缓存复用与更新 · 长度 6 · 上限 2",
          "缓存复用与更新 · 长度 6 · 上限 4",
          "缓存复用与更新 · 长度 7 · 上限 1",
          "缓存复用与更新 · 长度 7 · 上限 2",
          "缓存复用与更新 · 长度 7 · 上限 4"
        ],
        "selectors": []
      }
    },
    "extraFiles": {
      "extra_cats.py": "a3cec516bd87a9e54ce85eee733120a8a27eb433bac44904cdbaeae8b0fc0d49",
      "mograde_cases.py": "b830e26b0c9abb0327a5ed920d2edf8ec5d0700ba9a45de36d4da228f7b03483"
    },
    "extraVersion": "cs61a-fa26-cats-extra-2c590af9bd8c"
  },
  "ants": {
    "id": "cs61a-ants",
    "title": "Ants",
    "code": "P3",
    "directory": "ants",
    "lang": "Python",
    "course": {
      "q1": {
        "title": "资源与消耗",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q01"
        ],
        "tests": [
          "tests/q01.py::tests.q01.problem_01_check",
          "tests/q01.py::tests.q01.problem_01"
        ]
      },
      "q2": {
        "title": "连接位置",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q02"
        ],
        "tests": [
          "tests/q02.py::tests.q02.problem_02_check",
          "tests/q02.py::tests.q02.problem_02"
        ]
      },
      "q3": {
        "title": "搜索目标",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q03"
        ],
        "tests": [
          "tests/q03.py::tests.q03.problem_03_check",
          "tests/q03.py::tests.q03.problem_03"
        ]
      },
      "q4": {
        "title": "射程",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q04"
        ],
        "tests": [
          "tests/q04.py::tests.q04.problem_04_check",
          "tests/q04.py::tests.q04.problem_04"
        ]
      },
      "q5": {
        "title": "火蚁",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q05"
        ],
        "tests": [
          "tests/q05.py::tests.q05.problem_05_check",
          "tests/q05.py::tests.q05.problem_05"
        ]
      },
      "q6": {
        "title": "墙蚁",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q06"
        ],
        "tests": [
          "tests/q06.py::tests.q06.problem_06"
        ]
      },
      "q7": {
        "title": "饥饿蚁",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q07"
        ],
        "tests": [
          "tests/q07.py::tests.q07.problem_07_check",
          "tests/q07.py::tests.q07.problem_07"
        ]
      },
      "q8a": {
        "title": "容器",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q08a"
        ],
        "tests": [
          "tests/q08a.py::tests.q08a.problem_08a_check",
          "tests/q08a.py::tests.q08a.problem_08a"
        ]
      },
      "q8b": {
        "title": "放置规则",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q08b"
        ],
        "tests": [
          "tests/q08b.py::tests.q08b.problem_08b"
        ]
      },
      "q8c": {
        "title": "保护蚁",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q08c"
        ],
        "tests": [
          "tests/q08c.py::tests.q08c.problem_08c_check",
          "tests/q08c.py::tests.q08c.problem_08c"
        ]
      },
      "q9": {
        "title": "坦克蚁",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q09"
        ],
        "tests": [
          "tests/q09.py::tests.q09.problem_09_check",
          "tests/q09.py::tests.q09.problem_09"
        ]
      },
      "q10": {
        "title": "水域",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q10"
        ],
        "tests": [
          "tests/q10.py::tests.q10.problem_10_check",
          "tests/q10.py::tests.q10.problem_10"
        ]
      },
      "q11": {
        "title": "潜水蚁",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q11"
        ],
        "tests": [
          "tests/q11.py::tests.q11.problem_11_check",
          "tests/q11.py::tests.q11.problem_11"
        ]
      },
      "q12": {
        "title": "蚁后",
        "optional": false,
        "interactive": true,
        "selectors": [
          "q12"
        ],
        "tests": [
          "tests/q12.py::tests.q12.problem_12_check",
          "tests/q12.py::tests.q12.problem_12"
        ]
      },
      "qec1": {
        "title": "减速",
        "optional": true,
        "interactive": true,
        "selectors": [
          "qEC1"
        ],
        "tests": [
          "tests/qEC1.py::tests.qEC1.problem_ec1_check",
          "tests/qEC1.py::tests.qEC1.problem_ec1"
        ]
      },
      "qec2": {
        "title": "惊吓",
        "optional": true,
        "interactive": true,
        "selectors": [
          "qEC2"
        ],
        "tests": [
          "tests/qEC2.py::tests.qEC2.problem_ec2_check",
          "tests/qEC2.py::tests.qEC2.problem_ec2"
        ]
      },
      "qec3": {
        "title": "忍者",
        "optional": true,
        "interactive": true,
        "selectors": [
          "qEC3"
        ],
        "tests": [
          "tests/qEC3.py::tests.qEC3.problem_ec3_check",
          "tests/qEC3.py::tests.qEC3.problem_ec3"
        ]
      },
      "qec4": {
        "title": "激光",
        "optional": true,
        "interactive": false,
        "selectors": [
          "qEC4"
        ],
        "tests": [
          "tests/qEC4.py::tests.qEC4.problem_ec4"
        ]
      }
    },
    "courseVersion": "cs61a-fa26-ants-course-21f9ba4fb6f8",
    "extra": {
      "q1": {
        "title": "资源与消耗",
        "optional": false,
        "tests": [
          "extra_ants.py::test_q1_001",
          "extra_ants.py::test_q1_002",
          "extra_ants.py::test_q1_003",
          "extra_ants.py::test_q1_004",
          "extra_ants.py::test_q1_005",
          "extra_ants.py::test_q1_006",
          "extra_ants.py::test_q1_007",
          "extra_ants.py::test_q1_008",
          "extra_ants.py::test_q1_009",
          "extra_ants.py::test_q1_010"
        ],
        "labels": [
          "采集 1 轮 · 起始食物 2",
          "采集 2 轮 · 起始食物 4",
          "采集 3 轮 · 起始食物 6",
          "采集 4 轮 · 起始食物 8",
          "采集 5 轮 · 起始食物 10",
          "采集 6 轮 · 起始食物 12",
          "采集 7 轮 · 起始食物 14",
          "采集 8 轮 · 起始食物 16",
          "采集 9 轮 · 起始食物 18",
          "采集 10 轮 · 起始食物 20"
        ],
        "selectors": []
      },
      "q2": {
        "title": "连接位置",
        "optional": false,
        "tests": [
          "extra_ants.py::test_q2_001",
          "extra_ants.py::test_q2_002",
          "extra_ants.py::test_q2_003",
          "extra_ants.py::test_q2_004",
          "extra_ants.py::test_q2_005",
          "extra_ants.py::test_q2_006",
          "extra_ants.py::test_q2_007",
          "extra_ants.py::test_q2_008",
          "extra_ants.py::test_q2_009",
          "extra_ants.py::test_q2_010"
        ],
        "labels": [
          "双向连接 · 长度 1",
          "双向连接 · 长度 2",
          "双向连接 · 长度 3",
          "双向连接 · 长度 4",
          "双向连接 · 长度 5",
          "双向连接 · 长度 6",
          "双向连接 · 长度 7",
          "双向连接 · 长度 8",
          "双向连接 · 长度 9",
          "双向连接 · 长度 10"
        ],
        "selectors": []
      },
      "q3": {
        "title": "搜索目标",
        "optional": false,
        "tests": [
          "extra_ants.py::test_q3_001",
          "extra_ants.py::test_q3_002",
          "extra_ants.py::test_q3_003",
          "extra_ants.py::test_q3_004",
          "extra_ants.py::test_q3_005",
          "extra_ants.py::test_q3_006",
          "extra_ants.py::test_q3_007",
          "extra_ants.py::test_q3_008",
          "extra_ants.py::test_q3_009",
          "extra_ants.py::test_q3_010"
        ],
        "labels": [
          "目标距离 0 · 排除蜂巢",
          "目标距离 1 · 排除蜂巢",
          "目标距离 2 · 排除蜂巢",
          "目标距离 3 · 排除蜂巢",
          "目标距离 4 · 排除蜂巢",
          "目标距离 5 · 排除蜂巢",
          "目标距离 6 · 排除蜂巢",
          "目标距离 7 · 排除蜂巢",
          "目标距离 8 · 排除蜂巢",
          "目标距离 9 · 排除蜂巢"
        ],
        "selectors": []
      },
      "q4": {
        "title": "射程",
        "optional": false,
        "tests": [
          "extra_ants.py::test_q4_001",
          "extra_ants.py::test_q4_002",
          "extra_ants.py::test_q4_003",
          "extra_ants.py::test_q4_004",
          "extra_ants.py::test_q4_005",
          "extra_ants.py::test_q4_006",
          "extra_ants.py::test_q4_007",
          "extra_ants.py::test_q4_008",
          "extra_ants.py::test_q4_009",
          "extra_ants.py::test_q4_010",
          "extra_ants.py::test_q4_011",
          "extra_ants.py::test_q4_012",
          "extra_ants.py::test_q4_013",
          "extra_ants.py::test_q4_014",
          "extra_ants.py::test_q4_015",
          "extra_ants.py::test_q4_016",
          "extra_ants.py::test_q4_017",
          "extra_ants.py::test_q4_018",
          "extra_ants.py::test_q4_019",
          "extra_ants.py::test_q4_020"
        ],
        "labels": [
          "ShortThrower · 距离 0",
          "LongThrower · 距离 0",
          "ShortThrower · 距离 1",
          "LongThrower · 距离 1",
          "ShortThrower · 距离 2",
          "LongThrower · 距离 2",
          "ShortThrower · 距离 3",
          "LongThrower · 距离 3",
          "ShortThrower · 距离 4",
          "LongThrower · 距离 4",
          "ShortThrower · 距离 5",
          "LongThrower · 距离 5",
          "ShortThrower · 距离 6",
          "LongThrower · 距离 6",
          "ShortThrower · 距离 7",
          "LongThrower · 距离 7",
          "ShortThrower · 距离 8",
          "LongThrower · 距离 8",
          "ShortThrower · 距离 9",
          "LongThrower · 距离 9"
        ],
        "selectors": []
      },
      "q5": {
        "title": "火蚁",
        "optional": false,
        "tests": [
          "extra_ants.py::test_q5_001",
          "extra_ants.py::test_q5_002",
          "extra_ants.py::test_q5_003",
          "extra_ants.py::test_q5_004",
          "extra_ants.py::test_q5_005",
          "extra_ants.py::test_q5_006",
          "extra_ants.py::test_q5_007",
          "extra_ants.py::test_q5_008",
          "extra_ants.py::test_q5_009",
          "extra_ants.py::test_q5_010",
          "extra_ants.py::test_q5_011",
          "extra_ants.py::test_q5_012",
          "extra_ants.py::test_q5_013",
          "extra_ants.py::test_q5_014",
          "extra_ants.py::test_q5_015",
          "extra_ants.py::test_q5_016",
          "extra_ants.py::test_q5_017",
          "extra_ants.py::test_q5_018",
          "extra_ants.py::test_q5_019",
          "extra_ants.py::test_q5_020",
          "extra_ants.py::test_q5_021",
          "extra_ants.py::test_q5_022",
          "extra_ants.py::test_q5_023",
          "extra_ants.py::test_q5_024",
          "extra_ants.py::test_q5_025",
          "extra_ants.py::test_q5_026",
          "extra_ants.py::test_q5_027",
          "extra_ants.py::test_q5_028",
          "extra_ants.py::test_q5_029",
          "extra_ants.py::test_q5_030"
        ],
        "labels": [
          "同处 2 只蜜蜂 · 受到 1 点伤害",
          "同处 2 只蜜蜂 · 受到 2 点伤害",
          "同处 2 只蜜蜂 · 受到 3 点伤害",
          "同处 3 只蜜蜂 · 受到 1 点伤害",
          "同处 3 只蜜蜂 · 受到 2 点伤害",
          "同处 3 只蜜蜂 · 受到 3 点伤害",
          "同处 4 只蜜蜂 · 受到 1 点伤害",
          "同处 4 只蜜蜂 · 受到 2 点伤害",
          "同处 4 只蜜蜂 · 受到 3 点伤害",
          "同处 5 只蜜蜂 · 受到 1 点伤害",
          "同处 5 只蜜蜂 · 受到 2 点伤害",
          "同处 5 只蜜蜂 · 受到 3 点伤害",
          "同处 6 只蜜蜂 · 受到 1 点伤害",
          "同处 6 只蜜蜂 · 受到 2 点伤害",
          "同处 6 只蜜蜂 · 受到 3 点伤害",
          "同处 7 只蜜蜂 · 受到 1 点伤害",
          "同处 7 只蜜蜂 · 受到 2 点伤害",
          "同处 7 只蜜蜂 · 受到 3 点伤害",
          "同处 8 只蜜蜂 · 受到 1 点伤害",
          "同处 8 只蜜蜂 · 受到 2 点伤害",
          "同处 8 只蜜蜂 · 受到 3 点伤害",
          "同处 9 只蜜蜂 · 受到 1 点伤害",
          "同处 9 只蜜蜂 · 受到 2 点伤害",
          "同处 9 只蜜蜂 · 受到 3 点伤害",
          "同处 10 只蜜蜂 · 受到 1 点伤害",
          "同处 10 只蜜蜂 · 受到 2 点伤害",
          "同处 10 只蜜蜂 · 受到 3 点伤害",
          "同处 11 只蜜蜂 · 受到 1 点伤害",
          "同处 11 只蜜蜂 · 受到 2 点伤害",
          "同处 11 只蜜蜂 · 受到 3 点伤害"
        ],
        "selectors": []
      },
      "q6": {
        "title": "墙蚁",
        "optional": false,
        "tests": [
          "extra_ants.py::test_q6_001",
          "extra_ants.py::test_q6_002",
          "extra_ants.py::test_q6_003",
          "extra_ants.py::test_q6_004"
        ],
        "labels": [
          "承受 1 次攻击",
          "承受 2 次攻击",
          "承受 3 次攻击",
          "承受 4 次攻击"
        ],
        "selectors": []
      },
      "q7": {
        "title": "饥饿蚁",
        "optional": false,
        "tests": [
          "extra_ants.py::test_q7_001",
          "extra_ants.py::test_q7_002",
          "extra_ants.py::test_q7_003",
          "extra_ants.py::test_q7_004",
          "extra_ants.py::test_q7_005",
          "extra_ants.py::test_q7_006",
          "extra_ants.py::test_q7_007",
          "extra_ants.py::test_q7_008",
          "extra_ants.py::test_q7_009",
          "extra_ants.py::test_q7_010",
          "extra_ants.py::test_q7_011",
          "extra_ants.py::test_q7_012",
          "extra_ants.py::test_q7_013",
          "extra_ants.py::test_q7_014",
          "extra_ants.py::test_q7_015",
          "extra_ants.py::test_q7_016",
          "extra_ants.py::test_q7_017",
          "extra_ants.py::test_q7_018",
          "extra_ants.py::test_q7_019",
          "extra_ants.py::test_q7_020",
          "extra_ants.py::test_q7_021",
          "extra_ants.py::test_q7_022",
          "extra_ants.py::test_q7_023",
          "extra_ants.py::test_q7_024",
          "extra_ants.py::test_q7_025",
          "extra_ants.py::test_q7_026",
          "extra_ants.py::test_q7_027",
          "extra_ants.py::test_q7_028",
          "extra_ants.py::test_q7_029",
          "extra_ants.py::test_q7_030"
        ],
        "labels": [
          "生命值 1 · 冷却 1 轮",
          "生命值 1 · 冷却 3 轮",
          "生命值 1 · 冷却 4 轮",
          "生命值 2 · 冷却 1 轮",
          "生命值 2 · 冷却 3 轮",
          "生命值 2 · 冷却 4 轮",
          "生命值 3 · 冷却 1 轮",
          "生命值 3 · 冷却 3 轮",
          "生命值 3 · 冷却 4 轮",
          "生命值 4 · 冷却 1 轮",
          "生命值 4 · 冷却 3 轮",
          "生命值 4 · 冷却 4 轮",
          "生命值 5 · 冷却 1 轮",
          "生命值 5 · 冷却 3 轮",
          "生命值 5 · 冷却 4 轮",
          "生命值 6 · 冷却 1 轮",
          "生命值 6 · 冷却 3 轮",
          "生命值 6 · 冷却 4 轮",
          "生命值 7 · 冷却 1 轮",
          "生命值 7 · 冷却 3 轮",
          "生命值 7 · 冷却 4 轮",
          "生命值 8 · 冷却 1 轮",
          "生命值 8 · 冷却 3 轮",
          "生命值 8 · 冷却 4 轮",
          "生命值 9 · 冷却 1 轮",
          "生命值 9 · 冷却 3 轮",
          "生命值 9 · 冷却 4 轮",
          "生命值 10 · 冷却 1 轮",
          "生命值 10 · 冷却 3 轮",
          "生命值 10 · 冷却 4 轮"
        ],
        "selectors": []
      },
      "q8a": {
        "title": "容器",
        "optional": false,
        "tests": [
          "extra_ants.py::test_q8a_001",
          "extra_ants.py::test_q8a_002",
          "extra_ants.py::test_q8a_003",
          "extra_ants.py::test_q8a_004",
          "extra_ants.py::test_q8a_005",
          "extra_ants.py::test_q8a_006",
          "extra_ants.py::test_q8a_007",
          "extra_ants.py::test_q8a_008",
          "extra_ants.py::test_q8a_009",
          "extra_ants.py::test_q8a_010",
          "extra_ants.py::test_q8a_011",
          "extra_ants.py::test_q8a_012",
          "extra_ants.py::test_q8a_013",
          "extra_ants.py::test_q8a_014",
          "extra_ants.py::test_q8a_015"
        ],
        "labels": [
          "容器容量 · HarvesterAnt · 生命值 1",
          "容器容量 · HarvesterAnt · 生命值 2",
          "容器容量 · HarvesterAnt · 生命值 4",
          "容器容量 · ThrowerAnt · 生命值 1",
          "容器容量 · ThrowerAnt · 生命值 2",
          "容器容量 · ThrowerAnt · 生命值 4",
          "容器容量 · LongThrower · 生命值 1",
          "容器容量 · LongThrower · 生命值 2",
          "容器容量 · LongThrower · 生命值 4",
          "容器容量 · ShortThrower · 生命值 1",
          "容器容量 · ShortThrower · 生命值 2",
          "容器容量 · ShortThrower · 生命值 4",
          "容器容量 · FireAnt · 生命值 1",
          "容器容量 · FireAnt · 生命值 2",
          "容器容量 · FireAnt · 生命值 4"
        ],
        "selectors": []
      },
      "q8b": {
        "title": "放置规则",
        "optional": false,
        "tests": [
          "extra_ants.py::test_q8b_001",
          "extra_ants.py::test_q8b_002",
          "extra_ants.py::test_q8b_003",
          "extra_ants.py::test_q8b_004",
          "extra_ants.py::test_q8b_005",
          "extra_ants.py::test_q8b_006",
          "extra_ants.py::test_q8b_007",
          "extra_ants.py::test_q8b_008",
          "extra_ants.py::test_q8b_009",
          "extra_ants.py::test_q8b_010"
        ],
        "labels": [
          "HarvesterAnt · 容器先放",
          "HarvesterAnt · 容器后放",
          "ThrowerAnt · 容器先放",
          "ThrowerAnt · 容器后放",
          "LongThrower · 容器先放",
          "LongThrower · 容器后放",
          "ShortThrower · 容器先放",
          "ShortThrower · 容器后放",
          "FireAnt · 容器先放",
          "FireAnt · 容器后放"
        ],
        "selectors": []
      },
      "q8c": {
        "title": "保护蚁",
        "optional": false,
        "tests": [
          "extra_ants.py::test_q8c_001",
          "extra_ants.py::test_q8c_002",
          "extra_ants.py::test_q8c_003",
          "extra_ants.py::test_q8c_004",
          "extra_ants.py::test_q8c_005",
          "extra_ants.py::test_q8c_006",
          "extra_ants.py::test_q8c_007",
          "extra_ants.py::test_q8c_008",
          "extra_ants.py::test_q8c_009",
          "extra_ants.py::test_q8c_010"
        ],
        "labels": [
          "代为行动与移除 · 食物 1",
          "代为行动与移除 · 食物 2",
          "代为行动与移除 · 食物 3",
          "代为行动与移除 · 食物 4",
          "代为行动与移除 · 食物 5",
          "代为行动与移除 · 食物 6",
          "代为行动与移除 · 食物 7",
          "代为行动与移除 · 食物 8",
          "代为行动与移除 · 食物 9",
          "代为行动与移除 · 食物 10"
        ],
        "selectors": []
      },
      "q9": {
        "title": "坦克蚁",
        "optional": false,
        "tests": [
          "extra_ants.py::test_q9_001",
          "extra_ants.py::test_q9_002",
          "extra_ants.py::test_q9_003",
          "extra_ants.py::test_q9_004",
          "extra_ants.py::test_q9_005",
          "extra_ants.py::test_q9_006",
          "extra_ants.py::test_q9_007",
          "extra_ants.py::test_q9_008",
          "extra_ants.py::test_q9_009",
          "extra_ants.py::test_q9_010"
        ],
        "labels": [
          "群体伤害 · 清除 1 只",
          "群体伤害 · 清除 2 只",
          "群体伤害 · 清除 3 只",
          "群体伤害 · 清除 4 只",
          "群体伤害 · 清除 5 只",
          "群体伤害 · 清除 6 只",
          "群体伤害 · 清除 7 只",
          "群体伤害 · 清除 8 只",
          "群体伤害 · 清除 9 只",
          "群体伤害 · 清除 10 只"
        ],
        "selectors": []
      },
      "q10": {
        "title": "水域",
        "optional": false,
        "tests": [
          "extra_ants.py::test_q10_001",
          "extra_ants.py::test_q10_002",
          "extra_ants.py::test_q10_003",
          "extra_ants.py::test_q10_004"
        ],
        "labels": [
          "落水与移除 · HarvesterAnt",
          "落水与移除 · ThrowerAnt",
          "落水与移除 · LongThrower",
          "落水与移除 · ShortThrower"
        ],
        "selectors": []
      },
      "q11": {
        "title": "潜水蚁",
        "optional": false,
        "tests": [
          "extra_ants.py::test_q11_001",
          "extra_ants.py::test_q11_002",
          "extra_ants.py::test_q11_003",
          "extra_ants.py::test_q11_004",
          "extra_ants.py::test_q11_005",
          "extra_ants.py::test_q11_006",
          "extra_ants.py::test_q11_007",
          "extra_ants.py::test_q11_008",
          "extra_ants.py::test_q11_009",
          "extra_ants.py::test_q11_010"
        ],
        "labels": [
          "水中投掷 · 距离 0",
          "水中投掷 · 距离 1",
          "水中投掷 · 距离 2",
          "水中投掷 · 距离 3",
          "水中投掷 · 距离 4",
          "水中投掷 · 距离 5",
          "水中投掷 · 距离 6",
          "水中投掷 · 距离 7",
          "水中投掷 · 距离 8",
          "水中投掷 · 距离 9"
        ],
        "selectors": []
      },
      "q12": {
        "title": "蚁后",
        "optional": false,
        "tests": [
          "extra_ants.py::test_q12_001",
          "extra_ants.py::test_q12_002",
          "extra_ants.py::test_q12_003",
          "extra_ants.py::test_q12_004",
          "extra_ants.py::test_q12_005",
          "extra_ants.py::test_q12_006",
          "extra_ants.py::test_q12_007",
          "extra_ants.py::test_q12_008",
          "extra_ants.py::test_q12_009",
          "extra_ants.py::test_q12_010"
        ],
        "labels": [
          "只加成一次 · 距离 1",
          "只加成一次 · 距离 2",
          "只加成一次 · 距离 3",
          "只加成一次 · 距离 4",
          "只加成一次 · 距离 5",
          "只加成一次 · 距离 6",
          "只加成一次 · 距离 7",
          "只加成一次 · 距离 8",
          "只加成一次 · 距离 9",
          "只加成一次 · 距离 10"
        ],
        "selectors": []
      },
      "qec1": {
        "title": "减速",
        "optional": true,
        "tests": [
          "extra_ants.py::test_qec1_001",
          "extra_ants.py::test_qec1_002",
          "extra_ants.py::test_qec1_003",
          "extra_ants.py::test_qec1_004"
        ],
        "labels": [
          "从第 1 轮开始减速",
          "从第 2 轮开始减速",
          "从第 3 轮开始减速",
          "从第 4 轮开始减速"
        ],
        "selectors": []
      },
      "qec2": {
        "title": "惊吓",
        "optional": true,
        "tests": [
          "extra_ants.py::test_qec2_001",
          "extra_ants.py::test_qec2_002",
          "extra_ants.py::test_qec2_003",
          "extra_ants.py::test_qec2_004"
        ],
        "labels": [
          "后退两次再前进 · 起点 1",
          "后退两次再前进 · 起点 2",
          "后退两次再前进 · 起点 3",
          "后退两次再前进 · 起点 4"
        ],
        "selectors": []
      },
      "qec3": {
        "title": "忍者",
        "optional": true,
        "tests": [
          "extra_ants.py::test_qec3_001",
          "extra_ants.py::test_qec3_002",
          "extra_ants.py::test_qec3_003",
          "extra_ants.py::test_qec3_004",
          "extra_ants.py::test_qec3_005",
          "extra_ants.py::test_qec3_006",
          "extra_ants.py::test_qec3_007",
          "extra_ants.py::test_qec3_008",
          "extra_ants.py::test_qec3_009",
          "extra_ants.py::test_qec3_010"
        ],
        "labels": [
          "伤害与通行 · 1 只蜜蜂",
          "伤害与通行 · 2 只蜜蜂",
          "伤害与通行 · 3 只蜜蜂",
          "伤害与通行 · 4 只蜜蜂",
          "伤害与通行 · 5 只蜜蜂",
          "伤害与通行 · 6 只蜜蜂",
          "伤害与通行 · 7 只蜜蜂",
          "伤害与通行 · 8 只蜜蜂",
          "伤害与通行 · 9 只蜜蜂",
          "伤害与通行 · 10 只蜜蜂"
        ],
        "selectors": []
      },
      "qec4": {
        "title": "激光",
        "optional": true,
        "tests": [
          "extra_ants.py::test_qec4_001",
          "extra_ants.py::test_qec4_002",
          "extra_ants.py::test_qec4_003",
          "extra_ants.py::test_qec4_004",
          "extra_ants.py::test_qec4_005",
          "extra_ants.py::test_qec4_006",
          "extra_ants.py::test_qec4_007",
          "extra_ants.py::test_qec4_008",
          "extra_ants.py::test_qec4_009",
          "extra_ants.py::test_qec4_010",
          "extra_ants.py::test_qec4_011",
          "extra_ants.py::test_qec4_012",
          "extra_ants.py::test_qec4_013",
          "extra_ants.py::test_qec4_014",
          "extra_ants.py::test_qec4_015",
          "extra_ants.py::test_qec4_016",
          "extra_ants.py::test_qec4_017",
          "extra_ants.py::test_qec4_018",
          "extra_ants.py::test_qec4_019",
          "extra_ants.py::test_qec4_020",
          "extra_ants.py::test_qec4_021",
          "extra_ants.py::test_qec4_022",
          "extra_ants.py::test_qec4_023",
          "extra_ants.py::test_qec4_024",
          "extra_ants.py::test_qec4_025",
          "extra_ants.py::test_qec4_026",
          "extra_ants.py::test_qec4_027",
          "extra_ants.py::test_qec4_028",
          "extra_ants.py::test_qec4_029",
          "extra_ants.py::test_qec4_030",
          "extra_ants.py::test_qec4_031",
          "extra_ants.py::test_qec4_032",
          "extra_ants.py::test_qec4_033",
          "extra_ants.py::test_qec4_034",
          "extra_ants.py::test_qec4_035",
          "extra_ants.py::test_qec4_036",
          "extra_ants.py::test_qec4_037",
          "extra_ants.py::test_qec4_038",
          "extra_ants.py::test_qec4_039",
          "extra_ants.py::test_qec4_040",
          "extra_ants.py::test_qec4_041",
          "extra_ants.py::test_qec4_042",
          "extra_ants.py::test_qec4_043",
          "extra_ants.py::test_qec4_044",
          "extra_ants.py::test_qec4_045",
          "extra_ants.py::test_qec4_046",
          "extra_ants.py::test_qec4_047",
          "extra_ants.py::test_qec4_048",
          "extra_ants.py::test_qec4_049",
          "extra_ants.py::test_qec4_050"
        ],
        "labels": [
          "距离 0 · 已击中 0 次",
          "距离 0 · 已击中 1 次",
          "距离 0 · 已击中 8 次",
          "距离 0 · 已击中 16 次",
          "距离 0 · 已击中 32 次",
          "距离 1 · 已击中 0 次",
          "距离 1 · 已击中 1 次",
          "距离 1 · 已击中 8 次",
          "距离 1 · 已击中 16 次",
          "距离 1 · 已击中 32 次",
          "距离 2 · 已击中 0 次",
          "距离 2 · 已击中 1 次",
          "距离 2 · 已击中 8 次",
          "距离 2 · 已击中 16 次",
          "距离 2 · 已击中 32 次",
          "距离 3 · 已击中 0 次",
          "距离 3 · 已击中 1 次",
          "距离 3 · 已击中 8 次",
          "距离 3 · 已击中 16 次",
          "距离 3 · 已击中 32 次",
          "距离 4 · 已击中 0 次",
          "距离 4 · 已击中 1 次",
          "距离 4 · 已击中 8 次",
          "距离 4 · 已击中 16 次",
          "距离 4 · 已击中 32 次",
          "距离 5 · 已击中 0 次",
          "距离 5 · 已击中 1 次",
          "距离 5 · 已击中 8 次",
          "距离 5 · 已击中 16 次",
          "距离 5 · 已击中 32 次",
          "距离 6 · 已击中 0 次",
          "距离 6 · 已击中 1 次",
          "距离 6 · 已击中 8 次",
          "距离 6 · 已击中 16 次",
          "距离 6 · 已击中 32 次",
          "距离 7 · 已击中 0 次",
          "距离 7 · 已击中 1 次",
          "距离 7 · 已击中 8 次",
          "距离 7 · 已击中 16 次",
          "距离 7 · 已击中 32 次",
          "距离 8 · 已击中 0 次",
          "距离 8 · 已击中 1 次",
          "距离 8 · 已击中 8 次",
          "距离 8 · 已击中 16 次",
          "距离 8 · 已击中 32 次",
          "距离 9 · 已击中 0 次",
          "距离 9 · 已击中 1 次",
          "距离 9 · 已击中 8 次",
          "距离 9 · 已击中 16 次",
          "距离 9 · 已击中 32 次"
        ],
        "selectors": []
      }
    },
    "extraFiles": {
      "extra_ants.py": "0b98a62b77f33dc28d9c54a129effdd4e579172333aee0863325013554508180",
      "mograde_cases.py": "b830e26b0c9abb0327a5ed920d2edf8ec5d0700ba9a45de36d4da228f7b03483"
    },
    "extraVersion": "cs61a-fa26-ants-extra-259bd8e47484"
  },
  "animator": {
    "id": "cs61a-animator",
    "title": "Animator",
    "code": "P4",
    "directory": "animator",
    "lang": "Gleam",
    "course": {
      "q1": {
        "title": "变量求值",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q1"
        ],
        "tests": [
          "unbound_variable_test",
          "bound_variable_test",
          "lookup_finds_nearest_binding_test",
          "lookup_unbound_name_test"
        ]
      },
      "q2": {
        "title": "调用表达式",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q2"
        ],
        "tests": [
          "call_test",
          "field_access_wrong_type_test",
          "unsupported_list_function_test",
          "builtin_step_limit_test",
          "call_evaluates_once_in_order_test",
          "call_reports_first_error_test",
          "pipe_evaluates_once_test"
        ]
      },
      "q3": {
        "title": "列表字面量",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q3"
        ],
        "tests": [
          "list_literal_test",
          "builtin_as_value_test",
          "list_prepend_test",
          "list_and_field_evaluate_once_test",
          "not_equal_test",
          "list_length_test"
        ]
      },
      "q4": {
        "title": "局部绑定",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q4"
        ],
        "tests": [
          "shape_slider_is_bound_test",
          "field_access_test",
          "field_access_nested_test",
          "call_non_function_test",
          "error_line_test",
          "let_evaluates_once_test",
          "let_keeps_earlier_bindings_test",
          "let_rebinding_test",
          "let_scope_test"
        ]
      },
      "q5": {
        "title": "分支匹配",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q5"
        ],
        "tests": [
          "case_test",
          "case_on_comparison_test",
          "case_evaluates_subject_once_test",
          "case_evaluates_matching_arm_once_test",
          "variable_pattern_test",
          "case_pattern_shadowing_test",
          "case_int_pattern_test",
          "short_circuit_test",
          "boolean_operator_type_errors_test"
        ]
      },
      "q6": {
        "title": "列表模式",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q6"
        ],
        "tests": [
          "list_pattern_test",
          "list_pattern_rest_test",
          "case_keeps_outer_bindings_test",
          "case_scope_test"
        ]
      },
      "q7": {
        "title": "调用自定义函数",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q7"
        ],
        "tests": [
          "helper_recursion_test",
          "error_line_in_helper_test",
          "named_function_as_value_test",
          "non_tail_recursion_limit_test",
          "runaway_append_step_limit_test",
          "runaway_flatten_step_limit_test",
          "branching_recursion_step_limit_test",
          "deep_equality_recursion_limit_test",
          "user_function_evaluates_once_test",
          "parameters_bind_in_order_test",
          "each_call_has_its_own_frame_test",
          "call_keeps_caller_bindings_test",
          "function_cannot_see_caller_test",
          "function_names_do_not_outlive_call_test",
          "parameter_hides_global_test",
          "mutual_recursion_test"
        ]
      },
      "q8": {
        "title": "匿名函数",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q8"
        ],
        "tests": [
          "lambda_map_test",
          "closure_captures_locals_test",
          "closure_captures_slider_test",
          "function_in_let_test",
          "function_capture_test",
          "curried_call_test",
          "discarded_lambda_param_test",
          "list_builtins_test",
          "list_builtin_type_errors_test",
          "error_inside_list_function_test",
          "error_line_in_lambda_test",
          "error_message_line_test",
          "lambda_body_evaluates_per_call_test",
          "list_builtins_apply_once_per_element_test",
          "sugar_evaluates_per_call_test",
          "closure_uses_defining_frame_test",
          "closure_cannot_see_caller_test",
          "closure_sees_only_earlier_bindings_test",
          "closures_are_independent_test",
          "closure_sees_every_enclosing_frame_test",
          "lambda_shadowing_test",
          "lambda_recursion_has_own_frames_test",
          "lambda_names_do_not_outlive_call_test",
          "use_scope_test",
          "capture_scope_test",
          "lambda_name_in_errors_test",
          "list_as_a_local_name_test"
        ]
      },
      "q9": {
        "title": "画布标识",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q9"
        ],
        "tests": [
          "canvas_id_test",
          "code_editor_id_test"
        ]
      },
      "q10": {
        "title": "控制面板标识",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q10"
        ],
        "tests": [
          "shape_slider_id_test",
          "speed_slider_id_test"
        ]
      },
      "q11": {
        "title": "绘图列表标识",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q11"
        ],
        "tests": [
          "drawing_select_id_test"
        ]
      },
      "q12": {
        "title": "扩展说明",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q12"
        ],
        "tests": [
          "extension_description_test"
        ]
      }
    },
    "courseVersion": "cs61a-fa26-animator-course-34f8b4d1c328",
    "extra": {
      "q1": {
        "title": "变量求值",
        "optional": false,
        "tests": [
          "q1_001",
          "q1_002",
          "q1_003",
          "q1_004",
          "q1_005",
          "q1_006",
          "q1_007",
          "q1_008",
          "q1_009",
          "q1_010",
          "q1_011",
          "q1_012",
          "q1_013",
          "q1_014",
          "q1_015",
          "q1_016",
          "q1_017",
          "q1_018",
          "q1_019",
          "q1_020"
        ],
        "labels": [
          "变量绑定 · 输入 0",
          "变量绑定 · 输入 1",
          "变量绑定 · 输入 2",
          "变量绑定 · 输入 3",
          "变量绑定 · 输入 4",
          "变量绑定 · 输入 5",
          "变量绑定 · 输入 6",
          "变量绑定 · 输入 7",
          "变量绑定 · 输入 8",
          "变量绑定 · 输入 9",
          "变量绑定 · 输入 10",
          "变量绑定 · 输入 11",
          "变量绑定 · 输入 12",
          "变量绑定 · 输入 13",
          "变量绑定 · 输入 14",
          "变量绑定 · 输入 15",
          "变量绑定 · 输入 16",
          "变量绑定 · 输入 17",
          "变量绑定 · 输入 18",
          "变量绑定 · 输入 19"
        ],
        "selectors": [
          "q1"
        ]
      },
      "q2": {
        "title": "调用表达式",
        "optional": false,
        "tests": [
          "q2_001",
          "q2_002",
          "q2_003",
          "q2_004",
          "q2_005",
          "q2_006",
          "q2_007",
          "q2_008",
          "q2_009",
          "q2_010",
          "q2_011",
          "q2_012",
          "q2_013",
          "q2_014",
          "q2_015",
          "q2_016",
          "q2_017",
          "q2_018",
          "q2_019",
          "q2_020"
        ],
        "labels": [
          "嵌套运算 · 输入 0",
          "嵌套运算 · 输入 1",
          "嵌套运算 · 输入 2",
          "嵌套运算 · 输入 3",
          "嵌套运算 · 输入 4",
          "嵌套运算 · 输入 5",
          "嵌套运算 · 输入 6",
          "嵌套运算 · 输入 7",
          "嵌套运算 · 输入 8",
          "嵌套运算 · 输入 9",
          "嵌套运算 · 输入 10",
          "嵌套运算 · 输入 11",
          "嵌套运算 · 输入 12",
          "嵌套运算 · 输入 13",
          "嵌套运算 · 输入 14",
          "嵌套运算 · 输入 15",
          "嵌套运算 · 输入 16",
          "嵌套运算 · 输入 17",
          "嵌套运算 · 输入 18",
          "嵌套运算 · 输入 19"
        ],
        "selectors": [
          "q2"
        ]
      },
      "q3": {
        "title": "列表字面量",
        "optional": false,
        "tests": [
          "q3_001",
          "q3_002",
          "q3_003",
          "q3_004",
          "q3_005",
          "q3_006",
          "q3_007",
          "q3_008",
          "q3_009",
          "q3_010",
          "q3_011",
          "q3_012",
          "q3_013",
          "q3_014",
          "q3_015",
          "q3_016",
          "q3_017",
          "q3_018",
          "q3_019",
          "q3_020"
        ],
        "labels": [
          "列表次序 · 输入 0",
          "列表次序 · 输入 1",
          "列表次序 · 输入 2",
          "列表次序 · 输入 3",
          "列表次序 · 输入 4",
          "列表次序 · 输入 5",
          "列表次序 · 输入 6",
          "列表次序 · 输入 7",
          "列表次序 · 输入 8",
          "列表次序 · 输入 9",
          "列表次序 · 输入 10",
          "列表次序 · 输入 11",
          "列表次序 · 输入 12",
          "列表次序 · 输入 13",
          "列表次序 · 输入 14",
          "列表次序 · 输入 15",
          "列表次序 · 输入 16",
          "列表次序 · 输入 17",
          "列表次序 · 输入 18",
          "列表次序 · 输入 19"
        ],
        "selectors": [
          "q3"
        ]
      },
      "q4": {
        "title": "局部绑定",
        "optional": false,
        "tests": [
          "q4_001",
          "q4_002",
          "q4_003",
          "q4_004",
          "q4_005",
          "q4_006",
          "q4_007",
          "q4_008",
          "q4_009",
          "q4_010",
          "q4_011",
          "q4_012",
          "q4_013",
          "q4_014",
          "q4_015",
          "q4_016",
          "q4_017",
          "q4_018",
          "q4_019",
          "q4_020"
        ],
        "labels": [
          "局部绑定 · 输入 0",
          "局部绑定 · 输入 1",
          "局部绑定 · 输入 2",
          "局部绑定 · 输入 3",
          "局部绑定 · 输入 4",
          "局部绑定 · 输入 5",
          "局部绑定 · 输入 6",
          "局部绑定 · 输入 7",
          "局部绑定 · 输入 8",
          "局部绑定 · 输入 9",
          "局部绑定 · 输入 10",
          "局部绑定 · 输入 11",
          "局部绑定 · 输入 12",
          "局部绑定 · 输入 13",
          "局部绑定 · 输入 14",
          "局部绑定 · 输入 15",
          "局部绑定 · 输入 16",
          "局部绑定 · 输入 17",
          "局部绑定 · 输入 18",
          "局部绑定 · 输入 19"
        ],
        "selectors": [
          "q4"
        ]
      },
      "q5": {
        "title": "分支匹配",
        "optional": false,
        "tests": [
          "q5_001",
          "q5_002",
          "q5_003",
          "q5_004",
          "q5_005",
          "q5_006",
          "q5_007",
          "q5_008",
          "q5_009",
          "q5_010",
          "q5_011",
          "q5_012",
          "q5_013",
          "q5_014",
          "q5_015",
          "q5_016",
          "q5_017",
          "q5_018",
          "q5_019",
          "q5_020"
        ],
        "labels": [
          "只求值选中的分支 · 输入 0",
          "只求值选中的分支 · 输入 1",
          "只求值选中的分支 · 输入 2",
          "只求值选中的分支 · 输入 3",
          "只求值选中的分支 · 输入 4",
          "只求值选中的分支 · 输入 5",
          "只求值选中的分支 · 输入 6",
          "只求值选中的分支 · 输入 7",
          "只求值选中的分支 · 输入 8",
          "只求值选中的分支 · 输入 9",
          "只求值选中的分支 · 输入 10",
          "只求值选中的分支 · 输入 11",
          "只求值选中的分支 · 输入 12",
          "只求值选中的分支 · 输入 13",
          "只求值选中的分支 · 输入 14",
          "只求值选中的分支 · 输入 15",
          "只求值选中的分支 · 输入 16",
          "只求值选中的分支 · 输入 17",
          "只求值选中的分支 · 输入 18",
          "只求值选中的分支 · 输入 19"
        ],
        "selectors": [
          "q5"
        ]
      },
      "q6": {
        "title": "列表模式",
        "optional": false,
        "tests": [
          "q6_001",
          "q6_002",
          "q6_003",
          "q6_004",
          "q6_005",
          "q6_006",
          "q6_007",
          "q6_008",
          "q6_009",
          "q6_010",
          "q6_011",
          "q6_012",
          "q6_013",
          "q6_014",
          "q6_015",
          "q6_016",
          "q6_017",
          "q6_018",
          "q6_019",
          "q6_020"
        ],
        "labels": [
          "列表首项和尾部 · 输入 0",
          "列表首项和尾部 · 输入 1",
          "列表首项和尾部 · 输入 2",
          "列表首项和尾部 · 输入 3",
          "列表首项和尾部 · 输入 4",
          "列表首项和尾部 · 输入 5",
          "列表首项和尾部 · 输入 6",
          "列表首项和尾部 · 输入 7",
          "列表首项和尾部 · 输入 8",
          "列表首项和尾部 · 输入 9",
          "列表首项和尾部 · 输入 10",
          "列表首项和尾部 · 输入 11",
          "列表首项和尾部 · 输入 12",
          "列表首项和尾部 · 输入 13",
          "列表首项和尾部 · 输入 14",
          "列表首项和尾部 · 输入 15",
          "列表首项和尾部 · 输入 16",
          "列表首项和尾部 · 输入 17",
          "列表首项和尾部 · 输入 18",
          "列表首项和尾部 · 输入 19"
        ],
        "selectors": [
          "q6"
        ]
      },
      "q7": {
        "title": "调用自定义函数",
        "optional": false,
        "tests": [
          "q7_001",
          "q7_002",
          "q7_003",
          "q7_004",
          "q7_005",
          "q7_006",
          "q7_007",
          "q7_008",
          "q7_009",
          "q7_010",
          "q7_011",
          "q7_012",
          "q7_013",
          "q7_014",
          "q7_015",
          "q7_016",
          "q7_017",
          "q7_018",
          "q7_019",
          "q7_020"
        ],
        "labels": [
          "函数形参传递 · 输入 0",
          "函数形参传递 · 输入 1",
          "函数形参传递 · 输入 2",
          "函数形参传递 · 输入 3",
          "函数形参传递 · 输入 4",
          "函数形参传递 · 输入 5",
          "函数形参传递 · 输入 6",
          "函数形参传递 · 输入 7",
          "函数形参传递 · 输入 8",
          "函数形参传递 · 输入 9",
          "函数形参传递 · 输入 10",
          "函数形参传递 · 输入 11",
          "函数形参传递 · 输入 12",
          "函数形参传递 · 输入 13",
          "函数形参传递 · 输入 14",
          "函数形参传递 · 输入 15",
          "函数形参传递 · 输入 16",
          "函数形参传递 · 输入 17",
          "函数形参传递 · 输入 18",
          "函数形参传递 · 输入 19"
        ],
        "selectors": [
          "q7"
        ]
      },
      "q8": {
        "title": "匿名函数",
        "optional": false,
        "tests": [
          "q8_001",
          "q8_002",
          "q8_003",
          "q8_004",
          "q8_005",
          "q8_006",
          "q8_007",
          "q8_008",
          "q8_009",
          "q8_010",
          "q8_011",
          "q8_012",
          "q8_013",
          "q8_014",
          "q8_015",
          "q8_016",
          "q8_017",
          "q8_018",
          "q8_019",
          "q8_020"
        ],
        "labels": [
          "匿名函数捕获局部变量 · 输入 0",
          "匿名函数捕获局部变量 · 输入 1",
          "匿名函数捕获局部变量 · 输入 2",
          "匿名函数捕获局部变量 · 输入 3",
          "匿名函数捕获局部变量 · 输入 4",
          "匿名函数捕获局部变量 · 输入 5",
          "匿名函数捕获局部变量 · 输入 6",
          "匿名函数捕获局部变量 · 输入 7",
          "匿名函数捕获局部变量 · 输入 8",
          "匿名函数捕获局部变量 · 输入 9",
          "匿名函数捕获局部变量 · 输入 10",
          "匿名函数捕获局部变量 · 输入 11",
          "匿名函数捕获局部变量 · 输入 12",
          "匿名函数捕获局部变量 · 输入 13",
          "匿名函数捕获局部变量 · 输入 14",
          "匿名函数捕获局部变量 · 输入 15",
          "匿名函数捕获局部变量 · 输入 16",
          "匿名函数捕获局部变量 · 输入 17",
          "匿名函数捕获局部变量 · 输入 18",
          "匿名函数捕获局部变量 · 输入 19"
        ],
        "selectors": [
          "q8"
        ]
      }
    },
    "extraFiles": {
      "test/mograde_extra.gleam": "ca0986b5fc8e8ecaf0d9f61334d718b82c9863dd0aafb88a16862c5c7678b2ff"
    },
    "extraVersion": "cs61a-fa26-animator-extra-32a591424a78"
  },
  "animator-ts": {
    "id": "cs61a-animator-ts",
    "title": "Animator · TypeScript",
    "code": "P4 TS",
    "directory": "animator-ts",
    "lang": "Gleam",
    "course": {
      "q1": {
        "title": "变量求值",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q1"
        ],
        "tests": [
          "unbound_variable_test",
          "bound_variable_test",
          "lookup_finds_nearest_binding_test",
          "lookup_unbound_name_test"
        ]
      },
      "q2": {
        "title": "调用表达式",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q2"
        ],
        "tests": [
          "call_test",
          "field_access_wrong_type_test",
          "unsupported_list_function_test",
          "builtin_step_limit_test",
          "call_evaluates_once_in_order_test",
          "call_reports_first_error_test",
          "pipe_evaluates_once_test"
        ]
      },
      "q3": {
        "title": "列表字面量",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q3"
        ],
        "tests": [
          "list_literal_test",
          "builtin_as_value_test",
          "list_prepend_test",
          "list_and_field_evaluate_once_test",
          "not_equal_test",
          "list_length_test"
        ]
      },
      "q4": {
        "title": "局部绑定",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q4"
        ],
        "tests": [
          "shape_slider_is_bound_test",
          "field_access_test",
          "field_access_nested_test",
          "call_non_function_test",
          "error_line_test",
          "let_evaluates_once_test",
          "let_keeps_earlier_bindings_test",
          "let_rebinding_test",
          "let_scope_test"
        ]
      },
      "q5": {
        "title": "分支匹配",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q5"
        ],
        "tests": [
          "case_test",
          "case_on_comparison_test",
          "case_evaluates_subject_once_test",
          "case_evaluates_matching_arm_once_test",
          "variable_pattern_test",
          "case_pattern_shadowing_test",
          "case_int_pattern_test",
          "short_circuit_test",
          "boolean_operator_type_errors_test"
        ]
      },
      "q6": {
        "title": "列表模式",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q6"
        ],
        "tests": [
          "list_pattern_test",
          "list_pattern_rest_test",
          "case_keeps_outer_bindings_test",
          "case_scope_test"
        ]
      },
      "q7": {
        "title": "调用自定义函数",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q7"
        ],
        "tests": [
          "helper_recursion_test",
          "error_line_in_helper_test",
          "named_function_as_value_test",
          "non_tail_recursion_limit_test",
          "runaway_append_step_limit_test",
          "runaway_flatten_step_limit_test",
          "branching_recursion_step_limit_test",
          "deep_equality_recursion_limit_test",
          "user_function_evaluates_once_test",
          "parameters_bind_in_order_test",
          "each_call_has_its_own_frame_test",
          "call_keeps_caller_bindings_test",
          "function_cannot_see_caller_test",
          "function_names_do_not_outlive_call_test",
          "parameter_hides_global_test",
          "mutual_recursion_test"
        ]
      },
      "q8": {
        "title": "匿名函数",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q8"
        ],
        "tests": [
          "lambda_map_test",
          "closure_captures_locals_test",
          "closure_captures_slider_test",
          "function_in_let_test",
          "function_capture_test",
          "curried_call_test",
          "discarded_lambda_param_test",
          "list_builtins_test",
          "list_builtin_type_errors_test",
          "error_inside_list_function_test",
          "error_line_in_lambda_test",
          "error_message_line_test",
          "lambda_body_evaluates_per_call_test",
          "list_builtins_apply_once_per_element_test",
          "sugar_evaluates_per_call_test",
          "closure_uses_defining_frame_test",
          "closure_cannot_see_caller_test",
          "closure_sees_only_earlier_bindings_test",
          "closures_are_independent_test",
          "closure_sees_every_enclosing_frame_test",
          "lambda_shadowing_test",
          "lambda_recursion_has_own_frames_test",
          "lambda_names_do_not_outlive_call_test",
          "use_scope_test",
          "capture_scope_test",
          "lambda_name_in_errors_test",
          "list_as_a_local_name_test"
        ]
      },
      "q9": {
        "title": "画布标识",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q9"
        ],
        "tests": [
          "animation_test"
        ]
      },
      "q10": {
        "title": "控制面板标识",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q10"
        ],
        "tests": [
          "control_panel_test"
        ]
      },
      "q11": {
        "title": "绘图列表标识",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q11"
        ],
        "tests": [
          "drawing_library_test"
        ]
      },
      "q12": {
        "title": "扩展说明",
        "optional": false,
        "interactive": false,
        "selectors": [
          "q12"
        ],
        "tests": [
          "extension_description_test"
        ]
      }
    },
    "courseVersion": "cs61a-fa26-animator-ts-course-af1c538e70e7",
    "extra": {
      "q1": {
        "title": "变量求值",
        "optional": false,
        "tests": [
          "q1_001",
          "q1_002",
          "q1_003",
          "q1_004",
          "q1_005",
          "q1_006",
          "q1_007",
          "q1_008",
          "q1_009",
          "q1_010",
          "q1_011",
          "q1_012",
          "q1_013",
          "q1_014",
          "q1_015",
          "q1_016",
          "q1_017",
          "q1_018",
          "q1_019",
          "q1_020"
        ],
        "labels": [
          "变量绑定 · 输入 0",
          "变量绑定 · 输入 1",
          "变量绑定 · 输入 2",
          "变量绑定 · 输入 3",
          "变量绑定 · 输入 4",
          "变量绑定 · 输入 5",
          "变量绑定 · 输入 6",
          "变量绑定 · 输入 7",
          "变量绑定 · 输入 8",
          "变量绑定 · 输入 9",
          "变量绑定 · 输入 10",
          "变量绑定 · 输入 11",
          "变量绑定 · 输入 12",
          "变量绑定 · 输入 13",
          "变量绑定 · 输入 14",
          "变量绑定 · 输入 15",
          "变量绑定 · 输入 16",
          "变量绑定 · 输入 17",
          "变量绑定 · 输入 18",
          "变量绑定 · 输入 19"
        ],
        "selectors": [
          "q1"
        ]
      },
      "q2": {
        "title": "调用表达式",
        "optional": false,
        "tests": [
          "q2_001",
          "q2_002",
          "q2_003",
          "q2_004",
          "q2_005",
          "q2_006",
          "q2_007",
          "q2_008",
          "q2_009",
          "q2_010",
          "q2_011",
          "q2_012",
          "q2_013",
          "q2_014",
          "q2_015",
          "q2_016",
          "q2_017",
          "q2_018",
          "q2_019",
          "q2_020"
        ],
        "labels": [
          "嵌套运算 · 输入 0",
          "嵌套运算 · 输入 1",
          "嵌套运算 · 输入 2",
          "嵌套运算 · 输入 3",
          "嵌套运算 · 输入 4",
          "嵌套运算 · 输入 5",
          "嵌套运算 · 输入 6",
          "嵌套运算 · 输入 7",
          "嵌套运算 · 输入 8",
          "嵌套运算 · 输入 9",
          "嵌套运算 · 输入 10",
          "嵌套运算 · 输入 11",
          "嵌套运算 · 输入 12",
          "嵌套运算 · 输入 13",
          "嵌套运算 · 输入 14",
          "嵌套运算 · 输入 15",
          "嵌套运算 · 输入 16",
          "嵌套运算 · 输入 17",
          "嵌套运算 · 输入 18",
          "嵌套运算 · 输入 19"
        ],
        "selectors": [
          "q2"
        ]
      },
      "q3": {
        "title": "列表字面量",
        "optional": false,
        "tests": [
          "q3_001",
          "q3_002",
          "q3_003",
          "q3_004",
          "q3_005",
          "q3_006",
          "q3_007",
          "q3_008",
          "q3_009",
          "q3_010",
          "q3_011",
          "q3_012",
          "q3_013",
          "q3_014",
          "q3_015",
          "q3_016",
          "q3_017",
          "q3_018",
          "q3_019",
          "q3_020"
        ],
        "labels": [
          "列表次序 · 输入 0",
          "列表次序 · 输入 1",
          "列表次序 · 输入 2",
          "列表次序 · 输入 3",
          "列表次序 · 输入 4",
          "列表次序 · 输入 5",
          "列表次序 · 输入 6",
          "列表次序 · 输入 7",
          "列表次序 · 输入 8",
          "列表次序 · 输入 9",
          "列表次序 · 输入 10",
          "列表次序 · 输入 11",
          "列表次序 · 输入 12",
          "列表次序 · 输入 13",
          "列表次序 · 输入 14",
          "列表次序 · 输入 15",
          "列表次序 · 输入 16",
          "列表次序 · 输入 17",
          "列表次序 · 输入 18",
          "列表次序 · 输入 19"
        ],
        "selectors": [
          "q3"
        ]
      },
      "q4": {
        "title": "局部绑定",
        "optional": false,
        "tests": [
          "q4_001",
          "q4_002",
          "q4_003",
          "q4_004",
          "q4_005",
          "q4_006",
          "q4_007",
          "q4_008",
          "q4_009",
          "q4_010",
          "q4_011",
          "q4_012",
          "q4_013",
          "q4_014",
          "q4_015",
          "q4_016",
          "q4_017",
          "q4_018",
          "q4_019",
          "q4_020"
        ],
        "labels": [
          "局部绑定 · 输入 0",
          "局部绑定 · 输入 1",
          "局部绑定 · 输入 2",
          "局部绑定 · 输入 3",
          "局部绑定 · 输入 4",
          "局部绑定 · 输入 5",
          "局部绑定 · 输入 6",
          "局部绑定 · 输入 7",
          "局部绑定 · 输入 8",
          "局部绑定 · 输入 9",
          "局部绑定 · 输入 10",
          "局部绑定 · 输入 11",
          "局部绑定 · 输入 12",
          "局部绑定 · 输入 13",
          "局部绑定 · 输入 14",
          "局部绑定 · 输入 15",
          "局部绑定 · 输入 16",
          "局部绑定 · 输入 17",
          "局部绑定 · 输入 18",
          "局部绑定 · 输入 19"
        ],
        "selectors": [
          "q4"
        ]
      },
      "q5": {
        "title": "分支匹配",
        "optional": false,
        "tests": [
          "q5_001",
          "q5_002",
          "q5_003",
          "q5_004",
          "q5_005",
          "q5_006",
          "q5_007",
          "q5_008",
          "q5_009",
          "q5_010",
          "q5_011",
          "q5_012",
          "q5_013",
          "q5_014",
          "q5_015",
          "q5_016",
          "q5_017",
          "q5_018",
          "q5_019",
          "q5_020"
        ],
        "labels": [
          "只求值选中的分支 · 输入 0",
          "只求值选中的分支 · 输入 1",
          "只求值选中的分支 · 输入 2",
          "只求值选中的分支 · 输入 3",
          "只求值选中的分支 · 输入 4",
          "只求值选中的分支 · 输入 5",
          "只求值选中的分支 · 输入 6",
          "只求值选中的分支 · 输入 7",
          "只求值选中的分支 · 输入 8",
          "只求值选中的分支 · 输入 9",
          "只求值选中的分支 · 输入 10",
          "只求值选中的分支 · 输入 11",
          "只求值选中的分支 · 输入 12",
          "只求值选中的分支 · 输入 13",
          "只求值选中的分支 · 输入 14",
          "只求值选中的分支 · 输入 15",
          "只求值选中的分支 · 输入 16",
          "只求值选中的分支 · 输入 17",
          "只求值选中的分支 · 输入 18",
          "只求值选中的分支 · 输入 19"
        ],
        "selectors": [
          "q5"
        ]
      },
      "q6": {
        "title": "列表模式",
        "optional": false,
        "tests": [
          "q6_001",
          "q6_002",
          "q6_003",
          "q6_004",
          "q6_005",
          "q6_006",
          "q6_007",
          "q6_008",
          "q6_009",
          "q6_010",
          "q6_011",
          "q6_012",
          "q6_013",
          "q6_014",
          "q6_015",
          "q6_016",
          "q6_017",
          "q6_018",
          "q6_019",
          "q6_020"
        ],
        "labels": [
          "列表首项和尾部 · 输入 0",
          "列表首项和尾部 · 输入 1",
          "列表首项和尾部 · 输入 2",
          "列表首项和尾部 · 输入 3",
          "列表首项和尾部 · 输入 4",
          "列表首项和尾部 · 输入 5",
          "列表首项和尾部 · 输入 6",
          "列表首项和尾部 · 输入 7",
          "列表首项和尾部 · 输入 8",
          "列表首项和尾部 · 输入 9",
          "列表首项和尾部 · 输入 10",
          "列表首项和尾部 · 输入 11",
          "列表首项和尾部 · 输入 12",
          "列表首项和尾部 · 输入 13",
          "列表首项和尾部 · 输入 14",
          "列表首项和尾部 · 输入 15",
          "列表首项和尾部 · 输入 16",
          "列表首项和尾部 · 输入 17",
          "列表首项和尾部 · 输入 18",
          "列表首项和尾部 · 输入 19"
        ],
        "selectors": [
          "q6"
        ]
      },
      "q7": {
        "title": "调用自定义函数",
        "optional": false,
        "tests": [
          "q7_001",
          "q7_002",
          "q7_003",
          "q7_004",
          "q7_005",
          "q7_006",
          "q7_007",
          "q7_008",
          "q7_009",
          "q7_010",
          "q7_011",
          "q7_012",
          "q7_013",
          "q7_014",
          "q7_015",
          "q7_016",
          "q7_017",
          "q7_018",
          "q7_019",
          "q7_020"
        ],
        "labels": [
          "函数形参传递 · 输入 0",
          "函数形参传递 · 输入 1",
          "函数形参传递 · 输入 2",
          "函数形参传递 · 输入 3",
          "函数形参传递 · 输入 4",
          "函数形参传递 · 输入 5",
          "函数形参传递 · 输入 6",
          "函数形参传递 · 输入 7",
          "函数形参传递 · 输入 8",
          "函数形参传递 · 输入 9",
          "函数形参传递 · 输入 10",
          "函数形参传递 · 输入 11",
          "函数形参传递 · 输入 12",
          "函数形参传递 · 输入 13",
          "函数形参传递 · 输入 14",
          "函数形参传递 · 输入 15",
          "函数形参传递 · 输入 16",
          "函数形参传递 · 输入 17",
          "函数形参传递 · 输入 18",
          "函数形参传递 · 输入 19"
        ],
        "selectors": [
          "q7"
        ]
      },
      "q8": {
        "title": "匿名函数",
        "optional": false,
        "tests": [
          "q8_001",
          "q8_002",
          "q8_003",
          "q8_004",
          "q8_005",
          "q8_006",
          "q8_007",
          "q8_008",
          "q8_009",
          "q8_010",
          "q8_011",
          "q8_012",
          "q8_013",
          "q8_014",
          "q8_015",
          "q8_016",
          "q8_017",
          "q8_018",
          "q8_019",
          "q8_020"
        ],
        "labels": [
          "匿名函数捕获局部变量 · 输入 0",
          "匿名函数捕获局部变量 · 输入 1",
          "匿名函数捕获局部变量 · 输入 2",
          "匿名函数捕获局部变量 · 输入 3",
          "匿名函数捕获局部变量 · 输入 4",
          "匿名函数捕获局部变量 · 输入 5",
          "匿名函数捕获局部变量 · 输入 6",
          "匿名函数捕获局部变量 · 输入 7",
          "匿名函数捕获局部变量 · 输入 8",
          "匿名函数捕获局部变量 · 输入 9",
          "匿名函数捕获局部变量 · 输入 10",
          "匿名函数捕获局部变量 · 输入 11",
          "匿名函数捕获局部变量 · 输入 12",
          "匿名函数捕获局部变量 · 输入 13",
          "匿名函数捕获局部变量 · 输入 14",
          "匿名函数捕获局部变量 · 输入 15",
          "匿名函数捕获局部变量 · 输入 16",
          "匿名函数捕获局部变量 · 输入 17",
          "匿名函数捕获局部变量 · 输入 18",
          "匿名函数捕获局部变量 · 输入 19"
        ],
        "selectors": [
          "q8"
        ]
      }
    },
    "extraFiles": {
      "test/mograde_extra.gleam": "ca0986b5fc8e8ecaf0d9f61334d718b82c9863dd0aafb88a16862c5c7678b2ff"
    },
    "extraVersion": "cs61a-fa26-animator-ts-extra-32a591424a78"
  },
  "hog_contest": {
    "id": "cs61a-hog-contest",
    "title": "Hog Strategy Contest",
    "code": "Hog",
    "directory": "hog_contest",
    "lang": "Python",
    "course": {
      "q1": {
        "title": "策略格式检查",
        "optional": false,
        "interactive": false,
        "selectors": [
          "validate"
        ],
        "tests": [
          "tests/validate.py::tests.validate.validate"
        ]
      }
    },
    "courseVersion": "cs61a-fa26-hog_contest-course-0d88c948c892"
  }
}""")
try:
    info = json.loads((ROOT / 'grader.json').read_bytes())
    if info.get('offering') != '61a-fa26':
        raise ValueError
    SPEC = PROJECTS[info['assignment']]
except (OSError, ValueError, KeyError, TypeError, AttributeError):
    sys.exit('请把 mograde.py 放到 2026 秋季原版项目的 grader.json 旁边，再运行命令。')
HW = SPEC['id']
EMBEDDED = {'dd39b711833fb93df4b9362f2c3c3f5acc388413b4e33d4e0ce0b3bd9078deb1': '"""Use controlled dice, scores and callbacks to isolate Hog edge cases."""\nfrom itertools import cycle, islice\nfrom math import isclose\nfrom mograde_cases import register\n\ncase = register(globals(), \'hog\')\n\n\ndef rolls(m, values):\n    die = iter([*values, 6])\n    assert m.roll_dice(len(values), die.__next__) == (1 if 1 in values else sum(values))\n    assert next(die) == 6\n\n\ndef brawl(m, a, b, expected):\n    assert m.boar_brawl(a,b) == expected\n\n\ndef turn(m, a, b, expected):\n    def unused():\n        raise AssertionError(\'选择零骰时不应该掷骰子\')\n    assert m.take_turn(0, a, b, unused) == expected\n    assert m.take_turn(2, a, b, m.make_test_dice(3, 4)) == 7\n\n\ndef update(m, n, factors, after):\n    assert m.num_factors(n) == factors\n    assert m.sus_points(n) == after\n    assert m.sus_update(1, n-1, 22, m.make_test_dice(1)) == after\n\n\ndef finish(m, goal, near):\n    calls = []\n    def strategy(a, b):\n        calls.append((a,b))\n        assert len(calls) <= 2\n        return 2\n    def add(k, a, b, dice):\n        return a+k\n    start = goal-1 if near else goal-3\n    result = m.play(strategy, strategy, add, start, goal-1, goal=goal)\n    assert result == ((goal+1, goal-1) if near else (goal-1, goal+1))\n    assert calls == ([(start, goal-1)] if near else [(start, goal-1), (goal-1, goal-1)])\n\n\ndef fixed(m, n, score):\n    assert m.always_roll(n)(score, 99-score) == n\n\n\ndef detect(m, goal, first):\n    assert m.is_always_roll(lambda a,b: 3, goal)\n    assert not m.is_always_roll(lambda a,b: int((a,b)==(first,goal-1)), goal)\n\n\ndef means(m, n):\n    values = iter(range(2*n))\n    fn = m.make_averaged(lambda a,b: a*next(values)+b, n)\n    assert isclose(fn(3, 7), 3*(n-1)/2+7)\n    assert isclose(fn(1, 3), (3*n-1)/2+3)\n\n\ndef maximum(m, values, repeats):\n    # Use whole cycles for every experiment; ties go to the lower roll count.\n    totals = []\n    for n in range(1,11):\n        source = cycle(values)\n        trials = [list(islice(source,n)) for _ in range(repeats)]\n        totals.append(sum(1 if 1 in row else sum(row) for row in trials))\n    assert m.max_scoring_num_rolls(m.make_test_dice(*values), repeats) == totals.index(max(totals))+1\n\n\ndef decision(m, name, a, b, gain, threshold):\n    assert getattr(m,name)(a,b,threshold,4) == (0 if gain>=threshold else 4)\n\n\ndef final(m, a, b):\n    value = m.final_strategy(a,b)\n    assert type(value) is int and 0 <= value <= 10\n\n\nfor n in range(1,11):\n    for pos in sorted({-1,0,n//2,n-1}):\n        values = [1 if i==pos else 2+i%5 for i in range(n)]\n        case(1, f\'耗尽本轮骰子 · {values}\', rolls, values)\nfor a,b in [(0,0),(3,6),(30,9),(14,40),(98,82),(41,93),(72,7),(25,99),(89,11),(99,99),\n            (5,23),(10,10),(8,35),(13,70),(18,1),(95,77),(7,56),(67,3),(1,90),(42,60)]:\n    gain = max(1,3*abs(a%10-b//10))\n    case(2, f\'比分 {a} 对 {b}\', brawl, a, b, gain)\n    case(3, f\'零骰与两骰 · {a} 对 {b}\', turn, a, b, gain)\n    score = a+gain\n    if sum(score%d==0 for d in range(1,score+1)) in (3,4):\n        score = next(v for v in range(score+1, 250) if all(v%d for d in range(2,v)))\n    for q, name, change in [(10,\'boar_strategy\',gain),(11,\'sus_strategy\',score-a)]:\n        for threshold in (change, change+1):\n            case(q, f\'比分 {a} 对 {b} · 阈值 {threshold}\', decision, name, a, b, change, threshold)\n    case(12, f\'返回值范围 · 比分 {a} 对 {b}\', final, a, b)\nfor n in range(2, 73):\n    count = sum(n%i==0 for i in range(1,n+1))\n    after = next(x for x in range(n+1,100) if all(x%i for i in range(2,x))) if count in (3,4) else n\n    case(4, f\'因数个数与更新 · {n}\', update, n, count, after)\nfor goal in range(4,14):\n    for near in (True,False):\n        case(5, f\'目标 {goal} · 玩家 {0 if near else 1} 先达到\', finish, goal, near)\n    for first in (0,goal-1):\n        case(7, f\'只有 ({first}, {goal-1}) 改变选择\', detect, goal, first)\nfor n in range(11):\n    for s in (0, 49, 99):\n        case(6, f\'固定 {n} 枚 · 当前 {s} 分\', fixed, n, s)\nfor n in range(1,21):\n    case(8, f\'连续求两次均值 · 每次 {n} 项\', means, n)\nfor seq in ([1], [2], [5], [1,4], [2,1,6], [6,5,1,4], [1,1,4], [3,4,5,6]):\n    for factor in (1, 3, 9):\n        steps = factor*len(seq)\n        case(9, f\'周期 {seq} · {steps} 次\', maximum, seq, steps)\n', 'b830e26b0c9abb0327a5ed920d2edf8ec5d0700ba9a45de36d4da228f7b03483': '"""Register each case as a pytest test and expose its label to the manifest builder."""\nfrom importlib import import_module\n\n\ndef register(namespace, module):\n    entries = namespace[\'CASES\'] = {}\n    # Only import student code during pytest collection, never when building the manifest.\n    target = None if namespace[\'__name__\'] == \'manifest\' else import_module(module)\n\n    def add(question, label, check, *args):\n        tests = entries.setdefault(f\'q{question}\', {})\n        name = f\'test_q{question}_{len(tests)+1:03d}\'\n        if label in tests.values():\n            raise ValueError(f\'重复用例：{question} / {label}\')\n        tests[name] = label\n\n        def example():\n            check(target, *args)\n        example.__name__ = name\n        example.__doc__ = label\n        namespace[name] = example\n    return add\n', 'a3cec516bd87a9e54ce85eee733120a8a27eb433bac44904cdbaeae8b0fc0d49': '"""Check text boundaries, distance limits, progress reports and ties."""\nfrom copy import deepcopy\nfrom itertools import product, accumulate\nfrom math import isclose\nfrom mograde_cases import register\n\ncase = register(globals(), \'cats\')\n\n\ndef choose(m, n, k):\n    passages = [\'ok\' + str(i) if i%2 else \'skip\' for i in range(n)]\n    assert m.pick(passages, lambda x:x.startswith(\'ok\'), k) == (passages[2*k+1] if 2*k+1<n else \'\')\n\n\ndef topic(m, word, sentence, expected):\n    assert m.about([word, \'ocean\'])(sentence) == expected\n\n\ndef accuracy(m, typed, source):\n    a,b = typed.split(), source.split()\n    expected = 100*sum(x==y for x,y in zip(a,b))/len(a) if a else (0 if b else 100)\n    assert isclose(m.accuracy(typed,source), expected)\n\n\ndef speed(m, typed, elapsed):\n    assert isclose(m.wpm(typed,elapsed), len(typed)*12/elapsed)\n\n\ndef replace(m, word, options, limit):\n    def diff(a,b,bound):\n        return sum(x!=y for x,y in zip(a,b)) + abs(len(a)-len(b))\n    best = min(options,key=lambda s:diff(word,s,limit))\n    assert m.autocorrect(word, options[:], diff, limit) == (best if diff(word,best,limit)<=limit else word)\n\n\ndef distance(m, fn, a, b, limit, expected):\n    value = getattr(m,fn)(a,b,limit)\n    if expected <= limit:\n        assert value == expected\n    else:\n        assert value > limit\n\n\ndef progress(m, n, correct):\n    source = list(\'abcdefghij\')[:n]\n    typed = source[:correct] + ([\'X\'] + source[correct+1:] if correct<n else [])\n    calls = []\n    assert isclose(m.report_progress(typed,source,7,calls.append), correct/n)\n    assert calls == [{\'id\':7,\'progress\':correct/n}]\n\n\ndef timing(m, players, n, fastest):\n    words = list(\'abcdefg\')[:n]\n    times = [[(j+2*i)%3+1 for j in range(n)] for i in range(players)]\n    table = dict(words=words,times=times)\n    if fastest:\n        expected = [[] for _ in times]\n        for word,column in zip(words,zip(*times)):\n            expected[column.index(min(column))].append(word)\n        data = deepcopy(table)\n        assert m.fastest_words(data) == expected\n        assert data == table\n    else:\n        stamps = [list(accumulate(row,initial=10+2*i)) for i,row in enumerate(times)]\n        assert m.time_per_word(words,stamps) == table\n\n\ndef memo(m, n, bound):\n    calls = []\n    def diff(a,b,k):\n        calls.append((a,b,k))\n        return min(abs(len(a)-len(b)),k+1)\n    fn = m.memo_diff(diff)\n    a,b = \'x\'*n,\'q\'\n    first = fn(a,b,bound)\n    assert first == min(n-1,bound+1)\n    assert fn(a,b,bound-1) == first\n    assert len(calls) == 1\n    assert fn(a,b,bound+1) == min(n-1,bound+2)\n    assert len(calls) == 2\n\n\nfor n in range(1,9):\n    for k in range(4):\n        case(1,f\'候选 {n} 段 · 下标 {k}\',choose,n,k)\nfor word in (\'owl\',\'sun\',\'green\',\'red\',\'tree\'):\n    for template,ok in [(\'A {}!\',True), (\'({}), yes\',True), (\'{}s\',False), (\'my{}\',False), (\'{}s, ocean!\',True)]:\n        text = template.format(word.upper())\n        case(2,f\'完整单词 {word} · {text}\',topic,word,text,ok)\nfor a,b in product([\'\',\'A\',\'a\',\'A b\',\' A  b \',\'a b! c\'],[\'\',\'A\',\'a\',\'A b\',\'a b c\']):\n    case(3,f\'逐词对齐 · {a!r} 和 {b!r}\',accuracy,a,b)\nfor text,t in product([\'\',\'a\',\'Hello!\',\'a b c\',\'  a  \'],[0.5,1,12,30,60]):\n    case(4,f\'计入空格 · {text!r} · {t} 秒\',speed,text,t)\nfor word,limit in product([\'hat\',\'mat\',\'cat\',\'dots\',\'zebra\',\'boat\'],range(4)):\n    case(5,f\'阈值与并列 · {word} · 上限 {limit}\',replace,word,[\'bat\',\'cat\',\'hot\',\'dot\'],limit)\nfor a,b,edits in [(\'\',\'\',0),(\'a\',\'\',1),(\'\',\'abc\',3),(\'bird\',\'bird\',0),(\'cat\',\'bat\',1),\n                  (\'kit\',\'kitten\',3),(\'cars\',\'car\',1),(\'cat\',\'scat\',1),(\'ab\',\'ba\',2),\n                  (\'sand\',\'and\',1),(\'abc\',\'bcd\',2),(\'toe\',\'tea\',2),(\'book\',\'back\',2)]:\n    subs = abs(len(a)-len(b))+sum(x!=y for x,y in zip(a,b))\n    for bound in (0,1,2,4):\n        for q,fn,expected in [(6,\'furry_fixes\',subs),(7,\'minimum_mewtations\',edits)]:\n            case(q,f\'{a!r} → {b!r} · 上限 {bound}\',distance,fn,a,b,bound,expected)\nfor n in range(1,8):\n    for correct in range(n+1):\n        case(8,f\'正确前缀 {correct}/{n} · 上报一次\',progress,n,correct)\n    for players in (1,2,3,4):\n        for q in (9,10):\n            case(q,f\'{players} 位玩家 · {n} 个单词\',timing,players,n,q==10)\n    for bound in (1,2,4):\n        case(\'ec\',f\'缓存复用与更新 · 长度 {n} · 上限 {bound}\',memo,n,bound)\n', '0b98a62b77f33dc28d9c54a129effdd4e579172333aee0863325013554508180': '"""Probe the public model interface with isolated places. No GUI is needed."""\nfrom types import SimpleNamespace\nfrom mograde_cases import register\n\ncase = register(globals(), \'ants\')\n\n\ndef line(m, n):\n    places = [m.Place(\'base\')]\n    for i in range(n):\n        places.append(m.Place(f\'step{i}\', places[-1]))\n    return places\n\n\ndef state(food=0):\n    return SimpleNamespace(food=food, time=0)\n\n\ndef harvest(m, food, turns):\n    s = state(food)\n    ant = m.HarvesterAnt()\n    assert (ant.food_cost, ant.health, m.ThrowerAnt.food_cost) == (2,1,3)\n    for _ in range(turns):\n        ant.action(s)\n    assert s.food == food + turns\n\n\ndef links(m, n):\n    places = line(m,n)\n    for i in range(n):\n        assert places[i].entrance is places[i+1] and places[i+1].exit is places[i]\n    assert places[-1].entrance is None and places[0].exit is None\n\n\ndef target(m, distance, kind):\n    places = line(m,distance+3)\n    ant = getattr(m,kind)()\n    places[0].add_insect(ant)\n    bee = m.Bee(5)\n    places[distance].add_insect(bee)\n    places[-1].is_hive = True\n    places[-1].add_insect(m.Bee(3))\n    hit = {\'ThrowerAnt\':True, \'ShortThrower\':distance<=3, \'LongThrower\':distance>=5}[kind]\n    assert ant.nearest_bee() is (bee if hit else None)\n    ant.action(state())\n    assert bee.health == (4 if hit else 5)\n    places[distance].remove_insect(bee)\n    assert ant.nearest_bee() is None\n\n\ndef fire(m, damage, count):\n    tile = m.Place(\'nest\')\n    ant = m.FireAnt()\n    tile.add_insect(ant)\n    bees = [m.Bee(1), *[m.Bee(20) for _ in range(count)]]\n    for b in bees:\n        tile.add_insect(b)\n    ant.reduce_health(damage)\n    assert bees[0] not in tile.bees\n    assert all(b.health == 20-damage-(3 if damage>=3 else 0) for b in bees[1:])\n\n\ndef wall(m, turns):\n    tile = m.Place(\'gate\')\n    w,b = m.WallAnt(),m.Bee(7)\n    assert (w.food_cost,w.health) == (4,4)\n    tile.add_insect(w)\n    tile.add_insect(b)\n    for _ in range(turns):\n        w.action(state())\n        b.action(state())\n    assert w.health == 4-turns and b.health == 7\n\n\ndef hungry(m, health, wait):\n    tile = m.Place(\'start\')\n    ant = m.HungryAnt()\n    tile.add_insect(ant)\n    tile.add_insect(m.Bee(health))\n    ant.action(state())\n    assert not tile.bees\n    other = m.Bee(health)\n    tile.add_insect(other)\n    for _ in range(wait):\n        ant.action(state())\n    assert bool(tile.bees) == (wait <= 3)\n\n\ndef contain(m, kind, hp):\n    box = m.ContainerAnt(hp)\n    other = getattr(m,kind)()\n    assert not box.can_contain(m.ContainerAnt(1)) and box.can_contain(other)\n    box.store_ant(other)\n    assert box.ant_contained is other and not box.can_contain(m.HarvesterAnt())\n\n\ndef place(m, kind, reverse):\n    tile = m.Place(\'gate\')\n    box = m.ContainerAnt(3)\n    child = getattr(m,kind)()\n    order = [box,child]\n    for ant in reversed(order) if reverse else order:\n        tile.add_insect(ant)\n    assert tile.ant is box and box.ant_contained is child\n    assert child.place is box.place is tile\n    tile.remove_insect(box)\n    assert tile.ant is child\n\n\ndef protect(m, food):\n    tile = m.Place(\'gate\')\n    ant = m.ProtectorAnt()\n    tile.add_insect(ant)\n    tile.add_insect(m.HarvesterAnt())\n    s = state(food)\n    assert (ant.food_cost,ant.health) == (4,2)\n    ant.action(s)\n    assert s.food == food+1\n    ant.reduce_health(2)\n    assert isinstance(tile.ant,m.HarvesterAnt)\n\n\ndef tank(m, count):\n    tile = m.Place(\'gate\')\n    ant = m.TankAnt()\n    assert (ant.food_cost,ant.health) == (6,2)\n    tile.add_insect(ant)\n    tile.add_insect(m.HarvesterAnt())\n    for _ in range(count):\n        tile.add_insect(m.Bee(1))\n    survivor = m.Bee(4)\n    tile.add_insect(survivor)\n    s = state()\n    ant.action(s)\n    assert tile.bees == [survivor] and survivor.health == 3 and s.food == 1\n\n\ndef water(m, kind):\n    tile = m.Water(\'lake\')\n    bee = m.Bee(4)\n    tile.add_insect(bee)\n    ant = getattr(m,kind)()\n    tile.add_insect(ant)\n    assert bee.place is tile\n    assert ant.health <= 0 and tile.ant is None\n\n\ndef scuba(m, distance):\n    places = [m.Water(\'lake\')]\n    for i in range(distance):\n        places.append(m.Place(str(i),places[-1]))\n    bee, ant = m.Bee(5), m.ScubaThrower()\n    places[-1].add_insect(bee)\n    places[0].add_insect(ant)\n    assert places[0].ant is ant and (ant.health,ant.food_cost)==(1,6)\n    ant.action(state())\n    assert bee.health == 4\n\n\ndef boost(m, distance):\n    cells = line(m,distance+2)\n    behind, queen, front = m.ThrowerAnt(), m.QueenAnt(), m.ThrowerAnt()\n    cells[1].add_insect(behind)\n    cells[distance+1].add_insect(queen)\n    cells[-1].add_insect(front)\n    for _ in range(2):\n        queen.action(state())\n        assert behind.damage == 2 and front.damage == 1\n\n\ndef slow(m, start):\n    cells = line(m,10)\n    bee = m.Bee(7)\n    cells[-1].add_insect(bee)\n    m.SlowThrower().throw_at(bee)\n    clock = state()\n    i = 10\n    for t in range(start, start+7):\n        clock.time = t\n        bee.action(clock)\n        i -= int(t%2==0 or t>=start+5)\n        assert bee.place is cells[i]\n\n\ndef scare(m, start):\n    cells = line(m,start+4)\n    bee = m.Bee(7)\n    cells[start].add_insect(bee)\n    m.ScaryThrower().throw_at(bee)\n    clock = state()\n    for clock.time,d in enumerate([1,2,1,0]):\n        bee.action(clock)\n        assert bee.place is cells[start+d]\n\n\ndef ninja(m, count):\n    cells = line(m,1)\n    ant = m.NinjaAnt()\n    cells[1].add_insect(ant)\n    bees = [m.Bee(2) for _ in range(count)]\n    for b in bees:\n        cells[1].add_insect(b)\n    ant.action(state())\n    for b in bees:\n        assert b.health == 1 and not b.blocked()\n        b.action(state())\n        assert b.place is cells[0]\n\n\ndef laser(m, distance, hits):\n    ant = m.LaserAnt()\n    ant.insects_shot = hits\n    assert ant.calculate_damage(distance) == max(0,2-distance/4-hits/16)\n\n\nfor n in range(1,11):\n    case(1, f\'采集 {n} 轮 · 起始食物 {2*n}\', harvest, 2*n, n)\n    case(2, f\'双向连接 · 长度 {n}\', links, n)\n    case(3, f\'目标距离 {n-1} · 排除蜂巢\', target, n-1, \'ThrowerAnt\')\n    for kind in (\'ShortThrower\',\'LongThrower\'):\n        case(4, f\'{kind} · 距离 {n-1}\', target, n-1, kind)\n    for damage in (1,2,3):\n        case(5, f\'同处 {n+1} 只蜜蜂 · 受到 {damage} 点伤害\', fire, damage, n)\n    for wait in (1,3,4):\n        case(7, f\'生命值 {n} · 冷却 {wait} 轮\', hungry, n, wait)\n    case(\'8c\', f\'代为行动与移除 · 食物 {n}\', protect, n)\n    case(9, f\'群体伤害 · 清除 {n} 只\', tank, n)\n    case(11, f\'水中投掷 · 距离 {n-1}\', scuba, n-1)\n    case(12, f\'只加成一次 · 距离 {n}\', boost, n)\n    case(\'ec3\', f\'伤害与通行 · {n} 只蜜蜂\', ninja, n)\n    for hits in (0,1,8,16,32):\n        case(\'ec4\', f\'距离 {n-1} · 已击中 {hits} 次\', laser, n-1, hits)\nfor n in range(1,5):\n    case(6, f\'承受 {n} 次攻击\', wall, n)\n    case(\'ec1\', f\'从第 {n} 轮开始减速\', slow, n)\n    case(\'ec2\', f\'后退两次再前进 · 起点 {n}\', scare, n)\nfor kind in (\'HarvesterAnt\',\'ThrowerAnt\',\'LongThrower\',\'ShortThrower\',\'FireAnt\'):\n    for hp in (1,2,4):\n        case(\'8a\', f\'容器容量 · {kind} · 生命值 {hp}\', contain, kind, hp)\n    for reverse in (False,True):\n        case(\'8b\', f\'{kind} · 容器后放\' if reverse else f\'{kind} · 容器先放\', place, kind, reverse)\n    if kind != \'FireAnt\':\n        case(10, f\'落水与移除 · {kind}\', water, kind)\n', 'ca0986b5fc8e8ecaf0d9f61334d718b82c9863dd0aafb88a16862c5c7678b2ff': '//// MoGrade local tests. Generated by generate_gleam.py.\nimport grader.{question, check}\nimport parser\nimport evaluator.{VInt, VList}\nimport builtins\n\nfn probe(slider, source, expected) {\n  let assert Ok(program) = parser.parse_program(source, builtins.global_frame())\n  assert evaluator.run("draw", [VInt(slider)], program) == Ok(expected)\n}\n\npub fn main() {\n  grader.main([\n    question("q1", 0, [\n      check("q1_001", fn() { probe(0, "fn draw(shape_slider: Int) -> List(Path) {\\nshape_slider\\n}\\n", VInt(0)) }),\n      check("q1_002", fn() { probe(1, "fn draw(shape_slider: Int) -> List(Path) {\\nshape_slider\\n}\\n", VInt(1)) }),\n      check("q1_003", fn() { probe(2, "fn draw(shape_slider: Int) -> List(Path) {\\nshape_slider\\n}\\n", VInt(2)) }),\n      check("q1_004", fn() { probe(3, "fn draw(shape_slider: Int) -> List(Path) {\\nshape_slider\\n}\\n", VInt(3)) }),\n      check("q1_005", fn() { probe(4, "fn draw(shape_slider: Int) -> List(Path) {\\nshape_slider\\n}\\n", VInt(4)) }),\n      check("q1_006", fn() { probe(5, "fn draw(shape_slider: Int) -> List(Path) {\\nshape_slider\\n}\\n", VInt(5)) }),\n      check("q1_007", fn() { probe(6, "fn draw(shape_slider: Int) -> List(Path) {\\nshape_slider\\n}\\n", VInt(6)) }),\n      check("q1_008", fn() { probe(7, "fn draw(shape_slider: Int) -> List(Path) {\\nshape_slider\\n}\\n", VInt(7)) }),\n      check("q1_009", fn() { probe(8, "fn draw(shape_slider: Int) -> List(Path) {\\nshape_slider\\n}\\n", VInt(8)) }),\n      check("q1_010", fn() { probe(9, "fn draw(shape_slider: Int) -> List(Path) {\\nshape_slider\\n}\\n", VInt(9)) }),\n      check("q1_011", fn() { probe(10, "fn draw(shape_slider: Int) -> List(Path) {\\nshape_slider\\n}\\n", VInt(10)) }),\n      check("q1_012", fn() { probe(11, "fn draw(shape_slider: Int) -> List(Path) {\\nshape_slider\\n}\\n", VInt(11)) }),\n      check("q1_013", fn() { probe(12, "fn draw(shape_slider: Int) -> List(Path) {\\nshape_slider\\n}\\n", VInt(12)) }),\n      check("q1_014", fn() { probe(13, "fn draw(shape_slider: Int) -> List(Path) {\\nshape_slider\\n}\\n", VInt(13)) }),\n      check("q1_015", fn() { probe(14, "fn draw(shape_slider: Int) -> List(Path) {\\nshape_slider\\n}\\n", VInt(14)) }),\n      check("q1_016", fn() { probe(15, "fn draw(shape_slider: Int) -> List(Path) {\\nshape_slider\\n}\\n", VInt(15)) }),\n      check("q1_017", fn() { probe(16, "fn draw(shape_slider: Int) -> List(Path) {\\nshape_slider\\n}\\n", VInt(16)) }),\n      check("q1_018", fn() { probe(17, "fn draw(shape_slider: Int) -> List(Path) {\\nshape_slider\\n}\\n", VInt(17)) }),\n      check("q1_019", fn() { probe(18, "fn draw(shape_slider: Int) -> List(Path) {\\nshape_slider\\n}\\n", VInt(18)) }),\n      check("q1_020", fn() { probe(19, "fn draw(shape_slider: Int) -> List(Path) {\\nshape_slider\\n}\\n", VInt(19)) }),\n    ]),\n    question("q2", 0, [\n      check("q2_001", fn() { probe(0, "fn draw(shape_slider: Int) -> List(Path) {\\nabs(0 - abs(0))\\n}\\n", VInt(0)) }),\n      check("q2_002", fn() { probe(1, "fn draw(shape_slider: Int) -> List(Path) {\\nabs(0 - abs(1))\\n}\\n", VInt(1)) }),\n      check("q2_003", fn() { probe(2, "fn draw(shape_slider: Int) -> List(Path) {\\nabs(0 - abs(2))\\n}\\n", VInt(2)) }),\n      check("q2_004", fn() { probe(3, "fn draw(shape_slider: Int) -> List(Path) {\\nabs(0 - abs(3))\\n}\\n", VInt(3)) }),\n      check("q2_005", fn() { probe(4, "fn draw(shape_slider: Int) -> List(Path) {\\nabs(0 - abs(4))\\n}\\n", VInt(4)) }),\n      check("q2_006", fn() { probe(5, "fn draw(shape_slider: Int) -> List(Path) {\\nabs(0 - abs(5))\\n}\\n", VInt(5)) }),\n      check("q2_007", fn() { probe(6, "fn draw(shape_slider: Int) -> List(Path) {\\nabs(0 - abs(6))\\n}\\n", VInt(6)) }),\n      check("q2_008", fn() { probe(7, "fn draw(shape_slider: Int) -> List(Path) {\\nabs(0 - abs(7))\\n}\\n", VInt(7)) }),\n      check("q2_009", fn() { probe(8, "fn draw(shape_slider: Int) -> List(Path) {\\nabs(0 - abs(8))\\n}\\n", VInt(8)) }),\n      check("q2_010", fn() { probe(9, "fn draw(shape_slider: Int) -> List(Path) {\\nabs(0 - abs(9))\\n}\\n", VInt(9)) }),\n      check("q2_011", fn() { probe(10, "fn draw(shape_slider: Int) -> List(Path) {\\nabs(0 - abs(10))\\n}\\n", VInt(10)) }),\n      check("q2_012", fn() { probe(11, "fn draw(shape_slider: Int) -> List(Path) {\\nabs(0 - abs(11))\\n}\\n", VInt(11)) }),\n      check("q2_013", fn() { probe(12, "fn draw(shape_slider: Int) -> List(Path) {\\nabs(0 - abs(12))\\n}\\n", VInt(12)) }),\n      check("q2_014", fn() { probe(13, "fn draw(shape_slider: Int) -> List(Path) {\\nabs(0 - abs(13))\\n}\\n", VInt(13)) }),\n      check("q2_015", fn() { probe(14, "fn draw(shape_slider: Int) -> List(Path) {\\nabs(0 - abs(14))\\n}\\n", VInt(14)) }),\n      check("q2_016", fn() { probe(15, "fn draw(shape_slider: Int) -> List(Path) {\\nabs(0 - abs(15))\\n}\\n", VInt(15)) }),\n      check("q2_017", fn() { probe(16, "fn draw(shape_slider: Int) -> List(Path) {\\nabs(0 - abs(16))\\n}\\n", VInt(16)) }),\n      check("q2_018", fn() { probe(17, "fn draw(shape_slider: Int) -> List(Path) {\\nabs(0 - abs(17))\\n}\\n", VInt(17)) }),\n      check("q2_019", fn() { probe(18, "fn draw(shape_slider: Int) -> List(Path) {\\nabs(0 - abs(18))\\n}\\n", VInt(18)) }),\n      check("q2_020", fn() { probe(19, "fn draw(shape_slider: Int) -> List(Path) {\\nabs(0 - abs(19))\\n}\\n", VInt(19)) }),\n    ]),\n    question("q3", 0, [\n      check("q3_001", fn() { probe(0, "fn draw(shape_slider: Int) -> List(Path) {\\n[0, [1], 0]\\n}\\n", VList([VInt(0), VList([VInt(1)]), VInt(0)])) }),\n      check("q3_002", fn() { probe(1, "fn draw(shape_slider: Int) -> List(Path) {\\n[1, [2], 1]\\n}\\n", VList([VInt(1), VList([VInt(2)]), VInt(1)])) }),\n      check("q3_003", fn() { probe(2, "fn draw(shape_slider: Int) -> List(Path) {\\n[2, [3], 2]\\n}\\n", VList([VInt(2), VList([VInt(3)]), VInt(2)])) }),\n      check("q3_004", fn() { probe(3, "fn draw(shape_slider: Int) -> List(Path) {\\n[3, [4], 3]\\n}\\n", VList([VInt(3), VList([VInt(4)]), VInt(3)])) }),\n      check("q3_005", fn() { probe(4, "fn draw(shape_slider: Int) -> List(Path) {\\n[4, [5], 4]\\n}\\n", VList([VInt(4), VList([VInt(5)]), VInt(4)])) }),\n      check("q3_006", fn() { probe(5, "fn draw(shape_slider: Int) -> List(Path) {\\n[5, [6], 5]\\n}\\n", VList([VInt(5), VList([VInt(6)]), VInt(5)])) }),\n      check("q3_007", fn() { probe(6, "fn draw(shape_slider: Int) -> List(Path) {\\n[6, [7], 6]\\n}\\n", VList([VInt(6), VList([VInt(7)]), VInt(6)])) }),\n      check("q3_008", fn() { probe(7, "fn draw(shape_slider: Int) -> List(Path) {\\n[7, [8], 7]\\n}\\n", VList([VInt(7), VList([VInt(8)]), VInt(7)])) }),\n      check("q3_009", fn() { probe(8, "fn draw(shape_slider: Int) -> List(Path) {\\n[8, [9], 8]\\n}\\n", VList([VInt(8), VList([VInt(9)]), VInt(8)])) }),\n      check("q3_010", fn() { probe(9, "fn draw(shape_slider: Int) -> List(Path) {\\n[9, [10], 9]\\n}\\n", VList([VInt(9), VList([VInt(10)]), VInt(9)])) }),\n      check("q3_011", fn() { probe(10, "fn draw(shape_slider: Int) -> List(Path) {\\n[10, [11], 10]\\n}\\n", VList([VInt(10), VList([VInt(11)]), VInt(10)])) }),\n      check("q3_012", fn() { probe(11, "fn draw(shape_slider: Int) -> List(Path) {\\n[11, [12], 11]\\n}\\n", VList([VInt(11), VList([VInt(12)]), VInt(11)])) }),\n      check("q3_013", fn() { probe(12, "fn draw(shape_slider: Int) -> List(Path) {\\n[12, [13], 12]\\n}\\n", VList([VInt(12), VList([VInt(13)]), VInt(12)])) }),\n      check("q3_014", fn() { probe(13, "fn draw(shape_slider: Int) -> List(Path) {\\n[13, [14], 13]\\n}\\n", VList([VInt(13), VList([VInt(14)]), VInt(13)])) }),\n      check("q3_015", fn() { probe(14, "fn draw(shape_slider: Int) -> List(Path) {\\n[14, [15], 14]\\n}\\n", VList([VInt(14), VList([VInt(15)]), VInt(14)])) }),\n      check("q3_016", fn() { probe(15, "fn draw(shape_slider: Int) -> List(Path) {\\n[15, [16], 15]\\n}\\n", VList([VInt(15), VList([VInt(16)]), VInt(15)])) }),\n      check("q3_017", fn() { probe(16, "fn draw(shape_slider: Int) -> List(Path) {\\n[16, [17], 16]\\n}\\n", VList([VInt(16), VList([VInt(17)]), VInt(16)])) }),\n      check("q3_018", fn() { probe(17, "fn draw(shape_slider: Int) -> List(Path) {\\n[17, [18], 17]\\n}\\n", VList([VInt(17), VList([VInt(18)]), VInt(17)])) }),\n      check("q3_019", fn() { probe(18, "fn draw(shape_slider: Int) -> List(Path) {\\n[18, [19], 18]\\n}\\n", VList([VInt(18), VList([VInt(19)]), VInt(18)])) }),\n      check("q3_020", fn() { probe(19, "fn draw(shape_slider: Int) -> List(Path) {\\n[19, [20], 19]\\n}\\n", VList([VInt(19), VList([VInt(20)]), VInt(19)])) }),\n    ]),\n    question("q4", 0, [\n      check("q4_001", fn() { probe(0, "fn draw(shape_slider: Int) -> List(Path) {\\nlet first = 0\\nlet other = first + 3\\nfirst + other\\n}\\n", VInt(3)) }),\n      check("q4_002", fn() { probe(1, "fn draw(shape_slider: Int) -> List(Path) {\\nlet first = 1\\nlet other = first + 3\\nfirst + other\\n}\\n", VInt(5)) }),\n      check("q4_003", fn() { probe(2, "fn draw(shape_slider: Int) -> List(Path) {\\nlet first = 2\\nlet other = first + 3\\nfirst + other\\n}\\n", VInt(7)) }),\n      check("q4_004", fn() { probe(3, "fn draw(shape_slider: Int) -> List(Path) {\\nlet first = 3\\nlet other = first + 3\\nfirst + other\\n}\\n", VInt(9)) }),\n      check("q4_005", fn() { probe(4, "fn draw(shape_slider: Int) -> List(Path) {\\nlet first = 4\\nlet other = first + 3\\nfirst + other\\n}\\n", VInt(11)) }),\n      check("q4_006", fn() { probe(5, "fn draw(shape_slider: Int) -> List(Path) {\\nlet first = 5\\nlet other = first + 3\\nfirst + other\\n}\\n", VInt(13)) }),\n      check("q4_007", fn() { probe(6, "fn draw(shape_slider: Int) -> List(Path) {\\nlet first = 6\\nlet other = first + 3\\nfirst + other\\n}\\n", VInt(15)) }),\n      check("q4_008", fn() { probe(7, "fn draw(shape_slider: Int) -> List(Path) {\\nlet first = 7\\nlet other = first + 3\\nfirst + other\\n}\\n", VInt(17)) }),\n      check("q4_009", fn() { probe(8, "fn draw(shape_slider: Int) -> List(Path) {\\nlet first = 8\\nlet other = first + 3\\nfirst + other\\n}\\n", VInt(19)) }),\n      check("q4_010", fn() { probe(9, "fn draw(shape_slider: Int) -> List(Path) {\\nlet first = 9\\nlet other = first + 3\\nfirst + other\\n}\\n", VInt(21)) }),\n      check("q4_011", fn() { probe(10, "fn draw(shape_slider: Int) -> List(Path) {\\nlet first = 10\\nlet other = first + 3\\nfirst + other\\n}\\n", VInt(23)) }),\n      check("q4_012", fn() { probe(11, "fn draw(shape_slider: Int) -> List(Path) {\\nlet first = 11\\nlet other = first + 3\\nfirst + other\\n}\\n", VInt(25)) }),\n      check("q4_013", fn() { probe(12, "fn draw(shape_slider: Int) -> List(Path) {\\nlet first = 12\\nlet other = first + 3\\nfirst + other\\n}\\n", VInt(27)) }),\n      check("q4_014", fn() { probe(13, "fn draw(shape_slider: Int) -> List(Path) {\\nlet first = 13\\nlet other = first + 3\\nfirst + other\\n}\\n", VInt(29)) }),\n      check("q4_015", fn() { probe(14, "fn draw(shape_slider: Int) -> List(Path) {\\nlet first = 14\\nlet other = first + 3\\nfirst + other\\n}\\n", VInt(31)) }),\n      check("q4_016", fn() { probe(15, "fn draw(shape_slider: Int) -> List(Path) {\\nlet first = 15\\nlet other = first + 3\\nfirst + other\\n}\\n", VInt(33)) }),\n      check("q4_017", fn() { probe(16, "fn draw(shape_slider: Int) -> List(Path) {\\nlet first = 16\\nlet other = first + 3\\nfirst + other\\n}\\n", VInt(35)) }),\n      check("q4_018", fn() { probe(17, "fn draw(shape_slider: Int) -> List(Path) {\\nlet first = 17\\nlet other = first + 3\\nfirst + other\\n}\\n", VInt(37)) }),\n      check("q4_019", fn() { probe(18, "fn draw(shape_slider: Int) -> List(Path) {\\nlet first = 18\\nlet other = first + 3\\nfirst + other\\n}\\n", VInt(39)) }),\n      check("q4_020", fn() { probe(19, "fn draw(shape_slider: Int) -> List(Path) {\\nlet first = 19\\nlet other = first + 3\\nfirst + other\\n}\\n", VInt(41)) }),\n    ]),\n    question("q5", 0, [\n      check("q5_001", fn() { probe(0, "fn draw(shape_slider: Int) -> List(Path) {\\ncase 0 > 9 {\\nTrue -> 4\\nFalse -> 2\\n}\\n}\\n", VInt(2)) }),\n      check("q5_002", fn() { probe(1, "fn draw(shape_slider: Int) -> List(Path) {\\ncase 1 > 9 {\\nTrue -> 5\\nFalse -> 3\\n}\\n}\\n", VInt(3)) }),\n      check("q5_003", fn() { probe(2, "fn draw(shape_slider: Int) -> List(Path) {\\ncase 2 > 9 {\\nTrue -> 6\\nFalse -> 4\\n}\\n}\\n", VInt(4)) }),\n      check("q5_004", fn() { probe(3, "fn draw(shape_slider: Int) -> List(Path) {\\ncase 3 > 9 {\\nTrue -> 7\\nFalse -> 5\\n}\\n}\\n", VInt(5)) }),\n      check("q5_005", fn() { probe(4, "fn draw(shape_slider: Int) -> List(Path) {\\ncase 4 > 9 {\\nTrue -> 8\\nFalse -> 6\\n}\\n}\\n", VInt(6)) }),\n      check("q5_006", fn() { probe(5, "fn draw(shape_slider: Int) -> List(Path) {\\ncase 5 > 9 {\\nTrue -> 9\\nFalse -> 7\\n}\\n}\\n", VInt(7)) }),\n      check("q5_007", fn() { probe(6, "fn draw(shape_slider: Int) -> List(Path) {\\ncase 6 > 9 {\\nTrue -> 10\\nFalse -> 8\\n}\\n}\\n", VInt(8)) }),\n      check("q5_008", fn() { probe(7, "fn draw(shape_slider: Int) -> List(Path) {\\ncase 7 > 9 {\\nTrue -> 11\\nFalse -> 9\\n}\\n}\\n", VInt(9)) }),\n      check("q5_009", fn() { probe(8, "fn draw(shape_slider: Int) -> List(Path) {\\ncase 8 > 9 {\\nTrue -> 12\\nFalse -> 10\\n}\\n}\\n", VInt(10)) }),\n      check("q5_010", fn() { probe(9, "fn draw(shape_slider: Int) -> List(Path) {\\ncase 9 > 9 {\\nTrue -> 13\\nFalse -> 11\\n}\\n}\\n", VInt(11)) }),\n      check("q5_011", fn() { probe(10, "fn draw(shape_slider: Int) -> List(Path) {\\ncase 10 > 9 {\\nTrue -> 14\\nFalse -> 12\\n}\\n}\\n", VInt(14)) }),\n      check("q5_012", fn() { probe(11, "fn draw(shape_slider: Int) -> List(Path) {\\ncase 11 > 9 {\\nTrue -> 15\\nFalse -> 13\\n}\\n}\\n", VInt(15)) }),\n      check("q5_013", fn() { probe(12, "fn draw(shape_slider: Int) -> List(Path) {\\ncase 12 > 9 {\\nTrue -> 16\\nFalse -> 14\\n}\\n}\\n", VInt(16)) }),\n      check("q5_014", fn() { probe(13, "fn draw(shape_slider: Int) -> List(Path) {\\ncase 13 > 9 {\\nTrue -> 17\\nFalse -> 15\\n}\\n}\\n", VInt(17)) }),\n      check("q5_015", fn() { probe(14, "fn draw(shape_slider: Int) -> List(Path) {\\ncase 14 > 9 {\\nTrue -> 18\\nFalse -> 16\\n}\\n}\\n", VInt(18)) }),\n      check("q5_016", fn() { probe(15, "fn draw(shape_slider: Int) -> List(Path) {\\ncase 15 > 9 {\\nTrue -> 19\\nFalse -> 17\\n}\\n}\\n", VInt(19)) }),\n      check("q5_017", fn() { probe(16, "fn draw(shape_slider: Int) -> List(Path) {\\ncase 16 > 9 {\\nTrue -> 20\\nFalse -> 18\\n}\\n}\\n", VInt(20)) }),\n      check("q5_018", fn() { probe(17, "fn draw(shape_slider: Int) -> List(Path) {\\ncase 17 > 9 {\\nTrue -> 21\\nFalse -> 19\\n}\\n}\\n", VInt(21)) }),\n      check("q5_019", fn() { probe(18, "fn draw(shape_slider: Int) -> List(Path) {\\ncase 18 > 9 {\\nTrue -> 22\\nFalse -> 20\\n}\\n}\\n", VInt(22)) }),\n      check("q5_020", fn() { probe(19, "fn draw(shape_slider: Int) -> List(Path) {\\ncase 19 > 9 {\\nTrue -> 23\\nFalse -> 21\\n}\\n}\\n", VInt(23)) }),\n    ]),\n    question("q6", 0, [\n      check("q6_001", fn() { probe(0, "fn draw(shape_slider: Int) -> List(Path) {\\ncase [0, 1] {\\n[first, ..rest] -> rest\\n_ -> []\\n}\\n}\\n", VList([VInt(1)])) }),\n      check("q6_002", fn() { probe(1, "fn draw(shape_slider: Int) -> List(Path) {\\ncase [1, 2] {\\n[first, ..rest] -> rest\\n_ -> []\\n}\\n}\\n", VList([VInt(2)])) }),\n      check("q6_003", fn() { probe(2, "fn draw(shape_slider: Int) -> List(Path) {\\ncase [2, 3] {\\n[first, ..rest] -> rest\\n_ -> []\\n}\\n}\\n", VList([VInt(3)])) }),\n      check("q6_004", fn() { probe(3, "fn draw(shape_slider: Int) -> List(Path) {\\ncase [3, 4] {\\n[first, ..rest] -> rest\\n_ -> []\\n}\\n}\\n", VList([VInt(4)])) }),\n      check("q6_005", fn() { probe(4, "fn draw(shape_slider: Int) -> List(Path) {\\ncase [4, 5] {\\n[first, ..rest] -> rest\\n_ -> []\\n}\\n}\\n", VList([VInt(5)])) }),\n      check("q6_006", fn() { probe(5, "fn draw(shape_slider: Int) -> List(Path) {\\ncase [5, 6] {\\n[first, ..rest] -> rest\\n_ -> []\\n}\\n}\\n", VList([VInt(6)])) }),\n      check("q6_007", fn() { probe(6, "fn draw(shape_slider: Int) -> List(Path) {\\ncase [6, 7] {\\n[first, ..rest] -> rest\\n_ -> []\\n}\\n}\\n", VList([VInt(7)])) }),\n      check("q6_008", fn() { probe(7, "fn draw(shape_slider: Int) -> List(Path) {\\ncase [7, 8] {\\n[first, ..rest] -> rest\\n_ -> []\\n}\\n}\\n", VList([VInt(8)])) }),\n      check("q6_009", fn() { probe(8, "fn draw(shape_slider: Int) -> List(Path) {\\ncase [8, 9] {\\n[first, ..rest] -> rest\\n_ -> []\\n}\\n}\\n", VList([VInt(9)])) }),\n      check("q6_010", fn() { probe(9, "fn draw(shape_slider: Int) -> List(Path) {\\ncase [9, 10] {\\n[first, ..rest] -> rest\\n_ -> []\\n}\\n}\\n", VList([VInt(10)])) }),\n      check("q6_011", fn() { probe(10, "fn draw(shape_slider: Int) -> List(Path) {\\ncase [10, 11] {\\n[first, ..rest] -> rest\\n_ -> []\\n}\\n}\\n", VList([VInt(11)])) }),\n      check("q6_012", fn() { probe(11, "fn draw(shape_slider: Int) -> List(Path) {\\ncase [11, 12] {\\n[first, ..rest] -> rest\\n_ -> []\\n}\\n}\\n", VList([VInt(12)])) }),\n      check("q6_013", fn() { probe(12, "fn draw(shape_slider: Int) -> List(Path) {\\ncase [12, 13] {\\n[first, ..rest] -> rest\\n_ -> []\\n}\\n}\\n", VList([VInt(13)])) }),\n      check("q6_014", fn() { probe(13, "fn draw(shape_slider: Int) -> List(Path) {\\ncase [13, 14] {\\n[first, ..rest] -> rest\\n_ -> []\\n}\\n}\\n", VList([VInt(14)])) }),\n      check("q6_015", fn() { probe(14, "fn draw(shape_slider: Int) -> List(Path) {\\ncase [14, 15] {\\n[first, ..rest] -> rest\\n_ -> []\\n}\\n}\\n", VList([VInt(15)])) }),\n      check("q6_016", fn() { probe(15, "fn draw(shape_slider: Int) -> List(Path) {\\ncase [15, 16] {\\n[first, ..rest] -> rest\\n_ -> []\\n}\\n}\\n", VList([VInt(16)])) }),\n      check("q6_017", fn() { probe(16, "fn draw(shape_slider: Int) -> List(Path) {\\ncase [16, 17] {\\n[first, ..rest] -> rest\\n_ -> []\\n}\\n}\\n", VList([VInt(17)])) }),\n      check("q6_018", fn() { probe(17, "fn draw(shape_slider: Int) -> List(Path) {\\ncase [17, 18] {\\n[first, ..rest] -> rest\\n_ -> []\\n}\\n}\\n", VList([VInt(18)])) }),\n      check("q6_019", fn() { probe(18, "fn draw(shape_slider: Int) -> List(Path) {\\ncase [18, 19] {\\n[first, ..rest] -> rest\\n_ -> []\\n}\\n}\\n", VList([VInt(19)])) }),\n      check("q6_020", fn() { probe(19, "fn draw(shape_slider: Int) -> List(Path) {\\ncase [19, 20] {\\n[first, ..rest] -> rest\\n_ -> []\\n}\\n}\\n", VList([VInt(20)])) }),\n    ]),\n    question("q7", 0, [\n      check("q7_001", fn() { probe(0, "fn draw(shape_slider: Int) -> List(Path) {\\ncombine(0, 4)\\n}\\nfn combine(x: Int, y: Int) -> Int {\\n x * 3 + y\\n}", VInt(4)) }),\n      check("q7_002", fn() { probe(1, "fn draw(shape_slider: Int) -> List(Path) {\\ncombine(1, 4)\\n}\\nfn combine(x: Int, y: Int) -> Int {\\n x * 3 + y\\n}", VInt(7)) }),\n      check("q7_003", fn() { probe(2, "fn draw(shape_slider: Int) -> List(Path) {\\ncombine(2, 4)\\n}\\nfn combine(x: Int, y: Int) -> Int {\\n x * 3 + y\\n}", VInt(10)) }),\n      check("q7_004", fn() { probe(3, "fn draw(shape_slider: Int) -> List(Path) {\\ncombine(3, 4)\\n}\\nfn combine(x: Int, y: Int) -> Int {\\n x * 3 + y\\n}", VInt(13)) }),\n      check("q7_005", fn() { probe(4, "fn draw(shape_slider: Int) -> List(Path) {\\ncombine(4, 4)\\n}\\nfn combine(x: Int, y: Int) -> Int {\\n x * 3 + y\\n}", VInt(16)) }),\n      check("q7_006", fn() { probe(5, "fn draw(shape_slider: Int) -> List(Path) {\\ncombine(5, 4)\\n}\\nfn combine(x: Int, y: Int) -> Int {\\n x * 3 + y\\n}", VInt(19)) }),\n      check("q7_007", fn() { probe(6, "fn draw(shape_slider: Int) -> List(Path) {\\ncombine(6, 4)\\n}\\nfn combine(x: Int, y: Int) -> Int {\\n x * 3 + y\\n}", VInt(22)) }),\n      check("q7_008", fn() { probe(7, "fn draw(shape_slider: Int) -> List(Path) {\\ncombine(7, 4)\\n}\\nfn combine(x: Int, y: Int) -> Int {\\n x * 3 + y\\n}", VInt(25)) }),\n      check("q7_009", fn() { probe(8, "fn draw(shape_slider: Int) -> List(Path) {\\ncombine(8, 4)\\n}\\nfn combine(x: Int, y: Int) -> Int {\\n x * 3 + y\\n}", VInt(28)) }),\n      check("q7_010", fn() { probe(9, "fn draw(shape_slider: Int) -> List(Path) {\\ncombine(9, 4)\\n}\\nfn combine(x: Int, y: Int) -> Int {\\n x * 3 + y\\n}", VInt(31)) }),\n      check("q7_011", fn() { probe(10, "fn draw(shape_slider: Int) -> List(Path) {\\ncombine(10, 4)\\n}\\nfn combine(x: Int, y: Int) -> Int {\\n x * 3 + y\\n}", VInt(34)) }),\n      check("q7_012", fn() { probe(11, "fn draw(shape_slider: Int) -> List(Path) {\\ncombine(11, 4)\\n}\\nfn combine(x: Int, y: Int) -> Int {\\n x * 3 + y\\n}", VInt(37)) }),\n      check("q7_013", fn() { probe(12, "fn draw(shape_slider: Int) -> List(Path) {\\ncombine(12, 4)\\n}\\nfn combine(x: Int, y: Int) -> Int {\\n x * 3 + y\\n}", VInt(40)) }),\n      check("q7_014", fn() { probe(13, "fn draw(shape_slider: Int) -> List(Path) {\\ncombine(13, 4)\\n}\\nfn combine(x: Int, y: Int) -> Int {\\n x * 3 + y\\n}", VInt(43)) }),\n      check("q7_015", fn() { probe(14, "fn draw(shape_slider: Int) -> List(Path) {\\ncombine(14, 4)\\n}\\nfn combine(x: Int, y: Int) -> Int {\\n x * 3 + y\\n}", VInt(46)) }),\n      check("q7_016", fn() { probe(15, "fn draw(shape_slider: Int) -> List(Path) {\\ncombine(15, 4)\\n}\\nfn combine(x: Int, y: Int) -> Int {\\n x * 3 + y\\n}", VInt(49)) }),\n      check("q7_017", fn() { probe(16, "fn draw(shape_slider: Int) -> List(Path) {\\ncombine(16, 4)\\n}\\nfn combine(x: Int, y: Int) -> Int {\\n x * 3 + y\\n}", VInt(52)) }),\n      check("q7_018", fn() { probe(17, "fn draw(shape_slider: Int) -> List(Path) {\\ncombine(17, 4)\\n}\\nfn combine(x: Int, y: Int) -> Int {\\n x * 3 + y\\n}", VInt(55)) }),\n      check("q7_019", fn() { probe(18, "fn draw(shape_slider: Int) -> List(Path) {\\ncombine(18, 4)\\n}\\nfn combine(x: Int, y: Int) -> Int {\\n x * 3 + y\\n}", VInt(58)) }),\n      check("q7_020", fn() { probe(19, "fn draw(shape_slider: Int) -> List(Path) {\\ncombine(19, 4)\\n}\\nfn combine(x: Int, y: Int) -> Int {\\n x * 3 + y\\n}", VInt(61)) }),\n    ]),\n    question("q8", 0, [\n      check("q8_001", fn() { probe(0, "fn draw(shape_slider: Int) -> List(Path) {\\nlet k = 0\\nlet plus = fn(n) { n + k }\\nplus(3)\\n}\\n", VInt(3)) }),\n      check("q8_002", fn() { probe(1, "fn draw(shape_slider: Int) -> List(Path) {\\nlet k = 1\\nlet plus = fn(n) { n + k }\\nplus(3)\\n}\\n", VInt(4)) }),\n      check("q8_003", fn() { probe(2, "fn draw(shape_slider: Int) -> List(Path) {\\nlet k = 2\\nlet plus = fn(n) { n + k }\\nplus(3)\\n}\\n", VInt(5)) }),\n      check("q8_004", fn() { probe(3, "fn draw(shape_slider: Int) -> List(Path) {\\nlet k = 3\\nlet plus = fn(n) { n + k }\\nplus(3)\\n}\\n", VInt(6)) }),\n      check("q8_005", fn() { probe(4, "fn draw(shape_slider: Int) -> List(Path) {\\nlet k = 4\\nlet plus = fn(n) { n + k }\\nplus(3)\\n}\\n", VInt(7)) }),\n      check("q8_006", fn() { probe(5, "fn draw(shape_slider: Int) -> List(Path) {\\nlet k = 5\\nlet plus = fn(n) { n + k }\\nplus(3)\\n}\\n", VInt(8)) }),\n      check("q8_007", fn() { probe(6, "fn draw(shape_slider: Int) -> List(Path) {\\nlet k = 6\\nlet plus = fn(n) { n + k }\\nplus(3)\\n}\\n", VInt(9)) }),\n      check("q8_008", fn() { probe(7, "fn draw(shape_slider: Int) -> List(Path) {\\nlet k = 7\\nlet plus = fn(n) { n + k }\\nplus(3)\\n}\\n", VInt(10)) }),\n      check("q8_009", fn() { probe(8, "fn draw(shape_slider: Int) -> List(Path) {\\nlet k = 8\\nlet plus = fn(n) { n + k }\\nplus(3)\\n}\\n", VInt(11)) }),\n      check("q8_010", fn() { probe(9, "fn draw(shape_slider: Int) -> List(Path) {\\nlet k = 9\\nlet plus = fn(n) { n + k }\\nplus(3)\\n}\\n", VInt(12)) }),\n      check("q8_011", fn() { probe(10, "fn draw(shape_slider: Int) -> List(Path) {\\nlet k = 10\\nlet plus = fn(n) { n + k }\\nplus(3)\\n}\\n", VInt(13)) }),\n      check("q8_012", fn() { probe(11, "fn draw(shape_slider: Int) -> List(Path) {\\nlet k = 11\\nlet plus = fn(n) { n + k }\\nplus(3)\\n}\\n", VInt(14)) }),\n      check("q8_013", fn() { probe(12, "fn draw(shape_slider: Int) -> List(Path) {\\nlet k = 12\\nlet plus = fn(n) { n + k }\\nplus(3)\\n}\\n", VInt(15)) }),\n      check("q8_014", fn() { probe(13, "fn draw(shape_slider: Int) -> List(Path) {\\nlet k = 13\\nlet plus = fn(n) { n + k }\\nplus(3)\\n}\\n", VInt(16)) }),\n      check("q8_015", fn() { probe(14, "fn draw(shape_slider: Int) -> List(Path) {\\nlet k = 14\\nlet plus = fn(n) { n + k }\\nplus(3)\\n}\\n", VInt(17)) }),\n      check("q8_016", fn() { probe(15, "fn draw(shape_slider: Int) -> List(Path) {\\nlet k = 15\\nlet plus = fn(n) { n + k }\\nplus(3)\\n}\\n", VInt(18)) }),\n      check("q8_017", fn() { probe(16, "fn draw(shape_slider: Int) -> List(Path) {\\nlet k = 16\\nlet plus = fn(n) { n + k }\\nplus(3)\\n}\\n", VInt(19)) }),\n      check("q8_018", fn() { probe(17, "fn draw(shape_slider: Int) -> List(Path) {\\nlet k = 17\\nlet plus = fn(n) { n + k }\\nplus(3)\\n}\\n", VInt(20)) }),\n      check("q8_019", fn() { probe(18, "fn draw(shape_slider: Int) -> List(Path) {\\nlet k = 18\\nlet plus = fn(n) { n + k }\\nplus(3)\\n}\\n", VInt(21)) }),\n      check("q8_020", fn() { probe(19, "fn draw(shape_slider: Int) -> List(Path) {\\nlet k = 19\\nlet plus = fn(n) { n + k }\\nplus(3)\\n}\\n", VInt(22)) }),\n    ]),\n  ])\n}\n'}


class NoRedirect(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *args):
        return None


def api(route, key, payload=None):
    if not re.fullmatch(r'ma_[0-9a-f]{64}', key):
        raise ValueError('请使用 CS 61A 密钥。')
    # Cloudflare rejects urllib's default User-Agent on workers.dev (error 1010).
    req = urllib.request.Request(SITE+'/api/61a/'+route,
        data=json.dumps(payload).encode() if payload else None,
        headers={'Authorization':'Bearer '+key, 'Content-Type':'application/json',
                 'User-Agent':'MoGrade-CLI/1.0 (CS61A)'})
    try:
        with urllib.request.build_opener(NoRedirect).open(req, timeout=20) as res:
            return json.load(res)
    except urllib.error.HTTPError as exc:
        if exc.code == 401:
            raise ValueError('密钥已撤销或失效，运行 python3 mograde.py login 重新登录。') from None
        if exc.code == 403 and b'error code: 1010' in exc.read(256):
            raise ValueError('Cloudflare 拦截了客户端请求（HTTP 403，1010），密钥尚未校验。请更新 mograde.py 后重试。') from None
        raise ValueError(f'MoGrade 请求失败（HTTP {exc.code}），请检查版本或稍后重试。') from None
    except (urllib.error.URLError, TimeoutError):
        raise ValueError('无法连接 MoGrade，请检查网络连接后重试。') from None


def grader_env():
    return {**os.environ, 'PYTHONPATH':str(ROOT/'.grader'), 'PYTEST_ADDOPTS':'',
            'PYTEST_DISABLE_PLUGIN_AUTOLOAD':'1','PYTHONDONTWRITEBYTECODE':'1'}


def run(cmd):
    p = subprocess.run(cmd, cwd=ROOT, timeout=120, text=True, errors='replace',
        stdout=subprocess.PIPE, stderr=subprocess.STDOUT,
        env=grader_env())
    return p.returncode, p.stdout


def remove_generated(path, original):
    # Keep any replacement or edits made while the tests were running.
    if not path.is_symlink() and path.is_file() and path.read_bytes() == original:
        path.unlink()


def check(groups, track, verbose=False):
    with ExitStack() as cleanup:
        if track == 'extra' and EMBEDDED:
            # The single project runner carries its tests. Never replace existing files.
            for name, digest in SPEC['extraFiles'].items():
                path = ROOT/name
                if path.resolve() != path:
                    raise ValueError(f'测试文件路径不是普通路径：{name}')
                content = EMBEDDED[digest].encode('utf8')
                if not path.exists():
                    with path.open('xb') as out:
                        out.write(content)
                    cleanup.callback(remove_generated, path, content)
        return run_checks(groups, track, verbose)


def run_checks(groups, track, verbose):
    if track == 'extra':
        for name, expected in SPEC['extraFiles'].items():
            raw = (ROOT/name).read_bytes().replace(b'\r\n', b'\n')
            if hashlib.sha256(raw).hexdigest() != expected:
                raise ValueError(f'{name} 与版本不符，请从同版作业包恢复加测文件。')
    pending = set()
    interactive = {test: q for q,g in groups.items() if g.get('interactive') for test in g['tests']}
    tests = [case for g in groups.values() for case in g['tests']]
    if SPEC['lang'] == 'Gleam':
        exe = shutil.which('gleam') or str(ROOT.parent/'.tools/gleam')
        selectors = [name for g in groups.values() for name in g['selectors']]
        if HW == 'cs61a-animator-ts' and {'q9', 'q10', 'q11'}.intersection(groups):
            if not (ROOT/'node_modules'/'vitest'/'package.json').is_file():
                raise ValueError('请在 animator-ts 目录运行 npm ci 安装测试依赖。')
        mode = ['test'] if track == 'course' else ['run', '-m', 'mograde_extra']
        rc, log = run([exe, *mode, '--', *selectors])
        rows = [(name, result=='pass') for result, name in
                re.findall(r'^  (pass|FAIL)  (\w+)\s*$', log, re.M)]
        if '    Running ' in log:
            log = log[log.rfind('    Running '):]
    else:
        if sys.version_info < (3, 12):
            raise ValueError('请用 Python 3.12 或更新版本运行。')
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp)/'results.xml'
            rc, log = run([sys.executable,'-m','pytest','-q','--tb=short','-p','no:cacheprovider',
                           '--junitxml='+str(path), *tests])
            if rc not in (0,1) or not path.exists():
                print(log)
                raise ValueError('未能完整执行测试，请先修复语法或环境错误。')
            rows = []
            for node in ET.parse(path).iter('testcase'):
                name = node.get('classname','').replace('.', '/')+'.py::'+node.get('name','')
                skip = node.find('skipped')
                if (name in interactive and skip is not None and node.find('error') is None
                        and 'still has locked examples' in skip.get('message','')):
                    q = interactive[name]
                    pending.add(q)
                    print(f'{q.upper()} 还没答完，本次不计分。先运行 python3 mograde.py unlock {q[1:]}')
                    rows.append((name, None))
                    continue
                if node.find('error') is not None or skip is not None:
                    print(log)
                    raise ValueError('测试发生错误或被跳过，不记录本次成绩。')
                rows.append((name, node.find('failure') is None))
    if sorted(name for name,_ in rows) != sorted(tests) or rc != int(any(ok is False for _,ok in rows)):
        print(log.rstrip())
        raise ValueError('测试项或退出状态不符，未提交。请检查原始文件和测试环境。')
    if rc:
        if track == 'course' or verbose:
            print(log.rstrip())
        else:
            print('\n'.join(log.splitlines()[:18]))
            print('完整失败信息请加 --verbose。')
    scores = dict(rows)
    return {q:[scores[name] for name in g['tests']] for q,g in groups.items() if q not in pending}


def report(groups, results, verbose=False):
    for q, values in results.items():
        g = groups[q]
        print(f"{q.upper()} · {g['title']}   {sum(values)}/{len(values)}")
        labels = g.get('labels') or [x.split('::')[-1] for x in g['tests']]
        details = [(i, name, ok) for i,(name,ok) in enumerate(zip(labels,values),1)
                   if verbose or 'labels' not in g or not ok]
        limit = len(details) if verbose else 8
        for i,name,ok in details[:limit]:
            print('  ✓ 通过' if ok else '  × 未通过', f'#{i:03}', name)
        if len(details)>limit:
            print(f'  另有 {len(details)-limit} 项未通过，追加 --verbose 查看全部。')
    print('合计', sum(map(sum, results.values())), '/', sum(map(len, results.values())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    actions = ['login','logout','test','submit','status']
    if any(g.get('interactive') for g in SPEC['course'].values()):
        actions.append('unlock')
    parser.add_argument('action', choices=actions)
    parser.add_argument('question', nargs='?', help='题号，例如 1 或 q1。省略时测全部必做编程题。')
    parser.add_argument('--extra', action='store_true', help='独立加测')
    parser.add_argument('--all', action='store_true', help='包含选做题')
    parser.add_argument('--verbose', action='store_true', help='显示完整输出与所有检查点')
    args = parser.parse_args()
    track = 'extra' if args.extra else 'course'
    if track not in SPEC:
        parser.error('本作业尚未发布加测。')
    groups = SPEC[track]
    version = SPEC[track+'Version']
    page = '?hw='+HW+'&track='+track
    if args.action == 'logout':
        KEY.unlink(missing_ok=True)
        print('已移除本地密钥。若需要停用所有副本，请在网页撤销。')
        return 0
    if args.action == 'login':
        if not sys.stdin.isatty():
            parser.error('请在交互式终端登录，勿在命令参数中填写密钥。')
        print('请在浏览器用 GitHub 登录，生成 CS 61A 密钥：\n'+SITE+'/'+page+'#key')
        key = getpass.getpass('粘贴密钥并回车（输入隐藏）：').strip()
        api('status'+page, key)
        KEY.parent.mkdir(mode=0o700, parents=True, exist_ok=True)
        with tempfile.NamedTemporaryFile(mode='w', dir=KEY.parent, delete=False) as tmp:
            tmp.write(key)
        os.replace(tmp.name, KEY)
        print('登录成功，CS 61A 全部练习共用此密钥。')
        return 0
    if args.action in ('submit', 'status'):
        if not KEY.is_file() or KEY.is_symlink() or (os.name=='posix' and KEY.stat().st_mode & 0o077):
            raise ValueError('请先运行 python3 mograde.py login。')
        key = KEY.read_text().strip()
        summary = api('status'+page, key)
        if summary['version'] != version:
            raise ValueError('作业版本不一致，请下载最新作业包并保留已写代码。')
        if args.action == 'status':
            best = {s['problem']:s['best'] for s in summary['scores']}
            for q,g in groups.items():
                print(q.upper(), g['title'], best.get(q,'–'), '/', len(g['tests']))
            print(SITE+'/'+page)
            return 0
    if args.question:
        q = args.question.lower()
        if q.isdigit():
            q = 'q'+str(int(q))
        elif not q.startswith('q'):
            q = 'q'+q
        if q not in groups or args.all:
            parser.error('请单独指定编程题号：'+', '.join(groups))
        groups = {q:groups[q]}
    elif not args.all:
        groups = {q:g for q,g in groups.items() if not g['optional']}
    if args.action == 'unlock':
        if track == 'extra':
            parser.error('加测无需解锁，请直接运行 test --extra。')
        if not args.question or not groups[q].get('interactive'):
            parser.error('请指定一道交互题的题号。')
        if sys.version_info < (3, 12):
            parser.error('请用 Python 3.12 或更新版本运行。')
        # Let the original interactive grader read answers directly from the terminal.
        return subprocess.run([sys.executable, '-m', 'pytest', '-p', 'no:cacheprovider',
                               '--unlock', *groups[q]['tests']], cwd=ROOT, env=grader_env()).returncode
    results = check(groups, track, args.verbose)
    if not results:
        print('没有可记录的结果。')
        return 1
    report(groups, results, args.verbose)
    if args.action == 'submit':
        response = api('submit', key, dict(hw=HW,track=track,version=version,results=results))
        if response.get('recorded') != len(results):
            raise ValueError('未确认写入，请用 status 核对。')
        print('本次结果已保存到', SITE+'/'+page+'#history')
    return int(len(results) != len(groups) or not all(all(checks) for checks in results.values()))


if __name__ == '__main__':
    try:
        sys.exit(main())
    except subprocess.TimeoutExpired:
        sys.exit('测试运行超过 120 秒，已停止。未提交。')
    except (OSError, ValueError, ET.ParseError) as exc:
        sys.exit('操作未完成：'+str(exc))
