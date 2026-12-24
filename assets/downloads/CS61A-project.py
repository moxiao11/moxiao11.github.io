"""CS 61A Fall 2026: run public tests locally and record results on MoGrade."""
import argparse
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
    "courseVersion": "cs61a-fa26-hog-course-cfe41411fc68"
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
    "courseVersion": "cs61a-fa26-cats-course-093483a5f3b9"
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
    "courseVersion": "cs61a-fa26-ants-course-21f9ba4fb6f8"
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
    "courseVersion": "cs61a-fa26-animator-course-34f8b4d1c328"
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
    "courseVersion": "cs61a-fa26-animator-ts-course-af1c538e70e7"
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


def check(groups, track, verbose=False):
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
