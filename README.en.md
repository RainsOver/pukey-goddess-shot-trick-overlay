# PukeyOverlay

> 中文说明：[README.md](README.md) · [Latest Release](https://github.com/RainsOver/pukey-goddess-shot-trick-overlay/releases/latest)

An unofficial overlay assistant for **Drunken Goddess Reflux / PUKEY GODDESS SHOT TRICK**
(single-player, offline; it only reads game memory and displays information — it never modifies values, writes saves or plays for the player).

The overlay sits next to the game window and shows:

- **Current effective ABV of all three shot glasses** (including card/rule multipliers such as Demon's Blessing),
  the result of drinking, bust warnings, and what happens if Femme drinks
- **Card usability and advice** (Check / Double-Fist / Cool Off / Demon's Blessing / Bell of Confusion /
  Breakthrough / Doping / Heaven or Hell / Pukey Kiss / Resetting Shot / Demon's Liver / Bad Buzz)
- **Effective card requirements** from the game (card level / max-offset / rules); e.g., Pukey Kiss Lv.1 requires intoxication within 4 of the max
- **Which card each drink grants** (e.g. `Satavodka +5 → Card: Breakthrough`)
- **Femme's Rule suggestions** with reroll-vs-accept star rating and cost (16 rules); **all rules are scored
  dynamically** from the current state — ABV rules are favorable when the player is below half intoxication and
  dangerous near max, card rules depend on hand value / locked cards / usable types / coins, and Femme-related
  rules depend on her current intoxication and distance to bust/overkill
- **Discard priority** when over the hand limit
- **11 ending routes**: click the goal row to switch ending; battle advice adapts
- **Header round**: the round shown on the game's ESC screen (story / 99 Showdowns, including +5/+10 skipped rounds), not the in-match TURN counter
- **Story achievement tips** while exploring (keys, Goddess Fragment, Pandora paintings, Cursed Souls); hidden in Challenge Mode (Level 5)
- **Femme's Blessing**: weighted for its repeated per-turn max loss and the need to take the strongest glass; while active, the
  overlay prefers the strongest glass (survival first if it would bust; normal best when all three are equal)
- **Gameplay mode**: turn ABV peek off (Ctrl + F8) for a true Russian-roulette feel — the overlay then shows
  only the ABV pool, bust probability, expected value and possible cards
- **Bilingual UI**: Chinese / English, auto-follows the game language, manual toggle available
- Drag by the title, position / scale remembered, F9 hide, Ctrl + F9 click-through, Ctrl + F10 quit

![English UI](screenshots/en_ui.png)

## Install (one file)

Download **`PukeyOverlay-Setup.exe`** from [Releases](https://github.com/RainsOver/pukey-goddess-shot-trick-overlay/releases/latest).
It bundles UE4SS v4.0.0, the PukeyBridge mod and the overlay.

1. Close the game.
2. Run `PukeyOverlay-Setup.exe`. The installer is Chinese/English (both UIs are native to the installer and follow the
   system language) and auto-detects the game folder.
3. Pick where the overlay should live (default: `<game>\Binaries\Win64\PukeyOverlay`) and click install.
4. A desktop shortcut **PukeyOverlay** is created.
5. Start the game from Steam, then double-click the shortcut.

> If the game is under Program Files, run the installer as administrator.
> If Defender warns, choose "Run anyway" (unsigned hobby build).

![English Installer](screenshots/setup_en.png)

<details>
<summary>Manual install (advanced / no installer)</summary>

1. Download UE4SS v4.0.0:
   <https://github.com/UE4SS-RE/RE-UE4SS/releases/download/v4.0.0/UE4SS_v4.0.0.zip>
   Unpack it and copy `dwmapi.dll` and the `ue4ss` folder into
   `...\PUKEY_GODDESS_SHOT_TRICK\PUKEY_GODDESS_SHOT_TRICK\Binaries\Win64\`.
2. Run `InstallMod.ps1` (or copy `mod_src\PukeyBridge` to `ue4ss\Mods\` and add `PukeyBridge : 1`
   to `ue4ss\Mods\mods.txt`).
3. Start with `StartGameWithOverlay.bat` (game + overlay) or `StartOverlay.bat` (overlay only).

</details>

## Controls

| Key | Action |
| --- | --- |
| `F9` | hide / show overlay |
| `Ctrl + F9` | toggle mouse click-through |
| `Ctrl + F10` | quit overlay |
| `Ctrl + F8` | toggle ABV peek / random mode |
| `Ctrl + [` / `Ctrl + ]` | shrink / enlarge overlay |
| drag the title | move (position is remembered, relative to the game window) |
| drag ◢ | resize width |
| click the goal row | cycle ending forward (right-click: previous) |
| click `ABV peek` / `Language` | toggle peek mode / language |

## Language

The overlay follows the game's language: playing in English shows the English UI, Chinese shows Chinese.
The player can also switch manually with the `Language: English ⇄` row (saved to `overlay_config.json`).

Card and drink names use the **official in-game English FText** (exported from the game with `-culture=en`),
e.g. `Lucifabsinthe`, `Belphemead`, `Asmoretto`, `Satavodka`, `Mammotreau`, `Leviavit`, `Beelzebourbon`.
See [docs/i18n_glossary.md](docs/i18n_glossary.md) for the full Chinese/English term table.

## Localization

- Built-in Chinese and English; community language packs are supported.
- Selection: Chinese game -> Chinese; English game -> English; other languages -> use `lang/<code>.json` if present, otherwise fall back to English.
- Language files live in `lang/` next to `PukeyOverlay.exe`. Copy [lang/en.json](lang/en.json) to `lang/<code>.json`, translate the values (keep the keys), set `"name"`.
- Format and contribution guide: [docs/LOCALIZATION.md](docs/LOCALIZATION.md).
- The installer (`PukeyOverlay-Setup.exe`) is Chinese/English, chosen automatically from the system language.

## Updating

The version is shown next to the overlay title (e.g. `v1.8.9`).

### Option 1: run the latest `PukeyOverlay-Setup.exe` (recommended — updates both mod and overlay)

1. Close the game (the overlay can stay open).
2. Run the new `PukeyOverlay-Setup.exe`; the game folder is auto-detected and the previous overlay install path is remembered.
3. Click install. UE4SS, the PukeyBridge mod and the overlay exe are overwritten, while:
   - `overlay_config.json` (position, scale, goal, peek mode, language) is kept;
   - `UE4SS-settings.ini` is kept.
4. Restart the game, then double-click the desktop shortcut.

> Note: the installer rewrites `ue4ss\Mods\mods.txt` so that only `Keybinds` and `PukeyBridge` are enabled.
> If the player has other UE4SS mods installed, those entries have to be added back to `mods.txt` after upgrading.

### Option 2: replace only the overlay exe (fastest when the mod did not change)

1. Quit the overlay with `Ctrl + F10`.
2. Download the new `PukeyOverlay.exe` and overwrite the existing file (default
   `<game>\Binaries\Win64\PukeyOverlay\PukeyOverlay.exe`, i.e. the path the desktop shortcut points at).
3. Double-click the desktop shortcut again.

> When the bridge mod (`ue4ss\Mods\PukeyBridge`) changed, Option 1 is required — and the game has to be restarted so
> the new Lua plugin is loaded.

## Uninstall

Close the game, then delete:

- `Win64\dwmapi.dll`
- the `Win64\ue4ss` folder (UE4SS + the PukeyBridge mod)
- the overlay install directory (default `Win64\PukeyOverlay`, or the custom folder chosen during setup)
- the desktop shortcut `PukeyOverlay`

Saves are not affected — the tool only reads in-memory state and never modifies or writes save files.

## Known Limitations

- Game build: `++UE5+Release-5.8-CL-58902052` (Steam 1.0.x). Game updates may change class names / properties and require a new Lua plugin.
- First UE4SS injection may add a few seconds to startup; if the game crashes, check `Win64\ue4ss\UE4SS.log`.
- Femme's glass-picking AI is not fully reverse-engineered; "she takes the lowest glass" is an approximation.
- Card effect numbers are not fully published; some cards only get directional hints.
- The overlay is click-through **off** by default (so the title can be dragged); press `Ctrl + F9` when it overlaps the game.
- The overlay only redraws when state actually changes (round / intoxication / glasses / hand / hover), so idle CPU is close
  to zero (~0.2% measured).
- `ue4ss\Mods\mods.txt` is rewritten by the installer (only `Keybinds` + `PukeyBridge`), which matters for players with other UE4SS mods.

## Notes

- Requires UE4SS v4.0.0 (installed by the setup).
- Endings are story spoilers — the goal row is optional.
- Unofficial fan tool; not affiliated with Alliance Arts. Game assets belong to their owners.
- MIT licensed — see [LICENSE](LICENSE).
