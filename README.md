# DifficultySync · 共享 AI 加成

[简体中文说明](README.zh-CN.md) · [Subscribe on Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=3855665314) · [Download v0.1.0](https://github.com/civs6-mods/DifficultySync/releases/tag/v0.1.0-preview)

Give your civilization the same extra Settlers and Builders as the AI while keeping the combat challenge. Or choose any combination of the supported difficulty bonuses. The AI keeps its bonuses.

**Civilization VI · Gathering Storm · New single-player games · Prince or higher**

The setup controls are in Simplified Chinese. This guide pairs the labels with their English meanings.

## Getting started

1. [Subscribe on Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=3855665314) or install manually. For manual installation, extract the release ZIP. Place the `DifficultySync` folder containing `DifficultySync.modinfo` in `Documents/My Games/Sid Meier's Civilization VI/Mods`. Enable the mod in Additional Content. Use only one installation.
2. Go to **Create Game → Advanced Setup**, select Gathering Storm and choose the difficulty first.
3. Find **共享 AI 加成** between **Options** and **Game Modes**. Choose a preset under **同步方案**.

| Preset | Effect |
| --- | --- |
| 关闭 · Off | Default. Keep the current rules. |
| 只同步开局 · Starting units | Share extra starting units. Available from King. |
| 全部同步 · All | Share all supported bonuses and remove the matching penalties for human players. |
| 自定义 · Customize | Set each group to 不同步 (off), 全组同步 (all) or 逐项选择 (pick individually). |

For the Settlers and Builders example, choose **自定义**, switch **开局单位** to **逐项选择**, and check **开拓者** and **建造者**. Leave the other groups off. Changing presets clears hidden selections.

![A three-step guide to sharing just Settlers and Builders](workshop/gallery/01-setup.jpeg)

## How the rules work

| Group | Choices |
| --- | --- |
| 开局单位 · Starting units | Settlers, Builders, military units |
| 城市产出 · City yields | Production, Gold, Science, Culture, Faith |
| 战斗加成 · Combat | Strength, experience |
| 减免惩罚 · Penalty relief | Camp clearing rewards, martial law in occupied cities |

With Settler sharing enabled on an Ancient Era Deity start, Gathering Storm gives each side one initial Settler and two more as cities are founded. The supported Harmony in Diversity rules give one extra, for a total of two per side.

**Harmony in Diversity is optional.** It adds options for Scouts, upkeep, Housing, Amenities, Great Person points, strategic resources, early embarkation and automatic theming. Availability depends on difficulty. Setup values are estimates. The active game data determines the actual bonuses, including era scaling.

No map pack is required. The mod uses the built-in setup controls and leaves the original Advanced Setup files intact. Full setup screen replacements may affect the layout. Disable other mods that force extra starting units. City-states, barbarians and the separate AI military duplication mode are outside the scope of this preview. Multiplayer and hotseat are disabled.

## Build and test

Run from the repository root using Python 3.12. Point the test at the game directory containing `Base/Assets`.

```sh
python build.py
python test.py "path/to/Sid Meier's Civilization VI"
```

The build writes setup data, localization, the mod manifest and a ZIP in `dist/`. The tests check the package, five difficulty levels with and without the optional setup flag, and 29 gameplay selection cases using the game's schemas and XML in memory.

The setup section and selected game database changes were also checked locally with Harmony in Diversity and YnAMP. A full playthrough, every era transition and all mod combinations remain untested.

[Report an issue](https://github.com/civs6-mods/DifficultySync/issues) with your ruleset, difficulty, starting era, selected options and active gameplay mods.
