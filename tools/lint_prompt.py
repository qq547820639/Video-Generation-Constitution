#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
宪法提示词 Lint 工具｜Video Generation Constitution V2.1
========================================================

对最终提示词（或其草稿）做机器可执行的规则检查，对应宪法 PART K 门 2（条件竞争检查）
中可程序化的子集。自然语言自查无法替代；本工具负责机械违规的零漏检。

用法:
    python3 tools/lint_prompt.py <prompt 文件路径> [--format table|json]
    cat prompt.txt | python3 tools/lint_prompt.py --format json

退出码: 0 = 通过（可有 warnings）, 1 = 存在 fail 级问题, 2 = 用法/读取错误

规则集（与宪法条款对应）:
    R1  temporal-slicing   禁止"第X秒"式时间切片作为组织轴          [PART D.1]
    R2  negative-density   负面词密度过高（把模型推向保守化）        [PART L-11]
    R3  abstract-goal      抽象目标词未宪法化（好看/炸裂/电影感…）   [PART B.1]
    R4  action-list        动作名词列表而非因果链                   [PART D.2]
    R5  triple-load        主体×摄影×背景三重复杂度同时满载         [PART L-8]
    R6  bilingual          未指定目标模型时缺双语并列               [PART G.2]
    R7  guardrail-flood    no-型英文护栏 ≥10 项                     [PART I.K]
    R8  terminal-missing   缺终止状态信号                           [PART B.2]
    R9  bpm-only           音乐只写 BPM 无节拍-动作映射              [PART E.4]
    R10 commercial-space  商业类任务缺留白/安全区说明               [PART I.N]
"""

import argparse
import json
import re
import sys
import unicodedata

# ---------------------------------------------------------------- 规则配置

NEGATIVE_PATTERNS_ZH = ["不要", "不得", "禁止", "避免", "不许", "不能出现", "严禁"]
NEGATIVE_PATTERN_EN = re.compile(r"\b(?:no|not|without|never|avoid|prevent)\b", re.IGNORECASE)

ABSTRACT_GOALS = ["好看", "炸裂", "高级感", "电影感", "有氛围", "有质感", "性感",
                  "cinematic feel", "looks amazing", "beautiful lighting"]

ACTION_LIST_SPLIT = re.compile(r"[、,，]")
MOTION_WORDS = ["蹬", "重心", "带动", "继承", "顺势", "发力", "惯性", "传递",
                "承重", "压缩", "释放", "动力", "inherits", "momentum", "propagat"]

CAMERA_COMPLEX = ["环绕", "orbit", "快速推", "快速拉", "tracking", "跟拍", "摇移",
                  "甩镜", "crane", "dolly zoom", "飞行镜头"]
SUBJECT_COMPLEX = ["旋转", "跳跃", "打斗", "空翻", "转身", "翻滚", "高速", "spin", "flip", "backflip"]
BACKGROUND_COMPLEX = ["人群", "霓虹", "车水马龙", "繁华", "细节丰富", "crowd", "neon", "bustling"]

TERMINAL_SIGNALS = ["最终", "最后", "结尾", "定格", "落在", "收在", "结束于",
                    "ends with", "finally", "terminal state", "last frame", "定格于"]
BEAT_SIGNALS = ["kick", "bass", "重音", "节拍", "拍点", "beat", "映射", "mapping",
                "accent", "dropout", "break"]
COMMERCIAL_SIGNALS = ["产品", "品牌", "广告", "种草", "带货", "tvc", "product", "brand", "advert"]
WHITESPACE_SIGNALS = ["logo", "logo留白", "字幕", "留白", "安全区", "贴条",
                      "safe area", "negative space", "标题空间"]

TEMPORAL_SLICE = re.compile(r"第\s*\d+\s*秒|\b(?:at|by)\s+\d+\s*(?:s|sec|second)\b|\d+\s*秒(?:时|处|开始|开始时)")


def _count_negatives(text: str):
    zh = sum(text.count(p) for p in NEGATIVE_PATTERNS_ZH)
    en = len(NEGATIVE_PATTERN_EN.findall(text))
    return zh + en


def _len_cn_words(text: str) -> int:
    """近似长度：CJK 字符按 1 计，拉丁词按 1 计。"""
    cjk = sum(1 for ch in text if unicodedata.east_asian_width(ch) in ("W", "F"))
    latin = len(re.findall(r"[A-Za-z]+", text))
    return cjk + latin


# ---------------------------------------------------------------- 规则实现

def check_temporal_slicing(text, issues):
    hits = [m.group(0) for m in TEMPORAL_SLICE.finditer(text)]
    if hits:
        issues.append(("fail", "R1", "temporal-slicing",
                       f"检测到 {len(hits)} 处时间切片用语（如 {hits[:3]}）。"
                       f"Phrase 必须由事件驱动，时间戳只能是属性（宪法 PART D.1）"))


def check_negative_density(text, issues):
    n = _count_negatives(text)
    total = max(_len_cn_words(text), 1)
    if n >= 20:
        issues.append(("fail", "R2", "negative-density",
                       f"负面词 {n} 处（密度 {n/total:.0%}）——模型会被推向保守静止。改写为正向行为（宪法 PART L-11）"))
    elif n >= 10:
        issues.append(("warn", "R2", "negative-density",
                       f"负面词 {n} 处偏多，建议正向化改写，仅保留 3-8 项真护栏（宪法 PART I.K）"))


def check_abstract_goals(text, issues):
    hits = [w for w in ABSTRACT_GOALS if w.lower() in text.lower()]
    if hits:
        issues.append(("warn", "R3", "abstract-goal",
                       f"出现抽象目标词 {hits[:4]}，未转化为可观察标准（宪法 PART B.1）。若仅出现在'成功标准转化后'的上下文可忽略本条"))


def check_action_list(text, issues):
    # 找顿号/逗号连接的 ≥4 段短动作短语，且整段无动力/继承词汇
    for chunk in re.split(r"[。；;\n]", text):
        parts = [p.strip() for p in ACTION_LIST_SPLIT.split(chunk)]
        short_actions = [p for p in parts if 0 < len(p) <= 8]
        if len(parts) >= 5 and len(short_actions) >= 4:
            joined = chunk
            if not any(w in joined for w in MOTION_WORDS):
                issues.append(("fail", "R4", "action-list",
                               f"疑似动作名词列表（无动力/继承词）：'{chunk[:60]}…'。必须改写为因果动作链（宪法 PART D.2 / L-4）"))
                break


def check_triple_load(text, issues):
    low = text.lower()
    cam = any(w in low for w in CAMERA_COMPLEX)
    sub = any(w in low for w in SUBJECT_COMPLEX)
    bkg = any(w in low for w in BACKGROUND_COMPLEX)
    if cam and sub and bkg:
        issues.append(("warn", "R5", "triple-load",
                       "主体、摄影机、背景复杂度词同时出现——三重满载是最高风险组合，须错峰或减载（宪法 PART L-8）"))


def check_bilingual(text, issues):
    has_en = len(re.findall(r"[A-Za-z]{3,}", text)) >= 40
    has_zh = sum(1 for ch in text if unicodedata.east_asian_width(ch) in ("W", "F")) >= 60
    if has_zh and not has_en:
        issues.append(("warn", "R6", "bilingual",
                       "仅中文提示词：未指定目标模型时应双语并列输出（宪法 PART G.2 / I.K）"))
    elif has_en and not has_zh:
        issues.append(("info", "R6", "bilingual",
                       "仅英文提示词：投放到国内模型（可灵/即梦/海螺）需补中文版（宪法 PART G.2）"))


def check_guardrail_flood(text, issues):
    hits = re.findall(r"\bno\s+[a-z][a-z\s-]{2,30}", text, re.IGNORECASE)
    if len(hits) >= 10:
        issues.append(("warn", "R7", "guardrail-flood",
                       f"'no ...' 型护栏 {len(hits)} 项，超出 3-8 项上限（宪法 PART I.K / L-11）"))


def check_terminal_missing(text, issues):
    if not any(w in text.lower() for w in TERMINAL_SIGNALS):
        issues.append(("fail", "R8", "terminal-missing",
                       "未发现终止状态信号（最终/最后/定格/落到…）。视频必须明确落到什么状态（宪法 PART B.2 / 门2-12）"))


def check_bpm_only(text, issues):
    if re.search(r"\bBPM\b|\d+\s*bpm", text, re.IGNORECASE):
        if not any(w in text.lower() for w in BEAT_SIGNALS):
            issues.append(("warn", "R9", "bpm-only",
                           "音乐只有 BPM 无节拍-动作映射：关键音乐事件须映射关键动作（宪法 PART E.4 / L-10）"))


def check_commercial_space(text, issues):
    low = text.lower()
    if any(w in low for w in COMMERCIAL_SIGNALS):
        if not any(w in low for w in WHITESPACE_SIGNALS):
            issues.append(("info", "R10", "commercial-space",
                           "商业类任务未见 Logo/字幕留白说明，须为品牌要素预留视觉空间（宪法 PART I.N）"))


RULES = [
    check_temporal_slicing,
    check_negative_density,
    check_abstract_goals,
    check_action_list,
    check_triple_load,
    check_bilingual,
    check_guardrail_flood,
    check_terminal_missing,
    check_bpm_only,
    check_commercial_space,
]

SEVERITY_ORDER = {"fail": 0, "warn": 1, "info": 2}


def lint(text: str):
    issues = []
    for rule in RULES:
        try:
            rule(text, issues)
        except Exception as exc:  # 单条规则异常不阻断整体
            issues.append(("warn", "??", "rule-error", f"规则执行异常: {exc}"))
    issues.sort(key=lambda x: SEVERITY_ORDER.get(x[0], 3))
    has_fail = any(s == "fail" for s, *_ in issues)
    summary = {
        "verdict": "FAIL" if has_fail else "PASS",
        "fail_count": sum(1 for s, *_ in issues if s == "fail"),
        "warn_count": sum(1 for s, *_ in issues if s == "warn"),
        "info_count": sum(1 for s, *_ in issues if s == "info"),
        "issues": [
            {"severity": s, "rule": r, "name": n, "message": m} for s, r, n, m in issues
        ],
    }
    return summary


def main(argv):
    parser = argparse.ArgumentParser(description="宪法提示词 Lint 工具 V2.1")
    parser.add_argument("path", nargs="?", help="提示词文件路径；缺省则读 stdin")
    parser.add_argument("--format", choices=["table", "json"], default="table")
    args = parser.parse_args(argv)

    if args.path:
        try:
            with open(args.path, "r", encoding="utf-8") as f:
                text = f.read()
        except OSError as exc:
            print(f"错误：无法读取文件 {args.path}: {exc}", file=sys.stderr)
            return 2
    else:
        if sys.stdin.isatty():
            parser.print_help(sys.stderr)
            return 2
        text = sys.stdin.read()

    if not text.strip():
        print("错误：输入为空", file=sys.stderr)
        return 2

    result = lint(text)

    if args.format == "json":
        print(json.dumps(result, ensure_ascii=False, indent=2))
    else:
        status = {"FAIL": "✗ 未通过", "PASS": "✓ 通过"}[result["verdict"]]
        print(f"宪法 Lint 结果：{status}  "
              f"(fail={result['fail_count']} warn={result['warn_count']} info={result['info_count']})")
        if result["issues"]:
            print("-" * 72)
            for it in result["issues"]:
                icon = {"fail": "[✗]", "warn": "[!]", "info": "[i]"}[it["severity"]]
                print(f"{icon} {it['rule']} {it['name']}: {it['message']}")
        print("-" * 72)
        print("规则集与条款映射见 tools/lint_prompt.py 文档头。自然语言自查（PART K 门 2/门 3）仍需人工执行。")

    return 1 if result["verdict"] == "FAIL" else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
