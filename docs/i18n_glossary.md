# PukeyOverlay 中英对照表（v1 草案，待确认）

> 卡名/酒名来自游戏内 FText（`-culture=en` 实测导出）；梵诡名来自英文攻略并与游戏内实测对照；
> 结局名来自英文攻略（游戏内没有可读的结局名 FText，只有结局 ID）。
> 标记 ⚠ 的是我发现和现有中文描述不一致、需要顺手修正的条目。

## 1. 界面通用词

| 中文 | English | 备注 |
| --- | --- | --- |
| 酒诡助手 | PukeyOverlay | 标题保留工具名 |
| 目标 | Goal | 目标结局选择器 |
| 结局 | Ending | |
| 坏结局 / 伪真结局 / 真结局 / 好结局 | Bad / True? / True / Happy ending | |
| 选杯 | Pick a glass | 阶段名 |
| 选酒组合 | Lock-in combo | 阶段名 |
| 改规则 | Rule change | 阶段名 |
| 探索/剧情 | Explore / Story | 阶段名 |
| 等待 | Waiting | |
| 玩家 / 恶魔 | Player / Femme | 游戏角色名 Femme Soule |
| 醉意 | Intoxication | |
| 上限 | Max | |
| 金币 | Coins | |
| 回合 | Turn | |
| 残机 / LP | Lives (candles) | 蜡烛 = candle |
| 手牌 | Hand | |
| 手牌上限 | Hand limit | |
| 弃牌 | Discard | |
| 弃 / 留 / 可弃 | Discard / Keep / Can discard | |
| 需 N | Req N | 卡牌所需醉意 |
| 爆醉 | Bust | |
| 超醉 | Overkill | 超过上限 10 点 |
| 余 N | N left | 离爆醉的余量 |
| 逼爆恶魔 | Force Femme to bust | |
| 恶魔若喝 | If Femme drinks | |
| 喝这杯 → 得卡 | Drink this → Card | |
| 推荐选左/中/右 | Pick Left/Middle/Right | |
| 更改 / 接受 | Change / Accept | 改规则界面 |
| 刷新 | Reroll | |
| 建议刷新 / 建议接受 | Reroll recommended / Accept recommended | |
| 强烈建议刷新 | Strongly reroll | |
| 严重度 / 综合严重度 | Severity / Overall severity | |
| 更改花费 | Change cost | |
| 金币紧张 | Low on coins | |
| 梵诡 | Rule | 游戏内「更改规则」 |
| 度数透视 | ABV peek | 开关 |
| 开 / 关（随机模式） | On / Off (Random mode) | |
| 随机模式 | Random mode | |
| 度数池 | ABV pool | |
| 本轮酒 | This round's drinks | |
| 酒 / 度数（酒精度）| Drink / ABV | |
| 特殊 | Special | 特殊酒 |
| 本轮酒组 | This round's bottles | |
| 基础 / 特殊 / 奖励 | Base / Special / Bonus | 组合金币 |
| 手牌建议 | Hand advice | |
| 钥匙 银/金/碎片 | Keys: Silver/Gold/Fragment | |
| 画作 x/3 | Paintings x/3 | |
| 结局 x/11 | Endings x/11 | |
| 白色之钥 / 黄金之钥 / 女神碎片 | Silver Key / Golden Key / Goddess Fragment | 剧情道具 |
| 受诅咒之魂 | Cursed Soul | |
| 七宗罪之魂 | Sin Soul | |
| 傲慢/怠惰/色欲/愤怒/贪婪/嫉妒/暴食 | Pride / Sloth / Lust / Wrath / Greed / Envy / Gluttony | |
| 地狱的99番胜负 | 99 Showdowns in Hell | 标题菜单 |
| 想开门 / 封闭地狱 / 继续干杯 | Open the door / Close Hell / Keep toasting | 剧情选项 |
| 吞下痛苦 / 畏惧现实的痛苦 | Swallow the pain / Fear the pain of reality | 剧情选项 |
| 拖动标题 | Drag title | 底部提示 |
| 隐藏 / 穿透 / 退出 / 缩放 | Hide / Click-through / Quit / Resize | |

## 2. 卡牌（官方英文名，游戏内实测）

| ID | 中文 | 官方英文 | 牌面效果（英文） | 现有中文描述 |
| --- | --- | --- | --- | --- |
| 1 | 查验 | **Check** | Reveals the contents of a glass. | 辨认一只酒杯里酒的种类 ✓ |
| 2 | 双杯双饮 | **Double-Fist** | Pick two glasses to drink. | 选定 2 杯酒饮用 ✓ |
| 3 | 冷静 | **Cool Off** | Reduces your intoxication and your max intoxication. | 醉意 -8，上限永久 -3 ✓ |
| 4 | 恶魔的祝福 | **Demon's Blessing** | Multiplies a glass's alcohol content. | ⚠ 现写「特殊强化卡」→ 应改为「让一杯酒的度数翻倍」 |
| 5 | 错乱之钟 | **Bell of Confusion** | Makes Femme drink two glasses. | ⚠ 现写「干涉选杯/逼对手多喝」→ 应改为「让恶魔一次喝两杯」 |
| 6 | 碎杯破局 | **Breakthrough** | Smashes a glass so you don't drink that turn. | 打碎酒杯，跳过本轮饮酒 ✓ |
| 7 | 兴奋剂 | **Doping** | Gives you Demon's Liver, reducing intoxication gain. | ⚠ 现写「短时间强化」→ 应改为「获得恶魔之肝，降低醉意增长」 |
| 8 | 天堂地狱 | **Heaven or Hell** | Coins flip: turns a glass into Water or Hellspirytus. | 把一杯酒变成水或地狱生命之水 ✓ |
| 9 | 呕吐之吻 | **Pukey Kiss** | Transfers your intoxication to Femme. | 把自身醉意转移给对方 ✓ |
| 10 | 重置一饮 | **Resetting Shot** | Replaces your hand with different cards. | ⚠ 现写「重抽本轮酒杯」→ 应改为「把手牌换成随机新牌」 |
| 101–104 | 恶魔之肝 Lv.1–MAX | **Demon's Liver Lv.1–MAX** | Passive: reduces intoxication gain. | 被动/强化 ✓ |
| 201–204 | 烂醉 Lv.1–MAX | **Bad Buzz Lv.1–MAX** | Bad card: drinks give +2 intoxication. | 游戏内中文是「烂醉」（旧写法「坏嗡嗡」） |

## 3. 酒（官方英文名 + 度数，游戏内实测）

| 官方英文 | 中文 | 度数 | 七宗罪 | 喝到它得到的卡 |
| --- | --- | --- | --- | --- |
| **Lucifabsinthe** | 路西法苦艾酒 | 1 | Pride | Heaven or Hell |
| **Belphemead** | 贝尔芬格蜂蜜酒 | 1 | Sloth | Bell of Confusion |
| **Asmoretto** | 阿斯莫德杏仁酒 | 1 | Lust | Pukey Kiss |
| **Satavodka** | 撒旦伏特加 | 5 | Wrath | Breakthrough |
| **Mammotreau** | 玛门君度 | 5 | Greed | Demon's Blessing |
| **Leviavit** | 利维坦阿夸维特 | 5 | Envy | Resetting Shot |
| **Beelzebourbon** | 别西卜波本 | 5 | Gluttony | Doping |
| **Hellmouth** | 地狱之口 | 1 | — | — |
| **Hellquila** | 地狱龙舌兰 | 5 | — | — |
| **Hellspirytus** | 地狱生命之水 | 9 | — | — |
| **Water** | 水 | −3 | — | — |
| **Astaquila** | 阿斯塔龙舌兰 | 1 | 规则专用 | — |

## 4. 梵诡（规则）

| 中文（游戏内实测） | 官方英文 | 效果（英文） |
| --- | --- | --- |
| 双倍 | **Double** | Every drink's ABV is doubled; coins earned/spent doubled; next rule comes faster. |
| 三倍 | **Triple** | ABV and coins tripled; next rule on the next turn. |
| 酒后水 | **Water Chaser** | Adds Water (−3) to the drink options. |
| 地狱生命之水 | **Hellspirytus** | Adds Hellspirytus (ABV 9) to the options. |
| 阿斯塔龙舌兰 | **Astaquila** | Halves Femme's intoxication, adds Astaquila with that ABV. |
| 混沌诡计 | **Chaos Trick** | Every card in your hand becomes a random card (never Demon's Liver/Bad Buzz). |
| 殊死一搏 | **Sudden Death** | Only drinks with ABV 5+ can be offered. |
| 脑雾 | **Brain Fog** | Cards need 20 more intoxication to use. |
| 末日 | **Armageddon** | Only Water (−3) and Hellspirytus (9) can be offered. |
| 限制 | **Limit** | You can only use one randomly chosen card type this turn. |
| 恶魔法令 / 恶魔谕令 | **Demon's Decree** | Each drink Femme takes lowers her intoxication instead of raising it. |
| 终杯宣告 | **Last Call** | Femme can only be beaten by Overkill; smaller wins reset her to max−6. |
| 宿醉 | **Hangover** | A random card in your hand becomes Bad Buzz. |
| 梵的祝福 | **Femme's Blessing** | Your max intoxication −10 unless your drink is stronger than Femme's. |
| 诡计税 | **Trick Tax** | Using cards costs coins. |

## 5. 结局（11 个）

> 英文名按 Steam 成就页（hidden achievements）核对；「Cocytus」是成就 #33（首次输后进厕所），不是结局。

| 中文 | 英文 | 类型 |
| --- | --- | --- |
| 永劫沉沦 | **Perdition** | 坏 |
| 为你沉醉 | **Lussuria** | 坏 |
| 重见繁星 | **Riveder le Stelle** | 伪真（TRUE?） |
| 进来了～ | **I'm In** | 坏 |
| 甜心已死 | **Darling Died** | 坏 |
| 自我亵渎 | **Self-Pollution** | 坏 |
| 潘多拉魔盒 | **Pandora's Box** | 坏 |
| 心生地狱 | **Behold, Hell Is Within You** | 坏 |
| 女神重临 | **Goddess Regained** | 真 |
| 失乐园 | **Paradise Lost** | 好 |
| 为地狱干杯 | **A Toast to Hell** | 好 |

## 6. 常用提示句（示例）

| 中文 | English |
| --- | --- |
| 推荐选左：撒旦伏特加 +15 → 40/84（余 44） | Pick Left: Satavodka +15 → 40/84 (44 left) |
| 喝它得卡：碎杯破局 | Grants: Breakthrough |
| 恶魔若喝 → 94/99 超醉 +0 | If Femme drinks → 94/99 Overkill +0 |
| 本轮三杯喝了都会爆醉 —— 考虑用卡或放弃这轮 | All three bust you — use a card or skip this round |
| 随机模式：位置未知；随机选一杯爆醉概率 1/3 | Random mode: positions hidden; random pick bust chance 1/3 |
| 梵诡：终杯宣告 + 脑雾 —— …；更改花费 350（金币 999，剩 649）→ 强烈建议刷新 | Rules: Last Call + Brain Fog — …; change cost 350 (coins 999, 649 left) → strongly reroll |
| 需要弃 2 张（已选 1），优先弃： | Discard 2 (1 selected); discard priority: |
| 这条路线要输：不建议用（会救玩家或转移醉意） | This route wants a loss — don't use (it saves the player or transfers intoxication) |

## 7. 需要确认的点

1. **标题**：英文界面标题用 `PukeyOverlay` 还是 `Drunken Deception Assistant`？我建议 `PukeyOverlay`。
2. **修正中文描述**：上面 ⚠ 的 4 张卡（恶魔的祝福 / 错乱之钟 / 兴奋剂 / 重置一饮）现有中文描述与游戏实际效果不符，是否一并修正？
3. **结局英文名**：游戏内没有可读的结局名 FText，只能用攻略写法；如果英文版玩家有游戏内截图能确认，之后可校准。
4. **人物名**：用 **Femme**（游戏内 Femme Soule），不用 Famm/法姆。
5. **语言切换**：自动跟随游戏语言（英文游戏→英文界面），另提供手动切换行 `Language: 中文 / English`，接受吗？


