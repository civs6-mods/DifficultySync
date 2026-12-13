# DifficultySync · 共享 AI 加成

[简体中文说明](README.zh-CN.md) · [Subscribe on Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=3855665314) · [Download v0.1.1](https://github.com/civs6-mods/DifficultySync/releases/tag/v0.1.1-preview)

Give your civilization the same extra Settlers and Builders as the AI while keeping the combat challenge. Or choose any combination of the supported difficulty bonuses. The AI keeps its bonuses.

**Civilization VI · Gathering Storm · New single-player games · Prince or higher**

The setup screen, tooltips and mod details follow the game language. Supported languages are English, Simplified and Traditional Chinese, Japanese, Korean, French, German, Italian, Spanish, Brazilian Portuguese, Russian and Polish. The [Workshop page](https://steamcommunity.com/sharedfiles/filedetails/?id=3855665314) also offers Latin American Spanish.

## Getting started

1. [Subscribe on Steam](https://steamcommunity.com/sharedfiles/filedetails/?id=3855665314) or install manually. For manual installation, extract the release ZIP. Place the `DifficultySync` folder containing `DifficultySync.modinfo` in `Documents/My Games/Sid Meier's Civilization VI/Mods`. Enable the mod in Additional Content. Use only one installation.
2. Go to **Create Game → Advanced Setup**, select Gathering Storm and choose the difficulty first.
3. Find **Share AI Bonuses** between **Options** and **Game Modes**. Choose a preset under **Preset**.

| Preset | Effect |
| --- | --- |
| Off | Default. Keep the current rules. |
| Starting units only | Share extra starting units. Available from King. |
| All bonuses | Share all supported bonuses and remove the matching penalties for human players. |
| Custom | Set each group to None, Entire group or Pick individually. |

For the Settlers and Builders example, choose **Custom**, switch **Starting units** to **Pick individually**, and check **Settlers** and **Builders**. Leave the other groups off. Changing presets clears hidden selections.

![A three-step guide to sharing just Settlers and Builders](workshop/gallery/01-setup.jpeg)

## How the rules work

| Group | Choices |
| --- | --- |
| Starting units | Settlers, Builders, military units |
| City yields | Production, Gold, Science, Culture, Faith |
| Combat | Strength, experience |
| Penalty relief | Camp clearing rewards, martial law in occupied cities |

With Settler sharing enabled on an Ancient Era Deity start, Gathering Storm gives each side one initial Settler and two more as cities are founded. The supported Harmony in Diversity rules give one extra, for a total of two per side.

**Harmony in Diversity is optional.** It adds options for Scouts, upkeep, Housing, Amenities, Great Person points, strategic resources, early embarkation and automatic theming. Availability depends on difficulty. Setup values are estimates. The active game data determines the actual bonuses, including era scaling.

No map pack is required. The mod uses the built-in setup controls and leaves the original Advanced Setup files intact. Full setup screen replacements may affect the layout. Disable other mods that force extra starting units. City-states, barbarians and the separate AI military duplication mode are outside the scope of this preview. Multiplayer and hotseat are disabled.

## Build and test

Run from the repository root using Python 3.12. Point the test at the game directory containing `Base/Assets`.

```sh
python build.py
python test.py "path/to/Sid Meier's Civilization VI"
```

The build writes setup data, localization, the mod manifest and a ZIP in `dist/`. Edit the language files in [locales](locales) and rebuild to regenerate the setup and mod text. The tests check the package, 210 labels and tooltips in all 12 game languages, five difficulty levels with and without the optional setup flag, and 29 gameplay selection cases using the game's schemas and XML in memory.

The setup section and selected game database changes were also checked locally with Harmony in Diversity and YnAMP. The translations were checked offline. Screen layout in every language, all era transitions and all mod combinations have not been verified in the game.

[Report an issue](https://github.com/civs6-mods/DifficultySync/issues) with your ruleset, difficulty, starting era, selected options and active gameplay mods.
