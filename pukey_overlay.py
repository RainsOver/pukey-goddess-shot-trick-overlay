# -*- coding: utf-8 -*-
"""
PUKEY GODDESS SHOT TRICK 辅助浮窗（酒诡助手）
=================================================
数据来源：UE4SS 插件 ue4ss/Mods/PukeyBridge 每 0.4 秒写入的
          %TEMP%\\pukey_overlay_state.json
功能：
  * 贴游戏窗口右侧（空间不足时自动贴内侧）
  * 显示双方醉意/上限
  * 选杯阶段显示三杯真实度数、喝下结果、爆醉判定、恶魔喝了会怎样
  * 选酒组合阶段显示组合奖励估算
  * 恶魔改规则时提示当前规则
  * 手牌可用性与使用建议
热键：
  F9        显示 / 隐藏浮窗
  Ctrl+F9   切换鼠标穿透（默认穿透，不挡操作）
  Ctrl+F10  退出浮窗
"""

import ctypes
import ctypes.wintypes as wt
import json
import os
import sys
import tempfile
import time
import tkinter as tk
import tkinter.font as tkfont

# ------------------------------------------------------------------ 配置
STATE_PATH = os.path.join(tempfile.gettempdir(), "pukey_overlay_state.json")
BASE_DIR = os.path.dirname(os.path.abspath(sys.executable if getattr(sys, "frozen", False) else __file__))
CONFIG_PATH = os.path.join(BASE_DIR, "overlay_config.json")
GAME_PROCESS = "PUKEY_GODDESS_SHOT_TRICK-Win64-Shipping.exe"
VERSION = "v1.8.9"
WIDTH = 392
MIN_WIDTH = 260
MAX_WIDTH = 560


def default_scale():
    """按屏幕分辨率估算合适的默认缩放（1080p 约 0.8，1440p/4K 1.0）"""
    try:
        sw = user32.GetSystemMetrics(0)
        sh = user32.GetSystemMetrics(1)
        s = min(sw / 2560.0, sh / 1440.0)
        return round(max(0.8, min(1.0, s)), 2)
    except Exception:
        return 1.0
MARGIN = 12
BG = "#140b13"
BG2 = "#1e1019"
FG = "#f3d7e6"
DIM = "#9b7f90"
ACCENT = "#ff2e88"
GOOD = "#59e39a"
WARN = "#ffc061"
BAD = "#ff5566"
BUST_ON_EQUAL = True       # 醉意 + 度数 >= 上限 即爆醉（本作规则）

# ------------------------------------------------------------------ 语言
LANG = "zh"                 # 生效语言：zh / en / 外部语言文件代码
LANG_STRINGS = {}
LANG_CARDS = {}
LANG_RULES = {}
LANG_ENDINGS = {}
LANG_DRINKS = {}
LANG_SOULS = {}
LANG_NAME = {"zh": "中文", "en": "English"}
LANG_DIR = os.path.join(BASE_DIR, "lang")
LANG_DETECT = {}
_DETECT_CACHE = {}

EN_MAP = {
    "选杯": "Glasses",
    "选酒组合": "Lock-in",
    "改规则": "Rule change",
    "探索/剧情": "Explore / Story",
    "等待": "Waiting",
    "玩家": "Player",
    "恶魔": "Femme",
    "手牌建议": "Hand advice",
    "弃": "Discard",
    "留": "Keep",
    "可弃": "Can discard",
    "左": "Left",
    "中": "Middle",
    "右": "Right",
    "开": "On",
    "关（随机模式）": "Off (Random)",
    "（爆醉！）": " (BUST!)",
    "度数未知": "ABV hidden",
    "酒杯（真实度数 / 喝下结果）": "Glasses (true ABV / outcome)",
    "酒杯（随机模式：位置未知）": "Glasses (Random mode: positions hidden)",
    "选杯（点酒杯）": "Pick a glass",
    "当前不在对局中（酒吧探索 / 剧情过场）": "Not in a match (bar / story)",
    "浮窗已给真值；仅作「未开封酒杯」前置或叠卡用": "The overlay shows true values; only for face-down setups or stacking",
    "可选：两杯都低，窗口安全": "Optional: both other glasses are low, safe window",
    "慎用：可能连喝两杯，注意上限": "Careful: may drink two glasses; watch your max",
    "推荐：接近上限，降醉意保命（上限会永久-3）": "Recommended: near max, cool down to survive (max -3 forever)",
    "暂不需要，可留着应急": "Not needed now; keep for emergencies",
    "推荐：把醉意甩给她，可能直接超醉": "Recommended: dump your intoxication on her, likely Overkill",
    "斩杀或保命用": "For finishing or saving yourself",
    "推荐：这轮必爆，直接跳过饮酒": "Recommended: this round busts you, skip the drink",
    "危险轮保命用": "For surviving dangerous rounds",
    "赌狗卡：变水或烈酒，配合浮窗真值决定": "Gamble card: Water or Hellspirytus; decide with true values",
    "酒杯组合不理想时重抽": "Reroll when the combo is bad",
    "干扰选杯 / 逼对手多喝": "Disrupt glass picks / force her to drink more",
    "强化卡（被动）": "Passive upgrade",
    "自我亵渎：本局用满 3 次冷静（上限会永久 -3×3）": "Self-Pollution: use Cool Off 3 times this match (max -3×3 permanently)",
    "必留：用来把醉意甩给她，做超醉 / 女神碎片收尾": "Keep: dump intoxication on her for Overkill / Goddess Fragment",
    "可先囤自己的醉意，再用呕吐之吻一次性甩给她": "Bank your intoxication, then dump it with Pukey Kiss",
    "这条路线要输：不建议用（会救玩家或转移醉意）": "This route wants a loss: don't use (it saves the player or moves intoxication)",
    "效果未收录": "Effect not catalogued",
    "规则效果见游戏内说明": "See the in-game description",
    "钥匙": "Keys",
    "画作": "Paintings",
    "结局": "Endings",
    "金币": "Coins",
    "目标": "Goal",
    "度数透视": "ABV peek",
    "语言": "Language",
    "酒诡助手": "PukeyOverlay",
}


def normalize_lang(code):
    c = str(code or "").strip().replace("_", "-")
    low = c.lower()
    if low.startswith("zh"):
        return "zh"
    if low.startswith("en"):
        return "en"
    return c


def available_langs():
    out = ["zh", "en"]
    try:
        for fn in sorted(os.listdir(LANG_DIR)):
            if fn.lower().endswith(".json"):
                code = normalize_lang(fn[:-5])
                if code and code not in out:
                    out.append(code)
    except Exception:
        pass
    return out


def lang_display_name(code):
    return LANG_NAME.get(code, code)


def lang_file_path(code):
    for cand in (code, code.split("-")[0]):
        p = os.path.join(LANG_DIR, cand + ".json")
        if os.path.exists(p):
            return p
    return ""


def lang_detect_strings(code):
    """语言文件里可选的 detect 列表：用游戏内卡/酒名判断当前语言"""
    if code in _DETECT_CACHE:
        return _DETECT_CACHE[code]
    out = []
    p = lang_file_path(code)
    if p:
        try:
            with open(p, "r", encoding="utf-8-sig") as f:
                data = json.load(f) or {}
            det = data.get("detect")
            if isinstance(det, list):
                out = [str(x) for x in det if x]
        except Exception:
            out = []
    _DETECT_CACHE[code] = out
    return out


def detect_lang_from_state(d):
    if not d:
        return ""
    names = set()
    for key in ("cards", "glasses", "bottles"):
        for item in (d.get(key) or []):
            if isinstance(item, dict) and item.get("name"):
                names.add(item["name"])
    if not names:
        return ""
    for code in available_langs()[2:]:
        det = lang_detect_strings(code)
        if det and any(x in names for x in det):
            return code
    return ""


def load_lang(code):
    """加载语言：zh 内置中文，en 内置英文，其它读 lang/<code>.json（缺失回退英文）"""
    global LANG, LANG_STRINGS, LANG_CARDS, LANG_RULES, LANG_ENDINGS, LANG_DRINKS, LANG_SOULS
    code = normalize_lang(code) or "zh"
    if code not in ("zh", "en") and not lang_file_path(code):
        code = "en"
    LANG = code
    LANG_STRINGS, LANG_CARDS, LANG_RULES, LANG_ENDINGS, LANG_DRINKS, LANG_SOULS = {}, {}, {}, {}, {}, {}
    if code in ("zh", "en"):
        return
    try:
        with open(lang_file_path(code), "r", encoding="utf-8-sig") as f:
            data = json.load(f) or {}
    except Exception:
        data = {}
    LANG_STRINGS = data.get("strings") or {}
    LANG_CARDS = data.get("cards") or {}
    LANG_RULES = data.get("rules") or {}
    LANG_ENDINGS = data.get("endings") or {}
    LANG_DRINKS = data.get("drinks") or {}
    LANG_SOULS = data.get("souls") or {}
    if isinstance(data.get("name"), str):
        LANG_NAME[code] = data["name"]


def T(zh, en):
    if LANG == "zh":
        return zh
    if LANG == "en":
        return en
    val = LANG_STRINGS.get(zh)
    if val is None and zh == "玩家":
        # 兼容旧语言包里的「你」条目
        val = LANG_STRINGS.get("你")
    return val if val is not None else en


POS_EN = {"左": "Left", "中": "Middle", "右": "Right"}


def pos_txt(p):
    if LANG == "zh":
        return p
    if LANG == "en":
        return POS_EN.get(p, p)
    return LANG_STRINGS.get(p, POS_EN.get(p, p))


def drink_txt(n):
    if LANG == "zh":
        return n
    if LANG == "en":
        return DRINK_CN2EN.get(n, n)
    return LANG_DRINKS.get(n, DRINK_CN2EN.get(n, n))


CARD_ID_BY_ZH = None


def card_txt(n):
    global CARD_ID_BY_ZH
    if LANG == "zh":
        return n
    if LANG == "en":
        return CARD_ZH2EN.get(n, n)
    if CARD_ID_BY_ZH is None:
        CARD_ID_BY_ZH = {v[0]: k for k, v in CARD_INFO.items()}
    cid = CARD_ID_BY_ZH.get(n)
    ent = LANG_CARDS.get(str(cid)) if cid is not None else None
    if isinstance(ent, dict) and ent.get("name"):
        return ent["name"]
    if isinstance(ent, list) and ent:
        return ent[0]
    return CARD_ZH2EN.get(n, n)


SOUL_EN = {
    "傲慢之魂Ⅰ": "Pride Soul I", "怠惰之魂Ⅰ": "Sloth Soul I",
    "色欲之魂Ⅰ": "Lust Soul I", "贪婪之魂Ⅰ": "Greed Soul I",
    "愤怒之魂Ⅰ": "Wrath Soul I", "嫉妒之魂Ⅰ": "Envy Soul I",
    "暴食之魂Ⅰ": "Gluttony Soul I",
}


def soul_txt(s):
    if LANG == "zh":
        return s
    if LANG == "en":
        return SOUL_EN.get(s, s)
    return LANG_SOULS.get(s, SOUL_EN.get(s, s))


def card_info(cid, fallback=None):
    ent = CARD_INFO.get(cid)
    if LANG == "zh":
        if ent:
            return ent[0], ent[1]
        return fallback or f"#{cid}", T("效果未收录", "Effect not catalogued")
    if LANG == "en":
        if ent:
            return ent[2], ent[3]
        return fallback or f"#{cid}", "Effect not catalogued"
    lc = LANG_CARDS.get(str(cid))
    if isinstance(lc, dict):
        return (lc.get("name") or (ent[2] if ent else fallback or f"#{cid}"),
                lc.get("desc") or (ent[3] if ent else ""))
    if isinstance(lc, list) and len(lc) >= 2:
        return lc[0], lc[1]
    if ent:
        return ent[2], ent[3]
    return fallback or f"#{cid}", "Effect not catalogued"


def ending_view(goal):
    """某个结局在当前语言下的 name/type/hint/steps"""
    if LANG == "zh":
        return {"name": goal["name"], "type": goal["type"], "hint": goal["hint"],
                "steps": goal.get("steps", [])}
    base = dict(ENDING_EN.get(goal["key"], {}))
    if LANG != "en":
        extra = LANG_ENDINGS.get(goal["key"])
        if isinstance(extra, dict):
            base.update(extra)
    return base


def rule_view(rule):
    """某个梵诡在当前语言下的 (name, desc)"""
    if rule is None:
        return None, T("规则未收录，请以游戏内说明为准", "Rule not catalogued; see the in-game description")
    if LANG == "zh":
        return rule["name"], rule["desc"]
    en = RULE_EN.get(rule["name"], (rule["name"], rule["desc"]))
    if LANG == "en":
        return en
    lr = LANG_RULES.get(rule["name"])
    if isinstance(lr, dict):
        return lr.get("name") or en[0], lr.get("desc") or en[1]
    if isinstance(lr, list) and len(lr) >= 2:
        return lr[0], lr[1]
    return en


def tr(s):
    if LANG == "zh":
        return s
    if LANG == "en":
        return EN_MAP.get(s, s)
    return LANG_STRINGS.get(s, EN_MAP.get(s, s))


def detect_game_lang():
    try:
        hwnd = find_game_window()
        if hwnd:
            buf = ctypes.create_unicode_buffer(256)
            user32.GetWindowTextW(wt.HWND(hwnd), buf, 256)
            title = buf.value
            if "Drunken" in title:
                return "en"
            if "酒" in title:
                return "zh"
    except Exception:
        pass
    try:
        import locale
        code = (locale.getdefaultlocale()[0] or "").lower()
        return "zh" if code.startswith("zh") else "en"
    except Exception:
        return "zh"


def choose_lang(cfg_lang, game_lang=None, state=None):
    """用户设置优先；auto 时按游戏语言：中文→中文，其它→有语言文件用它，否则英文"""
    if cfg_lang and cfg_lang not in ("auto", ""):
        return normalize_lang(cfg_lang)
    code = normalize_lang(game_lang) or ""
    if not code:
        code = detect_lang_from_state(state) or detect_game_lang()
    if code == "zh":
        return "zh"
    if code == "en":
        return "en"
    if lang_file_path(code):
        return code
    return "en"


def init_lang(cfg):
    load_lang(choose_lang((cfg or {}).get("lang")))



CARD_INFO = {
    1: ("查验", "辨认一只酒杯里酒的种类", "Check", "Reveals the contents of a glass."),
    2: ("双杯双饮", "选定 2 杯酒饮用", "Double-Fist", "Pick two glasses to drink."),
    3: ("冷静", "醉意 -8，但醉意上限永久 -3", "Cool Off", "Intoxication -8, max intoxication permanently -3."),
    4: ("恶魔的祝福", "让一杯酒的度数翻倍", "Demon's Blessing", "Doubles one glass's ABV."),
    5: ("错乱之钟", "让恶魔一次喝两杯", "Bell of Confusion", "Makes Femme drink two glasses."),
    6: ("碎杯破局", "打碎酒杯，跳过本轮饮酒", "Breakthrough", "Smashes a glass so you skip this round's drink."),
    7: ("兴奋剂", "获得恶魔之肝，降低醉意增长", "Doping", "Gain Demon's Liver, reducing intoxication gain."),
    8: ("天堂地狱", "把一杯酒变成水或地狱生命之水", "Heaven or Hell", "Coin flip: turn a glass into Water or Hellspirytus."),
    9: ("呕吐之吻", "把自身醉意转移给对方", "Pukey Kiss", "Transfers your intoxication to Femme."),
    10: ("重置一饮", "把手牌换成随机新牌", "Resetting Shot", "Replaces your hand with random cards."),
    101: ("恶魔之肝 Lv.1", "被动：降低醉意增长", "Demon's Liver Lv. 1", "Passive: reduces intoxication gain."),
    102: ("恶魔之肝 Lv.2", "被动：降低醉意增长", "Demon's Liver Lv. 2", "Passive: reduces intoxication gain."),
    103: ("恶魔之肝 Lv.3", "被动：降低醉意增长", "Demon's Liver Lv. 3", "Passive: reduces intoxication gain."),
    104: ("恶魔之肝 MAX", "被动：降低醉意增长", "Demon's Liver MAX", "Passive: reduces intoxication gain."),
    201: ("烂醉 Lv.1", "负面：喝酒时醉意 +2", "Bad Buzz Lv. 1", "Bad card: drinks give +2 intoxication."),
    202: ("烂醉 Lv.2", "负面：喝酒时醉意 +2", "Bad Buzz Lv. 2", "Bad card: drinks give +2 intoxication."),
    203: ("烂醉 Lv.3", "负面：喝酒时醉意 +2", "Bad Buzz Lv. 3", "Bad card: drinks give +2 intoxication."),
    204: ("烂醉 MAX", "负面：喝酒时醉意 +2", "Bad Buzz MAX", "Bad card: drinks give +2 intoxication."),
}

FAMRULE_INFO = {
    "脑雾": "使用酒证卡所需醉酒度 +20",
    "双倍": "硬币增减倍率变化",
}
FAMRULE_INFO_EN = {
    "脑雾": "Cards need 20 more intoxication to use",
    "双倍": "Coin gain/spend multiplier changes",
}

# 官方英文（游戏内 FText 实测）：酒 → 卡
DRINK_CN2EN = {
    "路西法苦艾酒": "Lucifabsinthe", "贝尔芬格蜂蜜酒": "Belphemead",
    "阿斯莫德杏仁酒": "Asmoretto", "玛门君度": "Mammotreau",
    "撒旦伏特加": "Satavodka", "利维坦阿夸维特": "Leviavit",
    "别西卜波本": "Beelzebourbon", "地狱之口": "Hellmouth",
    "地狱龙舌兰": "Hellquila", "地狱生命之水": "Hellspirytus",
    "地狱烈酒": "Hellspirytus",
    "水": "Water", "阿斯塔龙舌兰": "Astaquila", "阿斯塔奎拉": "Astaquila",
    "地狱味美思": "Hellmouth",
}

CARD_ZH2EN = {v[0]: v[2] for v in CARD_INFO.values()}
CARD_ZH2EN.update({"烂醉 Lv.1": "Bad Buzz Lv. 1", "烂醉 Lv.2": "Bad Buzz Lv. 2",
                   "烂醉 Lv.3": "Bad Buzz Lv. 3", "烂醉 MAX": "Bad Buzz MAX",
                   "坏嗡嗡 Lv.1": "Bad Buzz Lv. 1", "坏嗡嗡 Lv.2": "Bad Buzz Lv. 2",
                   "坏嗡嗡 Lv.3": "Bad Buzz Lv. 3", "坏嗡嗡 MAX": "Bad Buzz MAX",
                   "恶魔之肝 Lv.1": "Demon's Liver Lv. 1", "恶魔之肝 Lv.2": "Demon's Liver Lv. 2",
                   "恶魔之肝 Lv.3": "Demon's Liver Lv. 3", "恶魔之肝 MAX": "Demon's Liver MAX"})

RULE_EN = {
    "双倍": ("Double", "ABV ×2 and coins ×2; Femme's next rule comes faster."),
    "三倍": ("Triple", "ABV ×3 and coins ×3; Femme's next rule comes next turn."),
    "酒后水": ("Water Chaser", "Adds Water (ABV -3) to the drink options."),
    "地狱生命之水": ("Hellspirytus", "Adds Hellspirytus (ABV 9) to the drink options."),
    "阿斯塔龙舌兰": ("Astaquila", "Halves Femme's intoxication and adds Astaquila with that ABV."),
    "混沌诡计": ("Chaos Trick", "Turns every card in your hand into a random card."),
    "殊死一搏": ("Sudden Death", "Only drinks with ABV 5+ can be offered."),
    "脑雾": ("Brain Fog", "Your cards need 20 more intoxication to use."),
    "末日": ("Armageddon", "Only Water (-3) and Hellspirytus (9) can be offered."),
    "限制": ("Limit", "You can only use one randomly chosen card type this turn."),
    "恶魔法令": ("Demon's Decree", "Femme's drinks lower her intoxication instead of raising it."),
    "终杯宣告": ("Last Call", "Femme can only be beaten by Overkill; smaller wins reset her to max-6."),
    "宿醉": ("Hangover", "A random card in your hand becomes Bad Buzz."),
    "梵的祝福": ("Femme's Blessing", "Your max intoxication -10 unless your drink is stronger than Femme's."),
    "诡计税": ("Trick Tax", "Using Drunken Deception cards costs coins."),
    "炼狱七宗罪": ("Inferno Seven", "Special sin drinks appear twice as often."),
}

ENDING_EN = {
    "perdition": {"name": "Perdition", "type": "Bad",
                  "hint": "Lose one more match at 0 LP",
                  "steps": ["Drain your LP to 0 (Lv.1-2 start at 0)",
                            "Lose one more drinking match"]},
    "lussuria": {"name": "Lussuria", "type": "Bad",
                 "hint": "Overkill Femme at Story Lv.3/4, then stay in the back room 3 times",
                 "steps": ["Win by Overkill at Story Level 3 or 4",
                           "In the bar, inspect the door behind the counter, choose \"Stay here\"",
                           "Do it 3 times total (persists across runs; challenge mode doesn't count)"]},
    "stars": {"name": "Riveder le Stelle", "type": "True?",
              "hint": "Silver + Golden Key, fewer than 3 Cursed Souls → choose to open the door",
              "steps": ["Hold Silver Key + Golden Key",
                        "Do NOT collect all 3 Cursed Souls (0-2 is fine)",
                        "At the Level-3 crossroads, choose \"Open the door\""]},
    "im_in": {"name": "I'm In", "type": "Bad",
              "hint": "All 3 Cursed Souls in one run + both keys → choose to open the door",
              "steps": ["Be Lv.10+ with 3 LP; lose 3 matches in the same run to reach the restroom",
                        "Absorb Cursed Souls I → II → III (10c each)",
                        "Hold Silver + Golden Key and choose \"Open the door\""]},
    "darling_died": {"name": "Darling Died", "type": "Bad",
                     "hint": "Lose by Overkill with LP, then take the stairs (high chance the first time)",
                     "steps": ["At Lv.3+ (LP ≥ 1), push yourself 10+ over your max and lose",
                               "On the steep restroom stairs the ending can trigger (rate drops after the first unlock)"]},
    "self_pollution": {"name": "Self-Pollution", "type": "Bad",
                       "hint": "Lower your max intoxication to 0",
                       "steps": ["Keep using \"Cool Off\" (-3/-2/-1 to max, permanent for the run)",
                                 "Don't upgrade Cool Off or buy max-up souls; \"Femme's Blessing\" also helps (-10)",
                                 "The ending triggers when your max reaches 0"]},
    "pandora": {"name": "Pandora's Box", "type": "Bad",
                "hint": "View 3 paintings in strict order: back room → restroom → armor",
                "steps": ["Overkill-win at Lv.3/4, inspect the 1st painting in the back room",
                          "Inspect the 2nd painting in the restroom",
                          "After a win, inspect the 3rd painting by the armor in the bar (wrong order = blank canvas)"]},
    "hell_within": {"name": "Behold, Hell Is Within You", "type": "Bad",
                    "hint": "Choose Close Hell, then back out at the key choice",
                    "steps": ["With the Goddess Fragment: choose \"Fear the pain of reality\" at the memory",
                              "Without it: the option appears only after seeing Riveder once; choose \"Close Hell\"",
                              "Take the Close Hell branch at the Level-3 crossroads"]},
    "goddess": {"name": "Goddess Regained", "type": "True",
                "hint": "3 keys → Close Hell → swallow the pain → close again at the finale",
                "steps": ["Collect Silver Key / Golden Key / Goddess Fragment",
                          "After 3 wins at Level 3, choose \"Close Hell\", then \"Swallow the pain of reality\"",
                          "Win the 3 Level-4 finales; at the final choice pick \"Close Hell\""]},
    "paradise": {"name": "Paradise Lost", "type": "Happy",
                 "hint": "With 3 keys, pick \"Keep toasting\" at the final choice",
                 "steps": ["Hold all 3 keys and win the Level-4 final battle",
                           "At the final choice, pick \"Keep toasting\"",
                           "Unlocks the challenge mode \"99 Showdowns in Hell\""]},
    "toast": {"name": "A Toast to Hell", "type": "Happy",
              "hint": "Clear the challenge mode \"99 Showdowns in Hell\"",
              "steps": ["Unlock Paradise Lost first", "Enter the challenge mode (Level 5) from the title",
                        "Reach round 99 (you can pay 400/800 coins to skip +5/+10 rounds)"]},
}

# 弃牌时的基础保留价值（越高越该留）
CARD_KEEP_VALUE = {
    1: 22,    # 查验（浮窗已给真值，价值低）
    2: 50,    # 双杯双饮
    3: 85,    # 冷静
    4: 70,    # 恶魔的祝福
    5: 72,    # 错乱之钟
    6: 92,    # 碎杯破局
    7: 45,    # 兴奋剂
    8: 58,    # 天堂地狱
    9: 95,    # 呕吐之吻
    10: 65,   # 重置一饮
    101: 30, 102: 30, 103: 30, 104: 30,
    201: 30, 202: 30, 203: 30, 204: 30,
}

# 全结局与目标路线（mode 影响战斗内的选杯/出牌建议）
# 顺序与游戏内结局编号一致；触发条件参考社区攻略（2026-12 核对）
ENDINGS = [
    {"key": "perdition", "name": "永劫沉沦", "type": "坏", "mode": "lose_final",
     "hint": "LP=0 时再输一局",
     "steps": ["把残机 LP 耗到 0（Lv.1~2 默认就是 0）", "再输掉一场拼酒"]},
    {"key": "lussuria", "name": "为你沉醉", "type": "坏", "mode": "overkill",
     "hint": "等级3/4 超醉赢后进里间留宿，累计 3 次",
     "steps": ["主线等级 3 或 4 时以超醉（她超过上限 +10）赢下对局",
               "回酒吧调查吧台后门进里间，对话选「继续留在这里」",
               "累计 3 次触发（跨周目保留；99 挑战模式不算）"]},
    {"key": "stars", "name": "重见繁星", "type": "伪真", "mode": "normal",
     "hint": "银钥 + 金钥、受诅咒之魂不足 3 枚 → 想开门",
     "steps": ["持有白银之钥 + 黄金之钥", "不要集齐 3 阶受诅咒之魂（0~2 枚都可以）",
               "等级3 拿回双钥匙后的分歧选「想开门」"]},
    {"key": "im_in", "name": "进来了～", "type": "坏", "mode": "normal",
     "hint": "单周目集齐 3 阶受诅咒之魂 + 双钥匙 → 想开门",
     "steps": ["角色 Lv.10+ 有 3 点 LP；同一周目内输 3 局分别进厕所",
               "按 Ⅰ→Ⅱ→Ⅲ 吸收受诅咒之魂（每阶 10 币，同周目保留）",
               "持有银钥 + 金钥，分歧选「想开门」"]},
    {"key": "darling_died", "name": "甜心已死", "type": "坏", "mode": "lose_overkill",
     "hint": "有 LP 时被超醉灌倒，楼梯意外（首次概率高）",
     "steps": ["Lv.3+（有 LP）时让自己超过上限 10 点输掉",
               "厕所醒来进出陡峭楼梯触发（解锁一次后概率大幅降低）"]},
    {"key": "self_pollution", "name": "自我亵渎", "type": "坏", "mode": "cooloff",
     "hint": "把醉意上限降到 0",
     "steps": ["反复用「冷静」压上限（每次 -3/-2/-1，同周目永久累计）",
               "别升级冷静、别买加上限的灵魂；可配合「梵的祝福」-10",
               "上限归零即触发"]},
    {"key": "pandora", "name": "潘多拉魔盒", "type": "坏", "mode": "normal",
     "hint": "严格按 ①里间 → ②厕所 → ③盔甲 看三幅画",
     "steps": ["等级3/4 超醉赢后进里间，调查第 1 幅画",
               "去厕所调查第 2 幅（赢后从酒吧厕所门下去，或输一局进厕所）",
               "赢后在酒吧盔甲旁调查第 3 幅（顺序错会看到空白画布）"]},
    {"key": "hell_within", "name": "心生地狱", "type": "坏", "mode": "normal",
     "hint": "选「封闭地狱」后在关键抉择退缩",
     "steps": ["有女神碎片：关键抉择选「畏惧现实的痛苦」",
               "无碎片：需先看过一次「重见繁星」，该选项才会出现",
               "等级3 分歧选「想封闭地狱」"]},
    {"key": "goddess", "name": "女神重临", "type": "真", "mode": "normal",
     "hint": "三钥齐全 → 封闭地狱 → 吞下痛苦 → 终局再封闭",
     "steps": ["集齐银钥 / 金钥 / 女神碎片",
               "等级3 赢满后选「想封闭地狱」，再选「吞下现实的痛苦」进入等级4",
               "赢下等级4 终局 3 场，最终二选一选「封闭地狱」"]},
    {"key": "paradise", "name": "失乐园", "type": "好", "mode": "normal",
     "hint": "三钥齐全，终局二选一选「继续干杯」",
     "steps": ["集齐三钥并赢下等级4 最终决战", "终局二选一选「继续干杯」",
               "解锁挑战模式「地狱的99场对决」"]},
    {"key": "toast", "name": "为地狱干杯", "type": "好", "mode": "normal",
     "hint": "通关挑战模式「地狱的99场对决」",
     "steps": ["先达成失乐园", "标题画面进入挑战模式（游戏内等级5）",
               "打到第 99 轮（可花 400/800 币跳 +5/+10 轮）"]},
]

# 梵诡（规则）目录：base = 普通胜利路线下的严重程度（越高越该刷新）
# 名称同时匹配中文（游戏内翻译可能有出入）和英文原名
RULES = [
    {"keys": ["双倍", "double", "ダブル"], "name": "双倍", "desc": "饮品酒精度×2、硬币×2；梵的下个规则更快到来",
     "base": 85, "tags": ["abv_up", "coin_up"]},
    {"keys": ["三倍", "triple"], "name": "三倍", "desc": "饮品酒精度×3、硬币×3；梵下回合就改规则",
     "base": 95, "tags": ["abv_up", "coin_up"]},
    {"keys": ["水追", "酒后水", "water chaser", "chaser", "水"], "name": "酒后水", "desc": "酒单加入水（默认 -3），可以降醉",
     "base": 10, "tags": ["water"]},
    {"keys": ["地狱生命之水", "地狱烈酒", "hellspirytus"], "name": "地狱生命之水", "desc": "酒单加入地狱生命之水（默认 9 度）",
     "base": 75, "tags": ["abv_up", "high_only"]},
    {"keys": ["阿斯塔", "astaquila"], "name": "阿斯塔龙舌兰", "desc": "梵的醉意减半，并加入等量度数的阿斯塔龙舌兰",
     "base": 65, "tags": ["fam_down"]},
    {"keys": ["混沌诡计", "混乱把戏", "混沌", "混乱", "chaos", "把戏"], "name": "混沌诡计", "desc": "手牌全部随机替换（不含恶魔之肝/烂醉）",
     "base": 60, "tags": ["cards"]},
    {"keys": ["殊死一搏", "突然死亡", "骤死", "猝死", "sudden"], "name": "殊死一搏", "desc": "本回合只提供 5 度以上的饮品",
     "base": 75, "tags": ["abv_up", "high_only"]},
    {"keys": ["脑雾", "brain fog", "brain"], "name": "脑雾", "desc": "所有卡牌所需醉意 +20",
     "base": 80, "tags": ["cards"]},
    {"keys": ["末日", "armageddon"], "name": "末日", "desc": "本回合只提供水（-3）和地狱生命之水（9）",
     "base": 85, "tags": ["abv_up", "high_only"]},
    {"keys": ["限制", "limit"], "name": "限制", "desc": "本回合只能使用随机一种卡牌",
     "base": 80, "tags": ["cards", "limit"]},
    {"keys": ["恶魔谕令", "恶魔法令", "恶魔敕令", "谕令", "decree", "法令", "敕令"], "name": "恶魔法令",
     "desc": "梵喝酒反而降低她的醉意（机制反转）", "base": 95, "tags": ["fam_down"]},
    {"keys": ["终杯宣告", "终杯", "最后召唤", "最后通牒", "last call", "最后"], "name": "终杯宣告",
     "desc": "法姆只能被超醉击败；非超醉会恢复为醉酒度上限-6", "base": 70, "tags": ["lastcall"]},
    {"keys": ["宿醉", "hangover"], "name": "宿醉", "desc": "随机一张手牌变成「烂醉」（Bad Buzz）",
     "base": 55, "tags": ["cards"]},
    {"keys": ["梵的祝福", "祝福", "femme's blessing", "femme’s blessing", "blessing"], "name": "梵的祝福",
     "desc": "你的醉意上限 -10，除非你喝的酒比梵更烈", "base": 60, "tags": ["player_max_down"]},
    {"keys": ["诡计税", "trick tax", "tax"], "name": "诡计税", "desc": "使用酒诡卡需要消耗硬币",
     "base": 45, "tags": ["cards", "coin"]},
    {"keys": ["炼狱七宗罪", "炼狱", "inferno seven"], "name": "炼狱七宗罪",
     "desc": "七宗罪特殊酒出现率翻倍（刷饮品成就 / 酒→卡的好规则）", "base": 20, "tags": ["special"]},
]


def valid_rule_name(name):
    """过滤掉 UE4SS 在拿不到真实规则时返回的 TrivialObject / UObject / 空 TextBlock 文本"""
    s = str(name or "").strip()
    if not s or len(s) > 40:
        return False
    low = s.lower()
    if s in ("文本块", "文本块 ", "空", "空文本") or low.replace(" ", "") in (
            "textblock", "text", "newtext", "none", "null", "empty"):
        return False
    if s.startswith(("TrivialObject", "UObject", "Object:", "ScriptStruct")):
        return False
    if "000000" in s or s.count("0") > 12:
        return False
    return True


def canonical_rule_key(name):
    """规则的规范名：认得的规则用目录名，认不得的原样返回（用于去重/已生效判断）"""
    r = match_rule(name)
    return r["name"] if r else str(name or "").strip()


# 规则 ID → 目录名（来自游戏 F8 FamSkill 导出，2026-12-16；只登记已确认的，未知 id 仍按名字匹配）
RULE_ID_MAP = {
    1: "双倍",
    3: "酒后水",
    4: "地狱生命之水",
    5: "炼狱七宗罪",
    7: "混沌诡计",
    17: "梵的祝福",
}


def active_rule_keys(d):
    """当前已生效的规则规范名集合（ID 优先，名字兜底，兼容游戏语言变化）"""
    keys = set()
    for f in ((d or {}).get("famskills") or []):
        if not isinstance(f, dict):
            continue
        rid = f.get("id")
        if isinstance(rid, int) and rid in RULE_ID_MAP:
            keys.add(RULE_ID_MAP[rid])
        nm = f.get("name")
        if nm:
            keys.add(canonical_rule_key(nm))
    return keys


def rule_offer_name(o):
    """候选规则的展示名：有已知 id 时以 id 为准（避免未本地化名字），否则用 name"""
    if not isinstance(o, dict):
        return None
    rid = o.get("id")
    if isinstance(rid, int) and rid in RULE_ID_MAP:
        return RULE_ID_MAP[rid]
    return o.get("name")


def match_rule(name):
    low = str(name or "").lower()
    # 先精确匹配，避免「地狱生命之水」被「水」抢先匹配成「酒后水」
    for r in RULES:
        for k in r["keys"]:
            if k.lower() == low:
                return r
    for r in RULES:
        for k in r["keys"]:
            if k.lower() in low:
                return r
    return None


def _is_mult_rule(rule):
    """双倍/三倍：高酒精度是否有利，取决于当前醉意与手牌需求，不能给固定高分"""
    return bool(rule) and rule.get("name") in ("双倍", "三倍")


def _active_cards(d):
    """手牌里的主动卡（不含恶魔之肝/烂醉这类被动状态卡）"""
    out = []
    for c in ((d or {}).get("cards") or []):
        if not isinstance(c, dict):
            continue
        if c.get("id") in (101, 102, 103, 104, 201, 202, 203, 204):
            continue
        out.append(c)
    return out


def _usable_active(d):
    p = (d or {}).get("p") or {}
    return [c for c in _active_cards(d) if card_usable(c, p)]


def _locked_card_count(d, p_alc=None):
    """当前因醉意不足而用不了的主动卡数量"""
    if p_alc is None:
        p_alc = ((d or {}).get("p") or {}).get("alc") or 0
    n = 0
    for c in _active_cards(d):
        req = c.get("req") or 0
        if req and req > p_alc:
            n += 1
    return n


def _card_value_avg(cards):
    vals = [CARD_KEEP_VALUE.get(c.get("id"), 30) for c in cards]
    return (sum(vals) / len(vals)) if vals else 0.0


def _wanted_cards(goal_key, mode):
    wants = set(GOAL_CARDS.get(goal_key or "", []))
    if mode in ("overkill", "pukey_finish"):
        wants.add("呕吐之吻")
    if mode == "cooloff":
        wants.add("冷静")
    return wants


def _abv_risk_curve(pr, triple=False):
    if triple:
        if pr < 0.30:
            return 15
        if pr < 0.45:
            return 28
        if pr < 0.55:
            return 50
        if pr < 0.65:
            return 68
        if pr < 0.75:
            return 82
        if pr < 0.85:
            return 92
        return 95
    if pr < 0.35:
        return 15
    if pr < 0.50:
        return 25
    if pr < 0.60:
        return 45
    if pr < 0.70:
        return 60
    if pr < 0.80:
        return 75
    if pr < 0.90:
        return 88
    return 95


def _state_ratios(d):
    p = (d or {}).get("p") or {}
    fam = (d or {}).get("fam") or {}
    try:
        pa, pm = float(p.get("alc") or 0), float(p.get("max") or 1)
        fa, fm = float(fam.get("alc") or 0), float(fam.get("max") or 1)
    except Exception:
        return None
    pm = max(1.0, pm)
    fm = max(1.0, fm)
    return pa, pm, fa, fm, max(0.0, pa / pm), max(0.0, fa / fm), pm - pa, fm - fa


def _femme_bonus(sev, fr, f_head):
    if fr >= 0.75 or f_head <= 5:
        return sev - 25
    if fr >= 0.60 or f_head <= 10:
        return sev - 15
    if fr >= 0.50:
        return sev - 5
    return sev


def mult_rule_severity(d, rule, mode=None):
    """双倍/三倍在「正常/超醉胜利」路线下的综合严重度（0 好 ~ 100 坏）

    依据：前期（玩家醉意 < 上限一半）叠醉意能解锁/强化手牌，是收益；
    接近上限时高酒精度会把自己灌爆，是风险；
    恶魔接近上限时，高酒精度也更容易把她灌爆，是收益。
    """
    st = _state_ratios(d)
    if st is None:
        return None
    pa, pm, fa, fm, pr, fr, head, f_head = st
    triple = rule.get("name") == "三倍"
    sev = _abv_risk_curve(pr, triple)
    mult = 3 if triple else 2
    # 余量：最大值杯(+5)乘倍率后还喝不喝得下
    if head <= 3 * mult:
        sev += 15
    elif head <= 5 * mult:
        sev += 5
    # 手里有因为醉意不足出不掉的牌 → 早期更需要叠醉意（高 ABV 有利）
    locked = _locked_card_count(d, pa)
    if locked and pr < 0.60:
        sev -= min(16, 8 * locked)
    # 恶魔接近上限 → 高酒精度更容易直接灌爆她（目标为胜利/超醉时都是利好）
    sev = _femme_bonus(sev, fr, f_head)
    # 硬币倍率是实打实的收益
    sev -= 5
    # 手里有保命牌（冷静/碎杯/呕吐之吻，且用得起）→ 风险略低
    if any(c.get("id") in (3, 6, 9) for c in _usable_active(d)):
        sev -= 4
    # 超醉路线：把恶魔推到上限+10 是目标；她越接近上限越有利
    if mode and mode in ("overkill", "pukey_finish") and f_head <= 15:
        sev -= 8
    return int(max(5, min(100, round(sev))))


def mult_rule_note(d, rule):
    """给双倍/三倍的评估加上当前醉意依据（中/英）"""
    st = _state_ratios(d)
    if st is None:
        return ""
    pa, pm, fa, fm, pr, fr, head, f_head = st
    if pr < 0.5:
        ptxt = T(f"玩家 {int(pa)}/{int(pm)}（低于一半，适合叠醉意/解锁强化手牌）",
                 f"Player {int(pa)}/{int(pm)} (below half, good for stacking / unlocking & strengthening cards)")
    elif pr < 0.7:
        ptxt = T(f"玩家 {int(pa)}/{int(pm)}（过半，注意别喝爆）",
                 f"Player {int(pa)}/{int(pm)} (above half, watch the bust line)")
    else:
        ptxt = T(f"玩家 {int(pa)}/{int(pm)}（接近上限，高酒精度危险）",
                 f"Player {int(pa)}/{int(pm)} (near max, high ABV is risky)")
    if fr >= 0.60 or (fm - fa) <= 10:
        ftxt = T(f"恶魔 {int(fa)}/{int(fm)}（接近上限，容易灌爆她）",
                 f"Femme {int(fa)}/{int(fm)} (near max, easy to bust)")
    else:
        ftxt = T(f"恶魔 {int(fa)}/{int(fm)}", f"Femme {int(fa)}/{int(fm)}")
    locked = _locked_card_count(d, pa)
    parts = [ptxt, ftxt]
    if locked:
        parts.append(T(f"有 {locked} 张牌因醉意不足不可用",
                       f"{locked} card(s) locked by intoxication"))
    return " · ".join(parts)


def max_down_rule_note(d):
    """梵的祝福：当前上限变化与可抢最高杯规避的说明"""
    st = _state_ratios(d)
    if st is None:
        return ""
    pa, pm, fa, fm, pr, fr, head, f_head = st
    new_max = max(1.0, pm - 10.0)
    parts = [
        T(f"若未比梵烈：上限 {int(pm)}→{int(new_max)}（该规则每回合都可能触发）",
          f"If not stronger than Femme: max {int(pm)}→{int(new_max)} (can trigger every turn)"),
        T("可主动抢最高杯规避；三杯同度则无法保证",
          "Take the strongest glass to avoid it; tied/equal glasses cannot guarantee it"),
    ]
    if head <= 20:
        parts.append(T("接近上限时抢最高杯有爆醉风险",
                       "Near max, taking the strongest glass risks a bust"))
    return " · ".join(parts)


def dynamic_rule_severity(rule, mode, d, goal_key=None):
    """正常/超醉路线下，除双倍/三倍外全部已知规则的动态严重度（None 表示不覆盖）"""
    if not rule or not d:
        return None
    name = rule.get("name") or ""
    if name in ("双倍", "三倍"):
        return None
    st = _state_ratios(d)
    if st is None:
        return None
    pa, pm, fa, fm, pr, fr, head, f_head = st
    active = _active_cards(d)
    usable = _usable_active(d)
    avg = _card_value_avg(active)
    wants = _wanted_cards(goal_key, mode)
    wanted_n = sum(1 for c in active if c.get("name") in wants)
    usable_ids = {c.get("id") for c in usable}
    locked = _locked_card_count(d, pa)
    has_defense = any(c.get("id") in (3, 6, 9) for c in usable)
    overkillish = mode in ("overkill", "pukey_finish")

    def clamp(v):
        return int(max(5, min(100, round(v))))

    if name == "酒后水":
        sev = 10
        if pr >= 0.60:
            sev -= 6            # 自己高醉意时，低度酒是退路
        if fr >= 0.65:
            sev += 10           # 恶魔也能拿水避爆
        if overkillish and f_head <= 15:
            sev += 8            # 超醉路线不希望她降醉意
        return clamp(sev)

    if name in ("地狱生命之水", "殊死一搏", "末日"):
        sev = _abv_risk_curve(pr)
        if name == "地狱生命之水":
            sev -= 10           # 可选的高酒杯
        elif name == "殊死一搏":
            sev += 5            # 强制只给高度酒
        else:                   # 末日：水+高度酒二选一
            sev -= 5
            if pr >= 0.65:
                sev -= 15       # 水是保命退路
            if pr < 0.50:
                sev -= 5        # 高度酒便于前期叠醉意
            if fr >= 0.65:
                sev += 8        # 恶魔也能拿水
            if overkillish and f_head <= 15:
                sev += 5
        high = 9 if name in ("地狱生命之水", "末日") else 5
        if name != "末日":
            if head <= high:
                sev += 12
            elif head <= high + 5:
                sev += 5
        elif head <= high:
            sev += 5
        if locked and pr < 0.60:
            sev -= min(16, 8 * locked)
        sev = _femme_bonus(sev, fr, f_head)
        if has_defense:
            sev -= 4
        if overkillish and f_head <= 15:
            sev -= 8
        return clamp(sev)

    if name == "阿斯塔龙舌兰":
        sev = 30 + 55 * fr
        if pr < 0.50:
            sev -= 5
        if overkillish:
            sev += 8
        return clamp(sev)

    if name == "恶魔法令":
        sev = 35 + 60 * fr
        if fr < 0.30:
            sev -= 5
        if overkillish:
            sev += 10
        return clamp(sev)

    if name == "混沌诡计":
        if not active:
            return 20
        sev = 30 + max(0.0, avg - 25) * 0.7 + min(10, len(active) * 2) + (10 if wanted_n else 0)
        if pr < 0.50:
            sev -= 5
        return clamp(sev)

    if name == "宿醉":
        if not active:
            return 15
        sev = 25 + max(0.0, avg - 25) * 0.6 + min(8, len(active) * 2) + min(10, wanted_n * 5)
        if pr < 0.50:
            sev -= 5
        return clamp(sev)

    if name == "限制":
        if not usable:
            return 20
        sev = 30 + 14 * len(usable_ids)
        if wanted_n and any(c.get("name") in wants for c in usable):
            sev += 6
        return clamp(sev)

    if name == "脑雾":
        if not active:
            return 25
        newly = sum(1 for c in active if (c.get("req") or 0) <= pa < (c.get("req") or 0) + 20)
        sev = 35 + 12 * newly + 3 * min(3, locked)
        if pr < 0.50:
            sev += 8
        elif pr >= 0.70:
            sev -= 5
        if wanted_n:
            sev += 4
        return clamp(sev)

    if name == "诡计税":
        n_usable = len(usable)
        sev = 35 + min(20, n_usable * 4)
        coins = float((d or {}).get("coins") or 0)
        if coins >= 400:
            sev -= 15
        elif coins >= 250:
            sev -= 8
        elif coins < 120:
            sev += 12
        if wanted_n and n_usable:
            sev += 5
        return clamp(sev)

    if name == "梵的祝福":
        new_max = max(1.0, pm - 10.0)
        if pa >= new_max:
            sev = 95
        else:
            sev = 30 + 60 * (pa / new_max)
        # 不是一次性 -10：每回合失败都可能再掉；且必须放弃低度杯去抢最高杯。
        sev += 10
        if pr < 0.50:
            sev -= 5      # 低醉意时抢最高杯与叠醉意方向一致
        if head <= 10:
            sev += 10
        elif head <= 20:
            sev += 5
        if 3 in usable_ids:
            sev -= 5
        return clamp(sev)

    if name == "终杯宣告":
        if overkillish:
            sev = 20
            if f_head <= 15:
                sev -= 5
            if pr > 0.70:
                sev += 10
        else:
            sev = 70
            if fa >= fm:
                sev -= 15
            elif fa >= fm * 0.70:
                sev -= 8
            if 9 in usable_ids:
                sev -= 10
            if 4 in usable_ids:
                sev -= 5
            if pr > 0.65:
                sev += 10
            elif pr < 0.50:
                sev -= 5
        return clamp(sev)

    if name == "炼狱七宗罪":
        sev = 20
        goal_cards = GOAL_CARDS.get(goal_key or "", [])
        held = {c.get("name") for c in active}
        if goal_cards and any(g not in held for g in goal_cards):
            sev -= 8
        elif goal_cards:
            sev += 5
        if wants and any(w not in held for w in wants):
            sev -= 5
        return clamp(sev)

    return None


def rule_severity(rule, mode, d=None, goal_key=None):
    """把规则严重程度按目标路线换算成 0(好)~100(坏)"""
    base = rule["base"] if rule else 50
    tags = set(rule["tags"]) if rule else set()
    # 正常/超醉路线：全部已知规则按当前局面动态评估
    if d and mode in ("normal", "overkill", "pukey_finish"):
        if _is_mult_rule(rule):
            dyn = mult_rule_severity(d, rule, mode)
        else:
            dyn = dynamic_rule_severity(rule, mode, d, goal_key)
        if dyn is not None:
            return dyn
    if mode in ("lose_overkill", "lose_final"):
        if "player_max_down" in tags:
            base = 20
        elif "abv_up" in tags:
            base = 15
        elif "water" in tags:
            base = 85
        elif "fam_down" in tags:
            base = 30
        else:
            base = max(25, base - 20)
    elif mode == "overkill":
        if "fam_down" in tags:
            base = 100
        elif "lastcall" in tags:
            base = 20
        elif "abv_up" in tags:
            base = 45
        elif "player_max_down" in tags:
            base = 70
        elif "water" in tags:
            base = 40
        elif "cards" in tags:
            base = min(base, 60)
    elif mode in ("cooloff", "pukey_finish"):
        if "player_max_down" in tags:
            base = 15          # 梵的祝福会降上限，自我亵渎路线反而有利
        elif "water" in tags:
            base = 20
        elif "cards" in tags:
            base = max(base, 92 if "limit" in tags else 85)
    return max(0, min(100, base))


def _rule_detail(d, mode, offer, goal_key=None):
    raw_name = offer.get("name") or "?"
    rule = match_rule(raw_name)
    sev = rule_severity(rule, mode, d, goal_key)
    # 手牌相关规则：手牌越好，被洗/被限制越亏（正常/超醉路线已由动态模型包含）
    if rule and "cards" in rule["tags"] and mode in ("lose_overkill", "lose_final", "cooloff"):
        cards = d.get("cards") or []
        vals = [CARD_KEEP_VALUE.get(c.get("id"), 30) for c in cards]
        if vals:
            avg = sum(vals) / len(vals)
            if avg >= 65:
                sev += 10
            elif avg <= 35:
                sev -= 10
    sev = max(0, min(100, sev))
    lname, desc = rule_view(rule)
    name = raw_name if rule is None else lname
    note = ""
    if _is_mult_rule(rule) and mode in ("normal", "overkill", "pukey_finish"):
        note = mult_rule_note(d, rule)
    elif rule and rule.get("name") == "梵的祝福" and mode in ("normal", "overkill", "pukey_finish"):
        note = max_down_rule_note(d)
    return {"name": name, "desc": desc, "severity": sev, "known": rule is not None, "note": note}


def evaluate_rules(d, goal, mode, offers):
    goal_key = (goal or {}).get("key") if isinstance(goal, dict) else None
    details = [_rule_detail(d, mode, o, goal_key) for o in offers]
    if not details:
        return None
    sev = max(x["severity"] for x in details)
    if len(details) > 1:
        # 两条规则同时生效，整体再差一档
        sev = min(100, sev + 10)
    cost = int(d.get("rule_cost") or 0)
    coins = int(d.get("coins") or 0)
    affordable = cost > 0 and coins >= cost
    left = coins - cost if cost > 0 else coins
    if cost <= 0:
        rec, stars = T("查看", "View"), 0
    elif not affordable:
        rec, stars = T("只能接受（金币不足）", "Accept only (not enough coins)"), 0
    elif sev >= 85:
        rec, stars = T("强烈建议刷新", "Strongly reroll"), 5
    elif sev >= 70:
        rec, stars = T("建议刷新", "Reroll recommended"), 4
    elif sev >= 55:
        rec, stars = T("倾向刷新", "Lean reroll"), 3
    elif sev >= 40:
        rec, stars = T("可接受（刷新收益一般）", "Acceptable (reroll not worth it)"), 2
    else:
        rec, stars = T("建议接受", "Accept recommended"), 1
    # 金币压力：刷完剩太少时降一档
    if stars > 1 and left < 150:
        stars -= 1
        rec += T("（金币紧张）", " (low coins)")
    names = " + ".join(x["name"] for x in details)
    line = T(f"梵诡：{names} —— " + "；".join(x["desc"] for x in details) +
             f"；更改花费 {cost}（金币 {coins}，剩 {left}）→ {rec}",
             f"Rule: {names} — " + "; ".join(x["desc"] for x in details) +
             f"; change cost {cost} (coins {coins}, {left} left) → {rec}")
    return {
        "rules": details,
        "name": names,
        "severity": sev,
        "cost": cost,
        "coins": coins,
        "affordable": affordable,
        "rec": rec,
        "stars": max(0, stars),
        "line": line,
    }

# ------------------------------------------------------------------ Win32
user32 = ctypes.WinDLL("user32", use_last_error=True)
dwmapi = ctypes.WinDLL("dwmapi")
kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)

try:
    user32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
except Exception:
    pass

GWL_EXSTYLE = -20
WS_EX_LAYERED = 0x00080000
WS_EX_TRANSPARENT = 0x00000020
WS_EX_TOOLWINDOW = 0x00000080
WS_EX_APPWINDOW = 0x00040000
WS_EX_NOACTIVATE = 0x08000000
HWND_TOPMOST = -1
SWP_NOSIZE = 0x0001
SWP_NOMOVE = 0x0002
SWP_NOACTIVATE = 0x0010
PROCESS_QUERY_LIMITED_INFORMATION = 0x1000


class RECT(ctypes.Structure):
    _fields_ = [("left", wt.LONG), ("top", wt.LONG), ("right", wt.LONG), ("bottom", wt.LONG)]


class MONITORINFO(ctypes.Structure):
    _fields_ = [("cbSize", wt.DWORD), ("rcMonitor", RECT), ("rcWork", RECT), ("dwFlags", wt.DWORD)]


def find_game_window():
    target = GAME_PROCESS.lower()
    found = []

    @ctypes.WINFUNCTYPE(wt.BOOL, wt.HWND, wt.LPARAM)
    def enum_proc(hwnd, lparam):
        if not user32.IsWindowVisible(hwnd):
            return True
        pid = wt.DWORD()
        user32.GetWindowThreadProcessId(hwnd, ctypes.byref(pid))
        if not pid.value:
            return True
        h = kernel32.OpenProcess(PROCESS_QUERY_LIMITED_INFORMATION, False, pid.value)
        if not h:
            return True
        try:
            buf = ctypes.create_unicode_buffer(1024)
            size = wt.DWORD(1024)
            if kernel32.QueryFullProcessImageNameW(h, 0, buf, ctypes.byref(size)):
                if os.path.basename(buf.value).lower() == target:
                    found.append(hwnd)
                    return False
        finally:
            kernel32.CloseHandle(h)
        return True

    user32.EnumWindows(enum_proc, 0)
    return found[0] if found else None


def window_rect(hwnd):
    r = RECT()
    if dwmapi.DwmGetWindowAttribute(wt.HWND(hwnd), 9, ctypes.byref(r), ctypes.sizeof(r)) != 0:
        user32.GetWindowRect(wt.HWND(hwnd), ctypes.byref(r))
    return r


def monitor_work_area(hwnd):
    mon = user32.MonitorFromWindow(wt.HWND(hwnd), 2)
    mi = MONITORINFO()
    mi.cbSize = ctypes.sizeof(MONITORINFO)
    if user32.GetMonitorInfoW(mon, ctypes.byref(mi)):
        return mi.rcWork
    return RECT(0, 0, user32.GetSystemMetrics(0), user32.GetSystemMetrics(1))


def set_clickthrough(hwnd, on):
    style = user32.GetWindowLongW(wt.HWND(hwnd), GWL_EXSTYLE)
    style |= WS_EX_LAYERED | WS_EX_NOACTIVATE | WS_EX_APPWINDOW
    style &= ~WS_EX_TOOLWINDOW  # 让任务栏/Alt+Tab 能找到它，方便右键关闭
    if on:
        style |= WS_EX_TRANSPARENT
    else:
        style &= ~WS_EX_TRANSPARENT
    user32.SetWindowLongW(wt.HWND(hwnd), GWL_EXSTYLE, style)


def topmost(hwnd):
    user32.SetWindowPos(wt.HWND(hwnd), wt.HWND(HWND_TOPMOST), 0, 0, 0, 0,
                        SWP_NOSIZE | SWP_NOMOVE | SWP_NOACTIVATE)


def key_down(vk):
    return (user32.GetAsyncKeyState(vk) & 0x8000) != 0


# ------------------------------------------------------------------ 数据
def load_state():
    try:
        # 数据超过 5 秒未刷新，视为游戏已关闭 / 卡死
        if time.time() - os.path.getmtime(STATE_PATH) > 5:
            return None
        with open(STATE_PATH, "r", encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return None


def fmt_int(v):
    if isinstance(v, (int, float)):
        return str(int(v))
    return "?"


def load_config():
    cfg = {}
    try:
        with open(CONFIG_PATH, "r", encoding="utf-8-sig") as f:
            data = json.load(f) or {}
        off = data.get("offset")
        if isinstance(off, list) and len(off) == 2:
            cfg["offset"] = [int(off[0]), int(off[1])]
        goal = data.get("goal")
        if isinstance(goal, str):
            cfg["goal"] = goal
        sc = data.get("scale")
        if isinstance(sc, (int, float)):
            cfg["scale"] = float(sc)
        rv = data.get("reveal")
        if isinstance(rv, bool):
            cfg["reveal"] = rv
        lg = data.get("lang")
        if isinstance(lg, str) and 0 < len(lg) <= 20 and all(ch.isalnum() or ch in "-_" for ch in lg):
            cfg["lang"] = lg
    except Exception:
        pass
    return cfg


def save_config(cfg):
    try:
        with open(CONFIG_PATH, "w", encoding="utf-8") as f:
            json.dump(cfg, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def card_usable(c, p):
    if not c.get("cansel", True) or c.get("sealed") or c.get("face"):
        return False
    req = c.get("req") or 0
    if c.get("reqpct"):
        return (p.get("alc") or 0) * 100.0 / max(1, p.get("max") or 1) >= req
    return (p.get("alc") or 0) >= req


def effective_glass_abv(g):
    """玻璃杯当前有效度数：基础 Alcohol × 玻璃 EffectToDrink.Multiplier

    恶魔的祝福卡片会把 EffectToDrink.Multiplier 设为 2，游戏顶部显示也是翻倍后的值；
    旧桥接没有 em 字段时回退基础度数。
    """
    base = (g or {}).get("a")
    if base is None:
        return None
    try:
        mult = float((g or {}).get("em") or 1.0)
    except (TypeError, ValueError):
        mult = 1.0
    if mult <= 0:
        mult = 1.0
    try:
        return int(round(float(base) * mult))
    except (TypeError, ValueError):
        return base


# 酒 → 七宗罪专属酒诡卡（喝到对应地狱之酒后，下个抽牌阶段得到对应卡）
DRINK_CARDS = [
    {"keys": ["路西法", "lucifer"], "card": "天堂地狱", "soul": "傲慢之魂Ⅰ"},
    {"keys": ["贝尔芬格", "belphegor"], "card": "错乱之钟", "soul": "怠惰之魂Ⅰ"},
    {"keys": ["阿斯莫德", "asmodeus"], "card": "呕吐之吻", "soul": "色欲之魂Ⅰ"},
    {"keys": ["玛门", "mammon"], "card": "恶魔的祝福", "soul": "贪婪之魂Ⅰ"},
    {"keys": ["撒旦", "satan"], "card": "碎杯破局", "soul": "愤怒之魂Ⅰ"},
    {"keys": ["利维坦", "leviathan"], "card": "重置一饮", "soul": "嫉妒之魂Ⅰ"},
    {"keys": ["别西卜", "beelzebub"], "card": "兴奋剂", "soul": "暴食之魂Ⅰ"},
]

# 不同结局路线特别想要的卡（用于高亮对应酒）
GOAL_CARDS = {
    "goddess": ["呕吐之吻"],
    "lussuria": ["呕吐之吻"],
    "pukey_finish": ["呕吐之吻"],
    "cooloff": ["冷静"],
}


def drink_card(name):
    low = str(name or "").lower()
    for m in DRINK_CARDS:
        for k in m["keys"]:
            if k.lower() in low:
                return m
    return None


def achievement_tips(d, goal_key):
    """探索时给出的成就提醒（基于社区攻略核对的条件）

    等级5 是挑战模式（99 场对决），主线钥匙/画作/结局类成就都无法在该模式推进，
    因此不显示这些提示；主线等级1~4 才按存档进度显示。
    """
    level = d.get("level")
    try:
        if level is not None and int(level) >= 5:
            return []
    except (TypeError, ValueError):
        pass
    blob = " ".join(str(k).lower() for k in (d.get("owned_keys") or []))
    silver = "silver" in blob
    gold = "gold" in blob
    frag = any(x in blob for x in ("fragment", "goddess", "piece"))
    tips = []
    goal_tips = []
    if not silver:
        tips.append(T("成就：白银之钥 = 等级1赢满3场，酒吧免费刷白银之魂",
                      "Achievement: Silver Key = win 3 at Level 1; free Silver Soul at the bar"))
    elif not gold:
        tips.append(T("成就：黄金之钥 = 等级2赢满3场，酒吧免费刷黄金之魂",
                      "Achievement: Golden Key = win 3 at Level 2; free Golden Soul at the bar"))
    if silver and gold and not frag:
        tips.append(T("成就：女神碎片 = 喝阿斯莫德杏仁酒 → 用呕吐之吻 → 赢下该局",
                      "Achievement: Goddess Fragment = drink Asmoretto, use Pukey Kiss, win that match"))
    paintings = len(d.get("seen_paintings") or [])
    if paintings < 3:
        where = [T("里间（等级3/4 超醉赢后调查吧台后门）", "back room (Overkill win at Lv.3/4)"),
                 T("厕所", "restroom"),
                 T("酒吧盔甲旁", "by the armor in the bar")][paintings]
        tips.append(T(f"成就：潘多拉第 {paintings + 1} 幅画 → {where}",
                      f"Achievement: Pandora painting {paintings + 1} → {where}"))
    lp = d.get("lp")
    if isinstance(lp, (int, float)) and lp > 0:
        tips.append(T("成就：受诅咒之魂只在输后的厕所刷（10 币/阶）",
                      "Achievement: Cursed Souls spawn only in the restroom after a loss (10c each)"))
    if goal_key == "lussuria":
        goal_tips.append(T("成就：主线等级3/4 超醉赢后进里间选「继续留在这里」（共度一夜/色欲之魂）",
                           "Achievement: Overkill-win at Story Lv.3/4, then stay in the back room"))
    elif goal_key == "im_in":
        goal_tips.append(T("成就：需 Lv.10+ 的 3 点 LP，同一周目输 3 次分别吸收 Ⅰ→Ⅱ→Ⅲ",
                           "Achievement: Lv.10+ with 3 LP; lose 3 times in one run for souls I→III"))
    return (goal_tips + tips)[:3]


def build_advice(d, goal=None, reveal=True):
    p = d.get("p") or {}
    fam = d.get("fam") or {}
    glasses = d.get("glasses") or []
    bottles = d.get("bottles") or []
    cards = d.get("cards") or []
    pending_rule = d.get("pending_rule")
    dinfo0 = d.get("discard") or {}
    required0 = int(dinfo0.get("required") or 0)
    selected0 = int(dinfo0.get("selected") or 0)
    if "discard_mode" in d:
        disc_in_progress = bool(d.get("discard_mode"))
        disc_active = disc_in_progress
    else:
        # 旧桥接不写 discard_mode：用「还要弃几张」推断
        disc_in_progress = required0 > 0 and selected0 < required0
        disc_active = disc_in_progress
    if isinstance(pending_rule, dict):
        nm0 = rule_offer_name(pending_rule)
        if not valid_rule_name(nm0):
            pending_rule = None
        elif nm0 != pending_rule.get("name"):
            pending_rule = dict(pending_rule, name=nm0)
    offers = []
    raw_offers = d.get("rule_offers")
    if not disc_in_progress and isinstance(raw_offers, list):
        for o in raw_offers:
            if isinstance(o, dict):
                nm = rule_offer_name(o)
                if valid_rule_name(nm):
                    offers.append(dict(o, name=nm))
    if not disc_in_progress and not offers:
        single = d.get("rule_offer")
        if isinstance(single, dict):
            nm = rule_offer_name(single)
            if valid_rule_name(nm):
                offers = [dict(single, name=nm)]
    if disc_in_progress:
        # 弃牌阶段游戏已经预掷了下一条规则；真正到「更改规则」界面时会重新随机
        pending_rule = None
        offers = []
    # 去重（同一规则的不同写法只留一条，例如「ダブル」与「双倍」）
    dedup = []
    seen_keys = set()
    for o in offers:
        key = canonical_rule_key(o.get("name"))
        if key in seen_keys:
            continue
        seen_keys.add(key)
        dedup.append(o)
    offers = dedup
    # 规则已生效（CurrentFamSkills 里已有这些规则）→ 说明「更改规则」界面已经结束
    if offers:
        applied_keys = set()
        for f in (d.get("famskills") or []):
            if isinstance(f, dict) and f.get("name"):
                applied_keys.add(canonical_rule_key(f["name"]))
        if applied_keys and all(canonical_rule_key(o.get("name")) in applied_keys for o in offers):
            offers = []
    rule_offer = offers[0] if offers else None
    mode = (goal or {}).get("mode", "normal")
    want_cards = set(GOAL_CARDS.get((goal or {}).get("key"), []))

    if pending_rule or rule_offer:
        stage = "rule"
    elif glasses:
        stage = "glass"
    elif disc_in_progress:
        stage = "discard"
    elif bottles and 0 < len(bottles) <= 3:
        # 游戏在 BeforeStart 阶段会先往 DrinkDeck 放候选（实测 5 瓶），真正到选酒组界面才裁成 3 瓶；酒组固定 3 瓶
        stage = "bottle"
    else:
        stage = "other"

    # 对局中的动画/准备间隙：酒瓶可能已经是 5 瓶预置、酒杯为 0，甚至 turn 仍为 0；
    # 只要还有对局残留数据就仍算在局内，不能退回「不在对局」的探索界面。
    in_match = bool(pending_rule or rule_offer or glasses or disc_in_progress or bottles
                    or (d.get("turn") or 0) > 0 or d.get("in_game") is True)
    out = {"p": p, "fam": fam, "glasses": [], "bottles": [], "cards": [],
           "summary": "", "stage": stage, "pending_rule": pending_rule, "combo": None,
           "in_match": in_match}

    p_alc = p.get("alc") or 0
    p_max = p.get("max") or 1
    f_alc = fam.get("alc") or 0
    f_max = fam.get("max") or 1
    active_rules = active_rule_keys(d)
    blessing_active = "梵的祝福" in active_rules

    # ---- 酒杯
    if glasses and stage == "glass":
        ordered = sorted(glasses, key=lambda g: g.get("x") if isinstance(g.get("x"), (int, float)) else 0)
        names = {3: ["左", "中", "右"], 2: ["左", "右"]}.get(len(ordered),
                                                          [str(i + 1) for i in range(len(ordered))])
        entries = []
        for idx, g in enumerate(ordered):
            a = effective_glass_abv(g)
            if a is None:
                continue
            after = p_alc + a
            bust = (after >= p_max) if (a >= 0 and BUST_ON_EQUAL) else (after > p_max if a >= 0 else False)
            fam_after = f_alc + a
            dc = drink_card(g.get("name"))
            entries.append({
                "g": g, "a": a, "after": after, "bust": bust, "margin": p_max - after,
                "fam_after": fam_after, "fam_bust": fam_after >= f_max,
                "fam_over": fam_after - f_max, "pos": names[idx] if idx < len(names) else "",
                "card": dc["card"] if dc else None,
                "card_soul": dc["soul"] if dc else None,
                "want": bool(dc and dc["card"] in want_cards),
                "score": 0.0,
            })

        safe = [e for e in entries if not e["bust"]]
        for e in entries:
            if e["bust"]:
                e["score"] = -1000.0
                continue
            rest = [x["a"] for x in entries if x is not e]
            fam_next = min(rest) if rest else 0
            e["fam_next"] = fam_next
            e["fam_forced_bust"] = (f_alc + fam_next) >= f_max
            score = 0.0
            if e["fam_forced_bust"]:
                score += 1000.0
            score += fam_next * 4.0
            score -= e["after"] * 1.0
            if e["margin"] <= 1 and e["a"] >= 0:
                score -= 60
            elif e["margin"] <= 3 and e["a"] >= 0:
                score -= 15
            # 度数相同/接近时优先拿卡：目标结局需要的卡 > 其他七宗罪专属卡 > 不返卡的酒
            if e.get("want"):
                score += 6.0
            elif e.get("card"):
                score += 2.0
            e["score"] = score

        blessing_note = ""
        if safe:
            best = max(safe, key=lambda e: e["score"])
            # 梵的祝福：若没喝得比梵烈，玩家上限 -10。玩家能先手选杯，
            # 通常主动拿最高度数就能满足；三杯同度时无法靠选杯规避。
            if blessing_active and mode != "cooloff" and len(entries) >= 2:
                vals = [e["a"] for e in entries]
                all_equal = max(vals) == min(vals)
                max_a = max(vals)
                max_safe = [e for e in safe if e["a"] == max_a]
                if all_equal:
                    blessing_note = T(
                        "；梵的祝福：三杯同度，无法靠选杯规避（上限可能-10）",
                        " · Femme's Blessing: all three glasses are equal; max -10 cannot be avoided by glass choice")
                elif max_safe:
                    best = max(max_safe, key=lambda e: e["score"])
                    tie = sum(1 for e in entries if e["a"] == max_a) > 1
                    if tie:
                        blessing_note = T(
                            "；梵的祝福：最高度数有并列，仍可能无法保证比梵烈",
                            " · Femme's Blessing: highest ABV is tied; being stronger than Femme is not guaranteed")
                    else:
                        blessing_note = T(
                            f"；梵的祝福：主动喝最高度数 {best['a']:+d}，避免上限-10",
                            f" · Femme's Blessing: take the strongest {best['a']:+d} to avoid -10 max")
                else:
                    blessing_note = T(
                        "；梵的祝福：最高杯会喝爆，本轮先保命（上限可能-10）",
                        " · Femme's Blessing: the strongest glass would bust; survival first (max may drop 10)")
        else:
            best = max(entries, key=lambda e: -e["after"]) if entries else None
        for e in entries:
            e["best"] = (e is best)
        out["glasses"] = entries

        if entries:
            if safe and best is not None:
                if best.get("fam_forced_bust"):
                    out["summary"] = T("拿这杯！恶魔剩余杯必然爆醉",
                                       "Take this glass! Femme's remaining glass must bust")
                else:
                    out["summary"] = T(
                        f"推荐选{best['pos']}：{best['g'].get('name')} {best['a']:+d} → "
                        f"{best['after']}/{p_max}（余 {best['margin']}）",
                        f"Pick {pos_txt(best['pos'])}: {drink_txt(best['g'].get('name'))} {best['a']:+d} → "
                        f"{best['after']}/{p_max} ({best['margin']} left)")
            else:
                out["summary"] = T("本轮三杯喝了都会爆醉 —— 考虑用卡或放弃这轮",
                                   "All three glasses bust you — use a card or skip this round")
            if safe and best is not None and best.get("card"):
                out["summary"] += T(f"；喝它得卡：{best['card']}", f" · Grants: {card_txt(best['card'])}")
            if blessing_note:
                out["summary"] += blessing_note

        # ---- 按目标结局覆盖选杯建议
        if entries:
            if mode == "lose_overkill":
                pick = max(entries, key=lambda e: e["after"])
                for e in entries:
                    e["best"] = (e is pick)
                need = (p_max + 10) - p_alc
                out["summary"] = T(
                    f"自爆路线（甜心已死）：选度数最高的杯，玩家醉意需 ≥ {p_max + 10}（还差 {max(0, need)}）",
                    f"Self-destruct route (Darling Died): pick the strongest glass; the player needs ≥ {p_max + 10} "
                    f"({max(0, need)} to go)")
            elif mode == "lose_final" and (d.get("lp") or 0) <= 0:
                pick = max(entries, key=lambda e: e["after"])
                for e in entries:
                    e["best"] = (e is pick)
                out["summary"] = T("残机已为 0：本局输掉即可达成「永劫沉沦」",
                                   "Lives are 0: lose this match to reach \"Perdition\"")
            elif mode in ("overkill", "pukey_finish"):
                need = (f_max + 10) - f_alc
                if need > 0:
                    out["summary"] += T(f"；超醉还差 {need} 点（她需 ≥ {f_max + 10}）",
                                        f" · Overkill in {need} (she needs ≥ {f_max + 10})")
                else:
                    out["summary"] += T("；她已进入超醉区间，收掉这局",
                                        " · She is in Overkill range; finish it")

        # ---- 随机模式：隐藏每杯对应关系，只给度数池/概率/可能得卡
        if not reveal and entries:
            pool = sorted(e["a"] for e in entries)
            n = len(pool)

            def bust_at(a):
                if a < 0:
                    return False
                return (p_alc + a >= p_max) if BUST_ON_EQUAL else (p_alc + a > p_max)

            bust_cnt = sum(1 for a in pool if bust_at(a))
            evv = (sum(pool) / n) if n else 0.0
            drinks = []
            seen = set()
            for e in entries:
                nm = e["g"].get("name")
                if nm and nm not in seen:
                    seen.add(nm)
                    dc = drink_card(nm)
                    drinks.append({"name": nm, "a": e["a"],
                                   "card": dc["card"] if dc else None,
                                   "soul": dc["soul"] if dc else None,
                                   "want": bool(dc and dc["card"] in want_cards)})
            drinks.sort(key=lambda x: x["a"])
            cards_seen = []
            for dkr in drinks:
                if dkr["card"] and dkr["card"] not in [c["card"] for c in cards_seen]:
                    cards_seen.append({"card": dkr["card"], "soul": dkr["soul"], "want": dkr["want"]})
            for e in entries:
                e["a"] = None
                e["hidden"] = True
                e["best"] = False
                e["bust"] = False
                e["card"] = None
                e["card_soul"] = None
                e["want"] = False
            out["random"] = {"pool": pool, "n": n, "bust": bust_cnt, "ev": evv,
                             "drinks": drinks, "cards": cards_seen}
            out["summary"] = T(
                f"随机模式：位置未知；随机选一杯爆醉概率 {bust_cnt}/{n}，期望 {evv:+.1f}（度数池见下）",
                f"Random mode: positions hidden; random pick bust chance {bust_cnt}/{n}, "
                f"expected {evv:+.1f} (ABV pool below)")

    # ---- 改规则
    if pending_rule:
        raw = pending_rule.get("name") or "?"
        rule = match_rule(raw)
        if rule:
            name, desc = rule_view(rule)
        else:
            name = raw
            desc = T("规则效果见游戏内说明", "See the in-game description")
        out["summary"] = T(
            f"恶魔提出改规则：{name}（{desc}）。左侧「更改」花金币重摇，右侧「接受」直接生效",
            f"Rule change: {name} ({desc}). \"Change\" rerolls for coins; \"Accept\" applies it.")

    if offers:
        ev = evaluate_rules(d, goal, mode, offers)
        if ev:
            out["rule_eval"] = ev
            out["summary"] = ev["line"]

    # ---- 酒瓶组合
    if bottles and stage == "bottle":
        total = sum((b.get("a") or 0) for b in bottles)
        special_cnt = sum(1 for b in bottles if b.get("sp"))
        special = 5 * special_cnt
        cats = [bool(b.get("sp")) for b in bottles]
        same = any(cats.count(c) >= 2 for c in (True, False))
        mult = 1.5 if same else 1.0
        bonus = int((total + special) * mult)
        out["combo"] = {"total": total, "special": special, "mult": mult, "bonus": bonus,
                        "special_cnt": special_cnt}
        out["summary"] = T(f"组合奖励 ≈ +{bonus} 金币（基础 {total} + 特殊 {special}）×{mult}",
                           f"Combo bonus ≈ +{bonus} coins (base {total} + special {special}) x{mult}")
        for b in bottles:
            dc = drink_card(b.get("name"))
            out["bottles"].append({
                "a": b.get("a"), "name": b.get("name"), "sp": b.get("sp"),
                "card": dc["card"] if dc else None,
                "soul": dc["soul"] if dc else None,
                "want": bool(dc and dc["card"] in want_cards),
            })

    # ---- 手牌
    for c in cards:
        cid = c.get("id")
        usable = card_usable(c, p)
        name, desc = card_info(cid, c.get("name"))
        hint = ""
        need = c.get("req")
        if cid == 1:
            hint = T("浮窗已给真值；仅作「未开封酒杯」前置或叠卡用" if usable else f"醉意需 {need}",
                     "The overlay shows true values; only for face-down setups or stacking" if usable
                     else f"Needs {need} intoxication")
        elif cid == 2:
            lows = sorted((effective_glass_abv(g) or 0) for g in glasses)
            if usable and len(lows) >= 2 and p_alc + lows[0] + lows[1] < p_max - 2:
                hint = T("可选：两杯都低，窗口安全", "Optional: both other glasses are low, safe window")
            else:
                hint = T("慎用：可能连喝两杯，注意上限", "Careful: may drink two glasses; watch your max")
        elif cid == 3:
            if usable and p_alc / p_max >= 0.7:
                hint = T("推荐：接近上限，降醉意保命（上限会永久-3）",
                         "Recommended: near max, cool down to survive (max -3 forever)")
            elif usable:
                hint = T("暂不需要，可留着应急", "Not needed now; keep for emergencies")
            else:
                hint = T(f"醉意需 {need}", f"Needs {need} intoxication")
        elif cid == 9:
            if not usable:
                hint = T(f"醉意需 {need}", f"Needs {need} intoxication")
            elif (f_max - f_alc) <= max(8, p_alc):
                hint = T("推荐：把醉意甩给她，可能直接超醉",
                         "Recommended: dump your intoxication on her, likely Overkill")
            else:
                hint = T("斩杀或保命用", "For finishing or saving yourself")
        elif cid == 6:
            if usable and glasses and all((p_alc + (effective_glass_abv(g) or 0)) >= p_max for g in glasses):
                hint = T("推荐：这轮必爆，直接跳过饮酒", "Recommended: this round busts you, skip the drink")
            else:
                hint = T("危险轮保命用", "For surviving dangerous rounds")
        elif cid == 8:
            hint = T("赌狗卡：变水或烈酒，配合浮窗真值决定",
                     "Gamble card: Water or Hellspirytus; decide with true values")
        elif cid == 10:
            hint = T("酒杯组合不理想时重抽", "Reroll when the combo is bad")
        elif cid == 5:
            hint = T("干扰选杯 / 逼对手多喝", "Disrupt glass picks / force her to drink more")
        elif cid in (101, 102, 103, 104):
            hint = T("强化卡（被动）", "Passive upgrade")
        elif cid in (201, 202, 203, 204):
            hint = T("负面卡：喝酒时醉意 +2", "Bad card: +2 intoxication when drinking")
        if mode == "cooloff" and cid == 3:
            hint = T("自我亵渎：把醉意上限压到 0（冷静每次 -3，永久累计）",
                     "Self-Pollution: lower your max to 0 with Cool Off (permanent)")
        elif mode in ("overkill", "pukey_finish") and cid == 9:
            hint = T("必留：用来把醉意甩给她，做超醉 / 女神碎片收尾",
                     "Keep: dump intoxication on her for Overkill / Goddess Fragment")
        elif mode == "overkill" and cid == 2:
            hint = T("可先囤自己的醉意，再用呕吐之吻一次性甩给她",
                     "Bank your intoxication, then dump it with Pukey Kiss")
        elif mode in ("lose_overkill", "lose_final") and cid in (3, 6, 9):
            hint = T("这条路线要输：不建议用（会救玩家或转移醉意）",
                     "This route wants a loss: don't use (it saves the player or moves intoxication)")
        out["cards"].append({"name": name, "desc": desc, "req": c.get("req"),
                             "usable": usable, "hint": hint, "id": cid})

    # ---- 弃牌策略（手牌超上限 / 游戏弹出弃牌界面）
    hand_limit = d.get("hand_limit") or d.get("handlimit") or 4
    dinfo = d.get("discard") or {}
    required = int(dinfo.get("required") or 0)
    # disc_active 已在 build_advice 开头按 discard_mode / 已选数算好（弃牌结束后不再显示旧提示）
    over = len(cards) - int(hand_limit or 4)
    if cards and (disc_active or over >= 3):
        counts = {}
        for c in cards:
            counts[c.get("id")] = counts.get(c.get("id"), 0) + 1
        dup_seen = {}
        any_bust = bool(glasses) and all((p_alc + (effective_glass_abv(g) or 0)) >= p_max for g in glasses)
        ratio = p_alc / p_max if p_max else 0
        scored = []
        for idx, c in enumerate(cards):
            cid = c.get("id")
            base = CARD_KEEP_VALUE.get(cid, 30)
            req = c.get("req") or 0
            if cid == 1:
                base -= 12
            elif cid == 3:
                base += 15 if ratio > 0.7 else -5
            elif cid == 2:
                base += 8 if ratio < 0.5 else -12
            elif cid == 9:
                base += 20 if (f_max - f_alc) <= 12 else -10
            elif cid == 6 and any_bust:
                base += 15
            elif cid == 10 and any_bust:
                base += 10
            if req > p_max:
                base -= 30
            elif req > p_alc:
                base -= 5
            # 按目标结局调整留牌价值
            if mode == "cooloff" and cid == 3:
                base += 30
            elif mode in ("overkill", "pukey_finish") and cid == 9:
                base += 30
            elif mode in ("lose_overkill", "lose_final") and cid in (3, 6, 9):
                base -= 25
            dup_seen[cid] = dup_seen.get(cid, 0) + 1
            n = dup_seen[cid]
            mult = 1.0 if n == 1 else (0.6 if n == 2 else 0.35)
            scored.append({"idx": idx, "id": cid, "name": out["cards"][idx]["name"],
                           "score": round(base * mult, 1)})
        order = sorted(scored, key=lambda x: x["score"])
        if disc_active:
            need = required if required > 0 else max(1, over)
            priority = order[:need]
            for s in order[:need]:
                out["cards"][s["idx"]]["discard_mark"] = "弃"
            for s in order[need:]:
                out["cards"][s["idx"]]["discard_mark"] = "留"
        else:
            need = 0
            priority = order[:3]
            for s in priority:
                out["cards"][s["idx"]]["discard_mark"] = "可弃"
        out["discard"] = {
            "active": disc_active,
            "required": required,
            "selected": int(dinfo.get("selected") or 0),
            "need": need,
            "hand_size": len(cards),
            "limit": int(hand_limit or 4),
            "base_limit": not disc_active,
            "priority": [x["name"] for x in priority],
        }
    return out


# ------------------------------------------------------------------ 浮窗
def res_path(name):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    p = os.path.join(base, name)
    return p if os.path.exists(p) else ""


class Overlay:
    def __init__(self):
        self.root = tk.Tk()
        self.root.title("PukeyOverlay")
        _icon = res_path("pukey.ico")
        if _icon:
            try:
                self.root.iconbitmap(_icon)
            except Exception:
                pass
        self.root.withdraw()
        self.root.overrideredirect(True)
        self.root.attributes("-topmost", True)
        self.root.attributes("-alpha", 0.95)
        self.root.configure(bg=BG)

        self.visible = True
        self.clickthrough = False
        self.last_sig = None
        self.last_pos = None
        self.prev_f9 = False
        self.prev_f10 = False
        self.drag = None
        self._gwnd = 0
        self._last_topmost = 0.0
        self.cfg = load_config()
        self.offset = self.cfg.get("offset")   # 相对游戏窗口左上角的偏移 [dx, dy]
        self.goal_key = self.cfg.get("goal") or "goddess"
        if self.goal_key == "cocytus":   # 旧版本误把成就当结局
            self.goal_key = "im_in"
        self.reveal = bool(self.cfg.get("reveal", True))
        self.prev_f8 = False
        self.lang_mode = self.cfg.get("lang") or "auto"
        init_lang(self.cfg)
        self._lang_check = 0.0
        self.scale = float(self.cfg.get("scale") or default_scale())
        self.scale = max(0.65, min(1.30, self.scale))
        self.width = int(WIDTH * self.scale)

        self.f_title = tkfont.Font(family="Microsoft YaHei UI", size=-int(15 * self.scale), weight="bold")
        self.f_body = tkfont.Font(family="Microsoft YaHei UI", size=-int(14 * self.scale))
        self.f_small = tkfont.Font(family="Microsoft YaHei UI", size=-int(12 * self.scale))
        self.f_big = tkfont.Font(family="Microsoft YaHei UI", size=-int(18 * self.scale), weight="bold")
        self.prev_bracket = False
        self.prev_bracket2 = False

        self.outer = tk.Frame(self.root, bg=BG, padx=12, pady=10)
        self.outer.pack(fill="both", expand=True)

        self.root.update_idletasks()
        self.root.deiconify()
        self.root.update()
        self.apply_clickthrough()
        # 启动时不抢游戏焦点
        gw = find_game_window()
        if gw:
            user32.SetForegroundWindow(wt.HWND(gw))
        else:
            # 游戏还没开：先停在屏幕右上角等游戏
            sw = user32.GetSystemMetrics(0)
            self.root.geometry(f"+{max(0, sw - self.width - 40)}+80")
        self.tick()

    # ---------- window
    def hwnd(self):
        try:
            return int(self.root.wm_frame(), 16)
        except Exception:
            return self.root.winfo_id()

    def apply_clickthrough(self):
        set_clickthrough(self.hwnd(), self.clickthrough)
        topmost(self.hwnd())

    def current_goal(self):
        key = "im_in" if self.goal_key == "cocytus" else self.goal_key
        for g in ENDINGS:
            if g["key"] == key:
                return g
        return ENDINGS[-1]

    @staticmethod
    def key_summary(keys):
        blob = " ".join(str(k).lower() for k in keys)
        def has(*subs):
            return any(s in blob for s in subs)
        if has("silver", "gold", "fragment", "goddess", "piece", "keyitem"):
            return ("Keys Silver" + ("✓" if has("silver") else "✗")
                    + " Gold" + ("✓" if has("gold") else "✗")
                    + " Fragment" + ("✓" if has("fragment", "goddess", "piece") else "✗")) \
                if LANG != "zh" else ("钥匙 银" + ("✓" if has("silver") else "✗")
                                      + " 金" + ("✓" if has("gold") else "✗")
                                      + " 碎片" + ("✓" if has("fragment", "goddess", "piece") else "✗"))
        return T(f"钥匙 {len(keys)} 件", f"Keys {len(keys)}")

    def cycle_goal(self, step):
        keys = [g["key"] for g in ENDINGS]
        try:
            idx = keys.index(self.goal_key)
        except ValueError:
            idx = 0
        idx = (idx + step) % len(ENDINGS)
        self.goal_key = ENDINGS[idx]["key"]
        self.cfg["goal"] = self.goal_key
        save_config(self.cfg)
        self.last_sig = None

    def toggle_reveal(self):
        self.reveal = not self.reveal
        self.cfg["reveal"] = self.reveal
        save_config(self.cfg)
        self.last_sig = None

    def toggle_lang(self):
        langs = available_langs()
        try:
            idx = langs.index(LANG)
        except ValueError:
            idx = -1
        code = langs[(idx + 1) % len(langs)]
        load_lang(code)
        self.lang_mode = code
        self.cfg["lang"] = code
        save_config(self.cfg)
        self.last_sig = None

    def apply_fonts(self):
        u = self.scale
        self.f_title.configure(size=-int(round(15 * u)))
        self.f_body.configure(size=-int(round(14 * u)))
        self.f_small.configure(size=-int(round(12 * u)))
        self.f_big.configure(size=-int(round(18 * u)))

    def set_scale(self, s):
        s = max(0.65, min(1.30, round(s, 2)))
        if abs(s - self.scale) < 0.001:
            return
        self.scale = s
        self.width = int(WIDTH * s)
        self.apply_fonts()
        self.cfg["scale"] = s
        save_config(self.cfg)
        self.last_sig = None

    def adjust_scale(self, delta):
        self.set_scale(self.scale + delta)

    def grip_start(self, e):
        self._grip = (e.x_root, self.width)

    def grip_move(self, e):
        if getattr(self, "_grip", None):
            self.width = max(MIN_WIDTH, min(MAX_WIDTH, self._grip[1] + (e.x_root - self._grip[0])))

    def grip_end(self, e):
        self._grip = None
        self.set_scale(self.width / float(WIDTH))

    def game_hwnd(self):
        h = self._gwnd
        if h and user32.IsWindow(ctypes.c_void_p(h)):
            return h
        self._gwnd = find_game_window() or 0
        return self._gwnd or None

    def place(self):
        if self.drag is not None:
            return
        hwnd = self.game_hwnd()
        w = self.width
        if not hwnd:
            # 游戏没开：仍然按内容调整尺寸，位置保持不动
            self.outer.update_idletasks()
            h = max(60, self.outer.winfo_reqheight())
            if self.last_pos is None or self.last_pos[2:] != (w, h):
                self.root.geometry(f"{w}x{h}")
                self.last_pos = (self.root.winfo_x(), self.root.winfo_y(), w, h)
            return
        r = window_rect(hwnd)
        work = monitor_work_area(hwnd)
        self.outer.update_idletasks()
        w = self.width
        h = max(60, self.outer.winfo_reqheight())
        # 内容超出屏幕高度时自动缩一档（避免底部被裁掉）
        if h > (work.bottom - work.top) - 50 and self.scale > 0.70:
            now = time.time()
            if now - getattr(self, "_last_fit", 0.0) > 1.2:
                self._last_fit = now
                self.set_scale(self.scale - 0.05)
                return
        if self.offset is not None:
            x = r.left + self.offset[0]
            y = r.top + self.offset[1]
        else:
            x_out = r.right + MARGIN
            if x_out + w <= work.right - 4:
                x = x_out
            else:
                x = r.right - w - MARGIN
            y = max(work.top + 8, r.top + 70)
            if y + h > work.bottom - 8:
                y = max(work.top + 8, work.bottom - h - 8)
        # 至少保留 80px 在屏幕内
        x = max(work.left - w + 80, min(x, work.right - 80))
        y = max(work.top, min(y, work.bottom - 40))
        changed = self.last_pos != (x, y, w, h)
        if changed:
            self.root.geometry(f"{w}x{h}+{x}+{y}")
            self.last_pos = (x, y, w, h)
        now = time.time()
        if changed or now - self._last_topmost > 3.0:
            topmost(self.hwnd())
            self._last_topmost = now

    # ---------- 拖动
    def drag_start(self, e):
        self.drag = (e.x_root, e.y_root, self.root.winfo_x(), self.root.winfo_y())

    def drag_move(self, e):
        if self.drag is None:
            return
        x0, y0, wx, wy = self.drag
        nx = wx + (e.x_root - x0)
        ny = wy + (e.y_root - y0)
        self.root.geometry(f"+{nx}+{ny}")
        self.last_pos = None

    def drag_end(self, e):
        if self.drag is None:
            return
        self.drag = None
        hwnd = find_game_window()
        if hwnd:
            r = window_rect(hwnd)
            self.offset = [self.root.winfo_x() - r.left, self.root.winfo_y() - r.top]
            self.cfg["offset"] = self.offset
            save_config(self.cfg)
        self.last_pos = None

    # ---------- widgets
    def clear(self):
        for ch in self.outer.winfo_children():
            ch.destroy()

    def label(self, parent, text, font=None, fg=FG, bg=BG, **kw):
        if "wraplength" not in kw:
            kw["wraplength"] = max(120, self.width - 30)  # 宽度不够时自动换行，避免文字被裁掉
        if LANG != "zh" and isinstance(text, str):
            text = tr(text)
        return tk.Label(parent, text=text, font=font or self.f_body, fg=fg, bg=bg,
                        anchor="w", justify="left", **kw)

    def bar(self, parent, value, maximum, color):
        cv = tk.Canvas(parent, height=7, bg=BG2, highlightthickness=0, bd=0)
        cv.pack(fill="x", pady=(1, 5))
        cv.update_idletasks()
        w = max(10, cv.winfo_width())
        try:
            ratio = max(0.0, min(1.0, value / max(1, maximum)))
        except Exception:
            ratio = 0
        cv.create_rectangle(0, 0, int(w * ratio), 7, fill=color, outline="")

    # ---------- render
    def render(self, d, adv):
        self.clear()
        o = self.outer
        p_max = (adv["p"] or {}).get("max") or 1
        f_max = (adv["fam"] or {}).get("max") or 1

        head = tk.Frame(o, bg=BG)
        head.pack(fill="x")
        title_lbl = self.label(head, T("⣿ 酒诡助手", "⣿ PukeyOverlay"), self.f_title, ACCENT, BG)
        title_lbl.pack(side="left")
        self.label(head, f" {VERSION}", self.f_small, "#6b4d5e", BG).pack(side="left")
        # 游戏 ESC 菜单右上角的「轮」是含挑战跳轮的显示轮次（display_round = 当前层级胜场 + 1）；
        # CurrentRound 在跳轮后可能不更新，旧桥接仍退回它。CurrentTurn 只是对局内 TURN。
        round_no = d.get("display_round")
        if round_no is None:
            round_no = d.get("round")
        if round_no is None:
            round_no = d.get("turn", "?")
        round_txt = T(f"轮{round_no}", f"R{round_no}")
        if adv["stage"] == "other" and adv.get("in_match"):
            stage_txt = T("对局中", "In match")
        else:
            stage_txt = T({"glass": "选杯", "bottle": "选酒组合", "rule": "改规则", "discard": "弃牌", "other": "探索/剧情"}.get(adv["stage"], "等待"),
                          {"glass": "Glasses", "bottle": "Lock-in", "rule": "Rule change", "discard": "Discard", "other": "Explore/Story"}.get(adv["stage"], "Waiting"))
        stage_lbl = self.label(head, f"  {round_txt} · {stage_txt}",
                               self.f_small, DIM, BG)
        stage_lbl.pack(side="left")
        close_lbl = tk.Label(head, text="✕", font=self.f_small, fg=DIM, bg=BG, cursor="hand2")
        close_lbl.pack(side="right", padx=(6, 0))
        close_lbl.bind("<Button-1>", lambda e: self.root.destroy())
        if d.get("coins") is not None:
            self.label(head, T(f"金币 {d.get('coins')}", f"Coins {d.get('coins')}"),
                       self.f_small, WARN, BG).pack(side="right")
        for wdg in (head, title_lbl, stage_lbl):
            wdg.bind("<ButtonPress-1>", self.drag_start)
            wdg.bind("<B1-Motion>", self.drag_move)
            wdg.bind("<ButtonRelease-1>", self.drag_end)

        # 目标结局（点击切换，右键反向）
        goal = self.current_goal()
        gen = ending_view(goal)
        gname = gen.get("name") or goal["name"]
        gtype = gen.get("type") or goal["type"]
        ghint = gen.get("hint") or goal["hint"]
        gsteps = gen.get("steps") or goal.get("steps", [])
        grow = tk.Frame(o, bg=BG)
        grow.pack(fill="x", pady=(2, 0))
        glab = tk.Label(grow, text=T(f"目标：{gname}（{gtype}结局） ⇄",
                                     f"Goal: {gname} ({gtype} ending) ⇄"),
                        font=self.f_small, fg=WARN, bg=BG, anchor="w", cursor="hand2")
        glab.pack(side="left")
        glab.bind("<Button-1>", lambda e: self.cycle_goal(1))
        glab.bind("<Button-3>", lambda e: self.cycle_goal(-1))
        self.label(grow, T("  左键/右键切换", "  Click / right-click"), self.f_small, "#6b4d5e", BG).pack(side="left")
        self.label(o, "   " + ghint, self.f_small, DIM, BG).pack(fill="x")

        # 度数透视开关
        rrow = tk.Frame(o, bg=BG)
        rrow.pack(fill="x", pady=(1, 0))
        rtxt = T("开" if self.reveal else "关（随机模式）", "On" if self.reveal else "Off (Random)")
        rlab = tk.Label(rrow, text=T(f"度数透视：{rtxt} ⇄", f"ABV peek: {rtxt} ⇄"), font=self.f_small,
                        fg=WARN if not self.reveal else DIM, bg=BG, anchor="w", cursor="hand2")
        rlab.pack(side="left")
        rlab.bind("<Button-1>", lambda e: self.toggle_reveal())
        self.label(rrow, T("  点击切换（Ctrl+F8）", "  Click to toggle (Ctrl+F8)"),
                   self.f_small, "#6b4d5e", BG).pack(side="left")
        # 语言开关
        lrow = tk.Frame(o, bg=BG)
        lrow.pack(fill="x", pady=(1, 0))
        ltxt = lang_display_name(LANG)
        llab = tk.Label(lrow, text=T(f"语言：{ltxt} ⇄", f"Language: {ltxt} ⇄"), font=self.f_small,
                        fg=DIM, bg=BG, anchor="w", cursor="hand2")
        llab.pack(side="left")
        llab.bind("<Button-1>", lambda e: self.toggle_lang())
        self.label(lrow, T("  点击切换", "  Click to switch"), self.f_small, "#6b4d5e", BG).pack(side="left")

        keys = d.get("owned_keys") or []
        paintings = d.get("seen_paintings") or []
        achieved = d.get("achieved_endings")
        if keys or paintings or (isinstance(achieved, list) and achieved):
            bits = []
            if keys:
                bits.append(self.key_summary(keys))
            if paintings:
                bits.append(T(f"画作 {len(paintings)}/3", f"Paintings {len(paintings)}/3"))
            if isinstance(achieved, list) and achieved:
                bits.append(T(f"结局 {len(achieved)}/11", f"Endings {len(achieved)}/11"))
            self.label(o, "   " + " · ".join(bits), self.f_small, "#8a6f80", BG).pack(fill="x")

        tk.Frame(o, bg="#3a2233", height=1).pack(fill="x", pady=6)

        if adv["stage"] == "other" and not adv.get("pending_rule") and not adv.get("in_match"):
            self.label(o, T("当前不在对局中（酒吧探索 / 剧情过场）",
                            "Not in a match (bar exploration / story)"), self.f_body, DIM, BG).pack(pady=(6, 4))
            for step in gsteps[:4]:
                self.label(o, "  · " + step, self.f_small, DIM, BG).pack(fill="x")
            tips = achievement_tips(d, goal["key"])
            if tips:
                self.label(o, T("成就提醒", "Achievement tips"), self.f_small, "#8a6f80", BG).pack(fill="x", pady=(6, 0))
                for tip in tips:
                    self.label(o, "  · " + tip, self.f_small, "#b48aa8", BG).pack(fill="x")
            self.label(o, T("点上方目标可切换结局 · F9 隐藏 · Ctrl+F9 穿透 · Ctrl+F10 退出",
                            "Click the goal to switch · F9 hide · Ctrl+F9 click-through · Ctrl+F10 quit"),
                       self.f_small, "#6b4d5e", BG).pack(fill="x", pady=(10, 0))
            return

        # 双方醉意
        for title, st, color in ((T("玩家", "Player"), adv["p"], GOOD), (T("恶魔", "Femme"), adv["fam"], ACCENT)):
            row = tk.Frame(o, bg=BG)
            row.pack(fill="x")
            self.label(row, title, self.f_body, FG, BG).pack(side="left")
            alc, mx = st.get("alc", 0), st.get("max", 1)
            try:
                ratio = alc / max(1, mx)
            except Exception:
                ratio = 0
            cc = BAD if ratio >= 0.85 else (WARN if ratio >= 0.65 else color)
            self.label(row, f"{fmt_int(alc)} / {fmt_int(mx)}", self.f_body, cc, BG).pack(side="right")
            if st.get("tp") is not None:
                self.label(row, f"  TP {fmt_int(st.get('tp'))}", self.f_small, DIM, BG).pack(side="left")
            self.bar(o, alc, mx, cc)

        if adv["stage"] == "other":
            self.label(o, T("等待动画 / 下一阶段…", "Waiting for animation / next phase…"),
                       self.f_small, DIM, BG).pack(fill="x", pady=(3, 0))

        # 摘要
        if adv.get("summary"):
            box = tk.Frame(o, bg=BG2, padx=8, pady=6)
            box.pack(fill="x", pady=(2, 6))
            self.label(box, adv["summary"], self.f_body, FG, BG2).pack(fill="x")

        # 梵诡评估（可能 1~2 条）
        if adv.get("rule_eval"):
            ev = adv["rule_eval"]
            box = tk.Frame(o, bg=BG2, padx=8, pady=6)
            box.pack(fill="x", pady=(0, 6))
            for r in ev["rules"]:
                self.label(box, T(f"梵诡：{r['name']}", f"Rule: {r['name']}"), self.f_body, ACCENT, BG2).pack(fill="x")
                self.label(box, r["desc"], self.f_small, FG, BG2).pack(fill="x")
                if r.get("note"):
                    self.label(box, "   " + r["note"], self.f_small, DIM, BG2).pack(fill="x")
            stars = "★" * ev["stars"] + "☆" * (5 - ev["stars"])
            self.label(box, f"{ev['rec']}   {stars}", self.f_body,
                       WARN if ev["stars"] >= 3 else DIM, BG2).pack(fill="x")
            self.label(box, T(f"综合严重度 {ev['severity']}/100 · 更改花费 {ev['cost']} · 金币 {ev['coins']}",
                              f"Severity {ev['severity']}/100 · Change {ev['cost']} · Coins {ev['coins']}"),
                       self.f_small, DIM, BG2).pack(fill="x")

        # 酒杯
        if adv["glasses"]:
            rnd = adv.get("random")
            if rnd:
                self.label(o, T("酒杯（随机模式：位置未知）", "Glasses (Random mode: positions hidden)"),
                           self.f_small, DIM, BG).pack(fill="x", pady=(2, 2))
                for e in adv["glasses"]:
                    row = tk.Frame(o, bg=BG, padx=6, pady=3)
                    row.pack(fill="x", pady=1)
                    self.label(row, f"{pos_txt(e.get('pos', ''))} ?", self.f_body, FG, BG).pack(side="left")
                    self.label(row, T("度数未知", "ABV hidden"), self.f_small, DIM, BG).pack(side="right")
                pool_txt = " / ".join(f"{a:+d}" for a in rnd["pool"])
                self.label(o, T(f"度数池：{pool_txt}（三杯随机分配）",
                                f"ABV pool: {pool_txt} (randomly assigned)"), self.f_body, FG, BG).pack(fill="x", pady=(3, 0))
                self.label(o, T(f"随机选一杯：爆醉 {rnd['bust']}/{rnd['n']}，期望 {rnd['ev']:+.1f}",
                                f"Random pick: bust {rnd['bust']}/{rnd['n']}, expected {rnd['ev']:+.1f}"),
                           self.f_small, WARN if rnd["bust"] else GOOD, BG).pack(fill="x")
                if rnd["cards"]:
                    ct = ", ".join(("★" if c["want"] else "") + card_txt(c["card"]) + f" ({soul_txt(c['soul'])})"
                                   for c in rnd["cards"])
                    self.label(o, T(f"可能得卡：{ct}", f"Possible cards: {ct}"), self.f_small,
                               GOOD if any(c["want"] for c in rnd["cards"]) else DIM, BG).pack(fill="x")
                if rnd["drinks"]:
                    dt = "; ".join(f"{drink_txt(d['name'])} {d['a']:+d}" for d in rnd["drinks"])
                    self.label(o, T(f"本轮酒：{dt}", f"This round: {dt}"), self.f_small, DIM, BG).pack(fill="x")
            else:
                self.label(o, T("酒杯（真实度数 / 喝下结果）", "Glasses (true ABV / outcome)"),
                           self.f_small, DIM, BG).pack(fill="x", pady=(2, 2))
                for e in adv["glasses"]:
                    bgc = BG2 if e["best"] else BG
                    row = tk.Frame(o, bg=bgc, padx=6, pady=3)
                    row.pack(fill="x", pady=1)
                    tag = "★" if e["best"] else " "
                    self.label(row, f"{tag}{pos_txt(e.get('pos', ''))} {drink_txt(e['g'].get('name')) or '?'}",
                               self.f_body, FG, bgc).pack(side="left")
                    self.label(row, f"{e['a']:+d}", self.f_big, ACCENT if e["best"] else DIM, bgc).pack(side="left", padx=5)
                    if e["bust"]:
                        self.label(row, T(f"→ {e['after']}/{fmt_int(p_max)} 爆醉", f"→ {e['after']}/{fmt_int(p_max)} BUST"),
                                   self.f_small, BAD, bgc).pack(side="right")
                    else:
                        extra = T(" 逼爆恶魔", " forces her bust") if e.get("fam_forced_bust") else T(f" 余{e['margin']}", f" {e['margin']} left")
                        self.label(row, f"→ {e['after']}/{fmt_int(p_max)}{extra}", self.f_small,
                                   GOOD if e["margin"] > 3 else WARN, bgc).pack(side="right")
                    famtxt = T(f"    恶魔若喝 → {e['fam_after']}/{fmt_int(f_max)}",
                               f"    If Femme drinks → {e['fam_after']}/{fmt_int(f_max)}")
                    if e["fam_bust"]:
                        famtxt += T(f"  超醉 +{max(0, e['fam_over'])}", f"  Overkill +{max(0, e['fam_over'])}")
                    self.label(o, famtxt, self.f_small, DIM, bgc).pack(fill="x")
                    if e.get("card"):
                        star = "★" if e.get("want") else ""
                        self.label(o, T(f"    喝这杯 → 得卡：{star}{e['card']}（{e['card_soul']}）",
                                        f"    Drink this → Card: {star}{card_txt(e['card'])} ({soul_txt(e['card_soul'])})"),
                                   self.f_small, GOOD if e.get("want") else DIM, bgc).pack(fill="x")

                foc = [e for e in adv["glasses"] if e["g"].get("focus")]
                if foc:
                    e = foc[0]
                    self.label(o, T(f"鼠标所指：{e.get('pos', '')} {e['g'].get('name')} {e['a']:+d} → "
                                    f"{e['after']}/{fmt_int(p_max)}{'（爆醉！）' if e['bust'] else ''}",
                                    f"Hovered: {pos_txt(e.get('pos', ''))} {drink_txt(e['g'].get('name'))} {e['a']:+d} → "
                                    f"{e['after']}/{fmt_int(p_max)}{' (BUST!)' if e['bust'] else ''}"),
                               self.f_body, WARN, BG).pack(fill="x", pady=(3, 0))

        # 酒瓶
        if adv["stage"] == "bottle" and adv["bottles"]:
            combo = adv.get("combo") or {}
            self.label(o, T(f"本轮酒组  基础{combo.get('total')} + 特殊{combo.get('special')}"
                            f" ×{combo.get('mult')} = 奖励 +{combo.get('bonus')} 金币",
                            f"Bottles: base {combo.get('total')} + special {combo.get('special')}"
                            f" x{combo.get('mult')} = +{combo.get('bonus')} coins"),
                       self.f_small, DIM, BG).pack(fill="x", pady=(4, 2))
            for i, b in enumerate(adv["bottles"]):
                extra = T(f"  → 得卡：{card_txt(b['card'])}", f"  → Card: {card_txt(b['card'])}") if b.get("card") else ""
                self.label(o, f"  {i + 1}. {drink_txt(b['name'])}  {b['a']:+d}"
                              f"{T('  ★特殊', '  ★Special') if b['sp'] else ''}{extra}",
                           self.f_body, GOOD if b.get("want") else FG, BG).pack(fill="x")

        # 手牌
        if adv["cards"]:
            dd = adv.get("discard")
            header = T("手牌建议", "Hand advice")
            if dd:
                header = (T(f"手牌 {dd['hand_size']} 张（基础上限 {dd['limit']}）",
                            f"Hand {dd['hand_size']} (base limit {dd['limit']})")
                          if dd.get("base_limit") else
                          T(f"手牌 {dd['hand_size']} 张 / 上限 {dd['limit']}",
                            f"Hand {dd['hand_size']} / limit {dd['limit']}"))
            self.label(o, header, self.f_small, DIM, BG).pack(fill="x", pady=(6, 2))
            if dd:
                if dd["active"] and dd["required"] > 0:
                    self.label(o, T(f"⚠ 需要弃 {dd['required']} 张（已选 {dd['selected']}），优先弃：",
                                    f"⚠ Discard {dd['required']} (selected {dd['selected']}); priority:"),
                               self.f_body, WARN, BG).pack(fill="x")
                else:
                    self.label(o, T("⚠ 手牌超上限：出现弃牌提示时优先弃：",
                                    "⚠ Over hand limit: when prompted, discard in this order:"),
                               self.f_body, WARN, BG).pack(fill="x")
                if dd["priority"]:
                    self.label(o, "   " + " → ".join(dd["priority"]), self.f_body, BAD, BG).pack(fill="x")
            for c in adv["cards"]:
                usable = c["usable"]
                bgc = BG2 if usable else BG
                row = tk.Frame(o, bg=bgc, padx=6, pady=3)
                row.pack(fill="x", pady=1)
                self.label(row, ("● " if usable else "○ ") + c["name"], self.f_body,
                           GOOD if usable else DIM, bgc).pack(side="left")
                mark = c.get("discard_mark")
                if mark:
                    mc = BAD if mark == "弃" else (WARN if mark == "可弃" else DIM)
                    self.label(row, T(mark, {"弃": "Discard", "留": "Keep", "可弃": "Can discard"}.get(mark, mark)),
                               self.f_small, mc, bgc).pack(side="right", padx=(4, 0))
                self.label(row, T(f"需{c['req']}", f"Req {c['req']}"), self.f_small, DIM, bgc).pack(side="right")
                if c["hint"]:
                    self.label(o, f"   {c['hint']}", self.f_small, WARN if usable else DIM, BG).pack(fill="x")

        self.label(o, T("拖动标题 · Ctrl+F10 退出 · Ctrl+[ ] 缩放 · 拖 ◢ 调宽",
                        "Drag title · Ctrl+F10 quit · Ctrl+[ ] resize · drag ◢"),
                   self.f_small, "#6b4d5e", BG).pack(fill="x", pady=(6, 0))
        grip = tk.Label(o, text="◢", font=self.f_small, fg=DIM, bg=BG, cursor="size_nw_se")
        grip.pack(anchor="e")
        grip.bind("<ButtonPress-1>", self.grip_start)
        grip.bind("<B1-Motion>", self.grip_move)
        grip.bind("<ButtonRelease-1>", self.grip_end)

    # ---------- loop
    def hotkeys(self):
        f9 = key_down(0x78)
        if f9 and not self.prev_f9:
            if key_down(0x11):
                self.clickthrough = not self.clickthrough
                self.apply_clickthrough()
            else:
                self.visible = not self.visible
                if self.visible:
                    self.root.deiconify()
                else:
                    self.root.withdraw()
        self.prev_f9 = f9
        # Ctrl+F10：退出浮窗（全局生效，不需要先点浮窗）
        f10 = key_down(0x79)
        if f10 and not self.prev_f10 and key_down(0x11):
            self.quit_app()
        self.prev_f10 = f10
        # Ctrl+[ / Ctrl+]：缩小 / 放大浮窗（全局，位置和大小会记住）
        br = key_down(0xDB)
        if br and not self.prev_bracket and key_down(0x11):
            self.adjust_scale(-0.05)
        self.prev_bracket = br
        pl = key_down(0xDD)
        if pl and not self.prev_bracket2 and key_down(0x11):
            self.adjust_scale(0.05)
        self.prev_bracket2 = pl
        # Ctrl+F8：切换度数透视 / 随机模式
        f8 = key_down(0x77)
        if f8 and not self.prev_f8 and key_down(0x11):
            self.toggle_reveal()
        self.prev_f8 = f8

    def quit_app(self):
        try:
            self.root.destroy()
        except Exception:
            pass

    def tick(self):
        if self.lang_mode == "auto" and time.time() - self._lang_check > 2.0:
            self._lang_check = time.time()
            d0 = load_state()
            game_lang = (d0 or {}).get("game_lang") if d0 and d0.get("ok") else None
            want = choose_lang("auto", game_lang, d0 if d0 and d0.get("ok") else None)
            if want != LANG:
                load_lang(want)
                self.last_sig = None
        self.hotkeys()
        if self.drag is None:
            try:
                self.place()
            except Exception:
                pass

            if self.visible:
                d = load_state()
                if d and d.get("ok"):
                    try:
                        adv = build_advice(d, self.current_goal(), self.reveal)
                    except Exception as exc:
                        adv = None
                        print("advice error:", exc)
                    if adv:
                        # 只用“会影响画面”的字段做签名；去掉时间戳等易变字段，避免无意义重绘
                        sig = self.display_sig(d, adv, self.goal_key, self.reveal)
                        if sig != self.last_sig:
                            self.last_sig = sig
                            self.render(d, adv)
                            self.place()
                elif self.last_sig != "waiting":
                    self.last_sig = "waiting"
                    self.clear()
                    wait_head = tk.Frame(self.outer, bg=BG)
                    wait_head.pack(fill="x")
                    wait_title = self.label(wait_head, T("⣿ 酒诡助手", "⣿ PukeyOverlay"), self.f_title, ACCENT, BG)
                    wait_title.pack(side="left")
                    self.label(wait_head, f" {VERSION}", self.f_small, "#6b4d5e", BG).pack(side="left")
                    wait_close = tk.Label(wait_head, text="✕", font=self.f_small, fg=DIM, bg=BG, cursor="hand2")
                    wait_close.pack(side="right", padx=(6, 0))
                    wait_close.bind("<Button-1>", lambda e: self.quit_app())
                    for wdg in (wait_head, wait_title):
                        wdg.bind("<ButtonPress-1>", self.drag_start)
                        wdg.bind("<B1-Motion>", self.drag_move)
                        wdg.bind("<ButtonRelease-1>", self.drag_end)
                    self.label(self.outer, T("等待游戏数据…\n请确认 UE4SS 插件已加载并进入游戏",
                                             "Waiting for game data…\nMake sure UE4SS and PukeyBridge are loaded"),
                               self.f_body, DIM, BG).pack(pady=18)
                    self.label(self.outer, T("拖动标题 · Ctrl+F10 退出 · Ctrl+[ ] 缩放 · 拖 ◢ 调宽",
                                             "Drag title · Ctrl+F10 quit · Ctrl+[ ] resize · drag ◢"),
                               self.f_small, "#6b4d5e", BG).pack(fill="x", pady=(12, 0))
                    grip = tk.Label(self.outer, text="◢", font=self.f_small, fg=DIM, bg=BG, cursor="size_nw_se")
                    grip.pack(anchor="e")
                    grip.bind("<ButtonPress-1>", self.grip_start)
                    grip.bind("<B1-Motion>", self.grip_move)
                    grip.bind("<ButtonRelease-1>", self.grip_end)
                    self.place()
        self.root.after(200, self.tick)

    @staticmethod
    def display_sig(d, adv, goal_key="", reveal=True):
        """稳定的渲染签名：不含 t / 浮点噪声，只在真正影响显示时变化"""
        p = adv["p"] or {}
        fam = adv["fam"] or {}
        glasses = [(g["g"].get("name"), g.get("a"), g.get("pos"), bool(g.get("bust")),
                    bool(g.get("best")), bool(g["g"].get("focus")), bool(g["g"].get("open")),
                    g.get("card"), bool(g.get("want")))
                   for g in adv["glasses"]]
        bottles = [(b.get("name"), b.get("a"), bool(b.get("sp")), b.get("card"), bool(b.get("want")))
                   for b in adv["bottles"]]
        cards = [(c.get("name"), c.get("req"), bool(c.get("usable")), c.get("hint"), c.get("discard_mark"))
                 for c in adv["cards"]]
        rule = adv.get("pending_rule")
        combo = adv.get("combo")
        rnd = adv.get("random")
        rnd_sig = None
        if rnd:
            rnd_sig = (tuple(rnd.get("pool") or []), rnd.get("bust"), rnd.get("n"),
                       tuple(c.get("card") for c in (rnd.get("cards") or [])))
        return repr((
            goal_key, bool(reveal),
            adv["stage"], bool(adv.get("in_match")), d.get("turn"), d.get("coins"),
            d.get("round"), d.get("display_round"),
            p.get("alc"), p.get("max"), p.get("tp"), p.get("bust"),
            fam.get("alc"), fam.get("max"), fam.get("tp"),
            glasses, bottles, cards, adv.get("summary"),
            (rule or {}).get("name") if rule else None,
            combo.get("bonus") if combo else None,
            combo.get("special") if combo else None,
            adv.get("discard"), rnd_sig,
            tuple(r.get("name") for r in (adv.get("rule_eval") or {}).get("rules", [])),
            d.get("rule_cost") if adv.get("rule_eval") else None,
            (adv.get("rule_eval") or {}).get("stars"),
            (adv.get("rule_eval") or {}).get("severity"),
        ))


if __name__ == "__main__":
    Overlay().root.mainloop()
