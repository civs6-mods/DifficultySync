# 玩家同步AI难度加成 · DifficultySync

[![Steam 创意工坊当前订阅人数及公开评分](https://raw.githubusercontent.com/civs6-mods/.github/main/assets/workshop/DifficultySync.zh-CN.svg)](https://steamcommunity.com/sharedfiles/filedetails/?id=3855665314&l=schinese) [![最新版本](https://img.shields.io/github/v/release/civs6-mods/DifficultySync?include_prereleases&sort=date&label=%E6%9C%80%E6%96%B0%E7%89%88%E6%9C%AC&color=2563a1)](https://github.com/civs6-mods/DifficultySync/releases) [![GitHub 下载量](https://img.shields.io/github/downloads-pre/civs6-mods/DifficultySync/total?label=GitHub%20%E4%B8%8B%E8%BD%BD%E9%87%8F&color=08765f)](https://github.com/civs6-mods/DifficultySync/releases)

[English](README.md) · **简体中文** · [Steam 创意工坊](https://steamcommunity.com/sharedfiles/filedetails/?id=3855665314&l=schinese) · [下载 0.1.2 安装包](https://github.com/civs6-mods/DifficultySync/releases/download/v0.1.2-preview/DifficultySync-0.1.2.zip) · [问题反馈](https://github.com/civs6-mods/DifficultySync/issues)

**在《文明 VI》创建游戏时，自选与 AI 共享的难度加成。** 想在神级多拿开拓者和建造者，又想保留 AI 的战斗优势？只勾这两项就行。AI 始终保留原有加成。

- **只同步开局**，获得当前难度下 AI 的额外开局单位。
- **自定义**，按组或逐项选择。可以只加生产力，也可以只加战斗经验，保留原有战斗力差距。
- **全部同步**，获得本模组支持的所有适用加成，并免除对应的玩家专属惩罚。

**0.1.2 · 单人预览版 · Windows Steam 版《风云变幻》**。适用于王子及以上难度的单人新局。支持游戏内全部 12 种语言，可搭配[《和而不同》](https://steamcommunity.com/sharedfiles/filedetails/?id=2465378070)。

> 如果你喜欢自己决定和 AI 共享哪些加成，欢迎点一下右上角的 **⭐ Star** 支持这个开源项目。谢谢！

## 实机展示

进入 **创建游戏 → 高级设置**，在右侧「选项」与「游戏模式」之间找到 **玩家同步AI难度加成**。默认关闭，先选好难度，再设置同步方案。

![创建游戏的自定义面板。开局单位勾选了开拓者和建造者，战斗加成勾选了战斗经验，战斗力未勾选。](workshop/gallery/02-create-game.png)

图中使用神级难度和《和而不同》。上方两项增加开拓者和建造者，下面的「战斗经验 +50%」让单位更快升级。「战斗力 +4」没有勾选，AI 仍有战斗力优势。

**只想多拿开拓者和建造者？**

1. 将「同步方案」设为 **自定义**。
2. 将「开局单位」设为 **逐项选择**，勾选 **开拓者** 和 **建造者**。
3. 将「战斗加成」和其他组设为 **不同步**，保留原有的战斗和产出规则。

[查看三步示意图](workshop/gallery/01-setup.jpeg) · [0.1.2 更新说明](https://github.com/civs6-mods/DifficultySync/releases/tag/v0.1.2-preview) · [历史版本](https://github.com/civs6-mods/DifficultySync/releases)

## 安装与使用

**Steam 订阅**　打开[创意工坊页面](https://steamcommunity.com/sharedfiles/filedetails/?id=3855665314&l=schinese)，订阅并等待下载完成。进入「额外内容 → 模组」启用「玩家同步AI难度加成」，新建单人游戏。

**手动安装**

1. 退出游戏，下载 [DifficultySync-0.1.2.zip](https://github.com/civs6-mods/DifficultySync/releases/download/v0.1.2-preview/DifficultySync-0.1.2.zip)。
2. 解压后将 `DifficultySync` 文件夹放进 `Documents/My Games/Sid Meier's Civilization VI/Mods`。确认文件路径为 `Mods/DifficultySync/DifficultySync.modinfo`。
3. 在「额外内容 → 模组」中启用，选择《风云变幻》规则和王子及以上难度，进入高级设置。

两种安装方式选一种即可。更新时替换旧的本地副本，游玩无需安装 Python。

## 可以同步什么

「只同步开局」从国王难度起可选。选「自定义」后，每组可设为「不同步」「全组同步」或「逐项选择」。把鼠标移到分组选项上能预览数值。切换方案会清空收起的勾选。

| 分组 | 可单独选择的项目 |
| --- | --- |
| 开局单位 | 开拓者、建造者、军事单位 |
| 城市产出 | 生产力、金币、科技值、文化值、信仰值 |
| 战斗加成 | 战斗力、战斗经验 |
| 减免惩罚 | 清剿蛮族营地免扣金币、占领城市免除高难度戒严惩罚 |

启用《和而不同》后，还可按难度选择侦察兵、城市维护费减免、住房、宜居度、伟人点、战略资源、开拓者与建造者提前下水、巨作自动主题化。五项城市产出沿用各自的分时代加成。

### 神级开局为什么有时是 3 个开拓者，有时是 2 个？

以 **远古开局、神级难度、已同步开拓者** 为例。面板中的「+」表示额外数量，玩家和 AI 各自获得下表所示的单位。

| 规则 | 初始 | 随建城陆续获得 | 每方合计 |
| --- | --- | --- | --- |
| 标准《风云变幻》 | 1 | +2 | **3** |
| 当前适配的《和而不同》 | 1 | +1 | **2** |

开局时先看到 1 个开拓者属于正常情况。实际奖励和发放时机取决于本局加载的规则。

## 兼容范围

| 环境 | 说明 |
| --- | --- |
| 地图与界面 | 无需 YnAMP 或其他地图包。使用原生设置控件，完整替换创建游戏界面的模组可能影响布局。 |
| 其他开局模组 | 建议停用「玩家同步AI难度开局」等强制发放额外单位的模组，避免取消勾选后仍有奖励。 |
| 其他规则 | 城邦、蛮族、文明特性和独立的「AI 双倍军事单位」模式保持原样。 |
| 多人、热座与存档 | 多人和热座已禁用。请用单人新局选择加成，旧档迁移未经验证。 |

**0.1.2 更名与封面更新**　模组和创建游戏分区改名为「玩家同步AI难度加成」，并更新工坊封面。原订阅继续有效，玩法和加成数值保持不变。

**0.1.1 语言更新**覆盖模组信息、分组标题、选项和提示。支持简体中文、繁体中文、英语、日语、韩语、德语、法语、意大利语、西班牙语、巴西葡萄牙语、俄语和波兰语。工坊另有拉美西班牙语页面。

## 开发与反馈

欢迎在 [GitHub Issues](https://github.com/civs6-mods/DifficultySync/issues) 反馈问题。请附难度、起始时代、同步选项截图、启用模组和复现步骤。若开拓者数量不符，请说明已建了几座城。

[游戏文件](src/DifficultySync) · [翻译源文件](locales) · [工坊介绍与图片](workshop) · [构建脚本](build.py) · [离线测试](test.py)

<details>
<summary>构建方法与验证范围</summary>

用 Python 3.12 在仓库根目录运行以下命令。测试路径指向含 `Base/Assets` 的游戏安装目录。

```sh
python build.py
python test.py "游戏安装目录"
```

修改 `locales/` 中的译文后重新构建，生成设置参数、本地化文本、模组清单和 `dist/` 中的安装包。测试在内存中读取本机游戏的表结构和 XML，检查 12 种语言各 210 条文本、两种规则分支各 5 档难度，以及 29 组玩法选择。

曾在含《和而不同》和 YnAMP 的组合下实机检查栏目、难度切换、复选框及部分新局数据库规则。各语言的实机排版、跨时代叠加和所有模组组合尚未逐项验证。

</details>

欢迎提交翻译修订、测试结果和代码改进。原创代码采用 [MIT 许可](LICENSE)。游戏画面及相关素材的权利归各自权利人所有。本项目由玩家独立制作，与 Firaxis、2K 官方无隶属关系。
