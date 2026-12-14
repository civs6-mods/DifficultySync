# DifficultySync · Match the AI’s Bonuses

[![Current Steam Workshop subscribers and public rating](https://raw.githubusercontent.com/civs6-mods/.github/main/assets/workshop/DifficultySync.en.svg)](https://steamcommunity.com/sharedfiles/filedetails/?id=3855665314&l=english) [![Latest release](https://img.shields.io/github/v/release/civs6-mods/DifficultySync?include_prereleases&sort=date&label=Latest%20release&color=2563a1)](https://github.com/civs6-mods/DifficultySync/releases) [![GitHub downloads](https://img.shields.io/github/downloads-pre/civs6-mods/DifficultySync/total?label=GitHub%20downloads&color=08765f)](https://github.com/civs6-mods/DifficultySync/releases)

**English** · [简体中文](README.zh-CN.md) · [Steam Workshop](https://steamcommunity.com/sharedfiles/filedetails/?id=3855665314&l=english) · [Download 0.1.2](https://github.com/civs6-mods/DifficultySync/releases/download/v0.1.2-preview/DifficultySync-0.1.2.zip) · [Issues](https://github.com/civs6-mods/DifficultySync/issues)

**Choose which AI difficulty bonuses your civilization gets in Civilization VI.** Want the extra Settlers and Builders on Deity while keeping the AI’s combat advantage? Check just those two boxes. The AI keeps all its bonuses.

- **Starting units only** gives you the extra units the AI receives at your chosen difficulty.
- **Custom** lets you pick whole groups or individual bonuses. Share Production alone, or earn extra combat XP while leaving combat strength unchanged.
- **All bonuses** shares every supported bonus available in this game and removes the corresponding penalties for human players.

**0.1.2 · Single-player preview · Windows Steam · Gathering Storm**. Start a new game on Prince or higher. Supports all 12 game languages and works with [Harmony in Diversity](https://steamcommunity.com/sharedfiles/filedetails/?id=2465378070).

> Enjoy choosing your own difficulty bonuses? Give DifficultySync a **⭐ Star** at the top right of this page to support the project. Thank you!

## See it in game

Open **Create Game → Advanced Setup**. Find **Match the AI’s Bonuses** between **Options** and **Game Modes** on the right. Sharing is off by default. Choose your difficulty first.

![The Custom panel in Chinese. The two checked boxes at the top select Settlers and Builders. Near the bottom, combat XP is checked and combat strength is unchecked.](workshop/gallery/02-create-game.png)

This example uses Deity with Harmony in Diversity. The two checks at the top add Settlers and Builders. The third check grants **+50% combat XP**, helping units level up faster. **+4 combat strength** remains unchecked, so the AI keeps that advantage.

**Want just the Settlers and Builders?**

1. Set **Preset** to **Custom**.
2. Under **Starting units**, choose **Pick individually** and check **Settlers** and **Builders**.
3. Set **Combat** and the other groups to **None** to keep the original combat and yield rules.

[Three-step guide in Chinese](workshop/gallery/01-setup.jpeg) · [0.1.2 release notes](https://github.com/civs6-mods/DifficultySync/releases/tag/v0.1.2-preview) · [All releases](https://github.com/civs6-mods/DifficultySync/releases)

## Installation & use

**Steam Workshop** — [Subscribe on Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=3855665314&l=english), wait for the download, then enable **Match the AI’s Bonuses** in **Additional Content → Mods**. Create a new single-player game.

**Manual installation**

1. Close the game and download [DifficultySync-0.1.2.zip](https://github.com/civs6-mods/DifficultySync/releases/download/v0.1.2-preview/DifficultySync-0.1.2.zip).
2. Extract the `DifficultySync` folder into `Documents/My Games/Sid Meier's Civilization VI/Mods`. Check that you have `Mods/DifficultySync/DifficultySync.modinfo`.
3. Enable the mod under **Additional Content → Mods**, choose Gathering Storm and Prince or higher, and open Advanced Setup.

Use one installation method. When updating manually, replace your old local copy. Playing the mod does not require Python.

## What you can share

**Starting units only** is available from King. In **Custom**, each group can be set to **None**, **Entire group** or **Pick individually**. Hover over a group option to preview the values. Switching presets clears selections that become hidden.

| Group | Individual options |
| --- | --- |
| Starting units | Settlers, Builders, military units |
| City yields | Production, Gold, Science, Culture, Faith |
| Combat | Combat strength, combat XP |
| Penalty relief | Full rewards for clearing barbarian camps, removal of the difficulty penalty for martial law in occupied cities |

With Harmony in Diversity, the available options also include Scouts, city upkeep, Housing, Amenities, Great Person points, strategic resources, early embarkation for Settlers and Builders, and automatic theming. The selection depends on difficulty. City yields follow the mod’s era scaling.

### Why do I get two Settlers on Deity instead of three?

With **Settlers** enabled on an **Ancient Era Deity** start, the number after the plus sign counts extra units. Each side receives the following.

| Rules | Initial Settler | As cities are founded | Total per side |
| --- | --- | --- | --- |
| Standard Gathering Storm | 1 | +2 | **3** |
| Supported Harmony in Diversity rules | 1 | +1 | **2** |

Seeing a single Settler at the start is normal. The active rules determine the timing and number of extra units.

## Compatibility

| Environment | What to expect |
| --- | --- |
| Maps and UI | No map pack or YnAMP dependency. DifficultySync uses built-in controls. Mods that replace the entire setup screen may affect the layout. |
| Other starting unit mods | Disable mods that force extra units onto human players. Otherwise you may receive units even when their boxes are clear. |
| Other rules | City-states, barbarians, civilization abilities and the separate AI military duplication mode remain unchanged. |
| Multiplayer and saves | Multiplayer and hotseat are disabled. Choose bonuses in a new single-player game. Migration of existing saves is untested. |

**0.1.2** renames the mod and its setup section to **Match the AI’s Bonuses** and updates the Workshop cover. Existing subscriptions carry over. Gameplay rules and bonus values are unchanged.

**0.1.1** localizes mod details, the section heading, options and tooltips in English, Simplified Chinese, Traditional Chinese, Japanese, Korean, German, French, Italian, Spanish, Brazilian Portuguese, Russian and Polish. The Workshop also has a Latin American Spanish page.

## Development & feedback

[Report an issue](https://github.com/civs6-mods/DifficultySync/issues) with your difficulty, starting era, setup screenshot, active mods and steps to reproduce. For Settler counts, include how many cities you’ve founded.

[Game files](src/DifficultySync) · [Translations](locales) · [Workshop text and images](workshop) · [Build script](build.py) · [Offline tests](test.py)

<details>
<summary>Building and testing</summary>

Run from the repository root using Python 3.12. Point the test at the game directory containing `Base/Assets`.

```sh
python build.py
python test.py "path/to/Sid Meier's Civilization VI"
```

After editing `locales/`, rebuild to regenerate the setup parameters, localized text, manifest and ZIP in `dist/`. The tests use local game schemas and XML in memory. They cover 210 strings in each of 12 languages, five difficulty levels with and without the Harmony in Diversity setup flag, and 29 gameplay selection cases.

The setup section, difficulty changes, checkboxes and selected new-game database rules were also checked in a game with Harmony in Diversity and YnAMP. The layout in every language, all era transitions and all mod combinations still need in-game testing.

</details>

Translation fixes, playtest results and pull requests are welcome. Original code is available under the [MIT License](LICENSE). Game imagery and assets belong to their respective owners. This independent community project is unaffiliated with Firaxis or 2K.
