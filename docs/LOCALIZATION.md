# 多语言 / Localization

浮窗内置 **中文** 和 **英文**，并支持社区语言文件。

## 语言选择规则

1. 游戏是**中文** → 浮窗用中文；
2. 游戏是**英文** → 浮窗用英文；
3. 游戏是**其他语言**（日 / 韩 / 法 / 德 / 俄 / 西 / 葡 / 土 / 波…）：
   - 如果 `lang/<语言代码>.json` 存在 → 用该语言；
   - 不存在 → **回退英文**。

也可以在浮窗里点 `Language: … ⇄` 手动切换（会把选择写进 `overlay_config.json` 的 `lang` 字段）。

游戏语言由桥接插件尝试通过 UE 的 `KismetInternationalizationLibrary.GetCurrentLanguage()` 读取（例如 `de-DE`、`ja-JP`）。
**当前部分环境下该接口可能返回空值**（读不到 `game_lang`），此时浮窗会依次回退：
语言包的 `detect` 关键词 → 游戏窗口标题 → 系统语言。
因此社区语言包**建议务必提供 `detect` 列表**（见下文），否则在 `game_lang` 不可用时就只能靠窗口标题 / 系统语言判断。

## 语言文件放哪

和 `PukeyOverlay.exe` 同目录的 `lang/` 文件夹，例如：

```
PukeyOverlay/
├─ PukeyOverlay.exe
└─ lang/
   ├─ en.json     ← 英文模板（随安装包附带）
   ├─ de.json     ← 德语
   └─ ja.json     ← 日语
```

文件按**语言代码**命名：`de.json`、`fr.json`、`ja.json`、`ko.json`、`ru.json`、`pt-BR.json`…
匹配时先找完整代码（`pt-BR.json`），再找主语言（`pt.json`）。

## 怎么做一个新语言

1. 复制 [`lang/en.json`](../lang/en.json) 为 `lang/<语言代码>.json`；
2. 把 `"name"` 改成该语言的语言名（显示在浮窗语言切换里），例如 `"Deutsch"`；
3. 翻译各表中 **key 保持不变、只改 value**（key 是中文原文或卡牌 / 结局 ID；界面标签「玩家」的键已更新，旧语言包里的旧角色标签键仍兼容）；
4. 没翻译的 key 会自动回退英文，可以先交部分翻译；
5. 为语言包补充 `detect` 列表（见下文，强烈建议）；
6. 把文件放进 `lang/` 测试，或直接提 PR 到本仓库的 `lang/` 目录。

## 文件格式

```json
{
  "code": "de",
  "name": "Deutsch",
  "detect": ["Prüfen", "Kotzkuss"],
  "strings": {
    "选杯": "Gläser",
    "玩家": "Spieler",
    "恶魔": "Femme",
    "手牌建议": "Handhinweise"
  },
  "cards": {
    "1": {"name": "Prüfen", "desc": "Zeigt den Inhalt eines Glases."},
    "9": {"name": "Kotzkuss", "desc": "Überträgt die Trunkenheit des Spielers auf Femme."}
  },
  "rules": {
    "双倍": {"name": "Doppelt", "desc": "ABV x2 und Münzen x2; Femmes nächste Regel kommt schneller."}
  },
  "endings": {
    "goddess": {
      "name": "Göttin wiedererlangt",
      "type": "Wahr",
      "hint": "Alle 3 Schlüssel → Hölle schließen → Schmerz schlucken → erneut schließen",
      "steps": ["Alle Schlüssel sammeln"]
    }
  },
  "drinks": {"撒旦伏特加": "Satavodka"},
  "souls": {"色欲之魂Ⅰ": "Lust-Seele I"}
}
```

说明：

- `strings`：界面文案，key 为中文原文（完整键列表见 [lang/en.json](../lang/en.json)）；
- `cards`：key 为卡牌 ID（1–10、101–104、201–204），value 为 `{name, desc}`；
- `rules`：key 为中文规则名（见 `en.json`），value 为 `{name, desc}`；
- `endings`：key 为结局 ID（`perdition`、`lussuria`、`stars`、`im_in`、`darling_died`、`self_pollution`、
  `pandora`、`hell_within`、`goddess`、`paradise`、`toast`），value 为 `{name, type, hint, steps}`；
  旧版配置里的 `cocytus` 仍会自动映射到 `im_in`；
- `drinks`：key 为游戏内中文酒名，value 为该语言的酒名；
- `souls`：key 为中文魂名（`色欲之魂Ⅰ` 等），value 为该语言的名字。

### 建议填写：detect 字段

**强烈建议社区语言包提供 `detect` 列表**。放 2~4 个**该语言独有的游戏内卡名 / 酒名**，
浮窗会用当前对局的卡名 / 酒名去匹配，命中即判定为该语言：

```json
"detect": ["Prüfen", "Kotzkuss"]
```

原因：桥接插件的 `GetCurrentLanguage()` 在当前部分环境下会返回空值，此时浮窗只能依次回退到
`detect` → 游戏窗口标题 → 系统语言。`detect` 是其中最可靠的一环，不填就可能被误判成中文 / 英文。

- 命中 → 用该语言文件；
- 都没命中 → 再看窗口标题 / 系统语言，最后回退英文。

## 测试

- 把游戏切到对应语言（游戏内 Settings → Language Settings），进对局后浮窗应自动切换；
- 或临时在 `overlay_config.json` 里写 `"lang": "de"` 直接指定；
- 缺 key 时会显示英文，方便定位还没翻译的条目。

## 安装器

`PukeyOverlay-Setup.exe` 目前内置**中 / 英双语**，按系统语言自动选择（中文系统 → 中文，其它 → 英文）。
