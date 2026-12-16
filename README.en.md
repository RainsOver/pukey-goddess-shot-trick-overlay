# PukeyOverlay

An unofficial overlay assistant for **Drunken Goddess Reflux / PUKEY GODDESS SHOT TRICK**
(single-player, offline; it only reads game memory and displays information — it never modifies values or plays for the player).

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
- **Gameplay mode**: turn ABV peek off (Ctrl+F8) for a true Russian-roulette feel — the overlay then shows
  only the ABV pool, bust probability, expected value and possible cards
- **Bilingual UI**: Chinese/English, auto-follows the game language, manual toggle available
- Drag by the title, position/scale remembered, F9 hide, Ctrl+F9 click-through, Ctrl+F10 quit

## Install (one file)

Download **`PukeyOverlay-Setup.exe`** from Releases. It bundles UE4SS v4.0.0, the PukeyBridge mod and the overlay.

1. Close the game.
2. Run `PukeyOverlay-Setup.exe` (the installer is Chinese/English and follows the system language; it auto-detects the game folder —
   pink **Install** button = install).
3. Pick where the overlay should live (default: `<game>\Binaries\Win64\PukeyOverlay`) and click install.
4. A desktop shortcut **PukeyOverlay** is created.
5. Start the game from Steam, then double-click the shortcut.

> If the game is under Program Files, run the installer as administrator.
> If Defender warns, choose "Run anyway" (unsigned hobby build).

## Controls

| Key | Action |
| --- | --- |
| `F9` | hide / show overlay |
| `Ctrl + F9` | toggle mouse click-through |
| `Ctrl + F10` | quit overlay |
| `Ctrl + [` / `Ctrl + ]` | shrink / enlarge overlay |
| drag the title | move (position is remembered, relative to the game window) |
| drag ◢ | resize width |
| click the goal row | cycle ending |
| click `ABV peek` / `Language` | toggle peek mode / language |

## Language

The overlay follows the game's language: playing in English shows the English UI, Chinese shows Chinese.
The player can also switch manually with the `Language: English ⇄` row (saved to `overlay_config.json`).

Card and drink names use the **official in-game English FText** (exported from the game with `-culture=en`),
e.g. `Lucifabsinthe`, `Belphemead`, `Asmoretto`, `Satavodka`, `Mammotreau`, `Leviavit`, `Beelzebourbon`.
See `docs/i18n_glossary.md` for the full Chinese/English term table.

## Notes

- Requires UE4SS v4.0.0 (installed by the setup).
- Endings are story spoilers — the goal row is optional.
- Unofficial fan tool; not affiliated with Alliance Arts. Game assets belong to their owners.
- MIT licensed.

## Localization

- Built-in Chinese and English; community language packs are supported.
- Selection: Chinese game -> Chinese; English game -> English; other languages -> use `lang/<code>.json` if present, otherwise fall back to English.
- Language files live in `lang/` next to `PukeyOverlay.exe`. Copy `lang/en.json` to `lang/<code>.json`, translate the values (keep the keys), set `"name"`.
- Format and contribution guide: `docs/LOCALIZATION.md`.
- The installer (`PukeyOverlay-Setup.exe`) is Chinese/English, chosen automatically from the system language.
