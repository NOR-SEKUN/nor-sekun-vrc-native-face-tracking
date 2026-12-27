# VRChat 原生面捕迁移

**NOR-SEKUN · Codex Skill · v2.1.2 · 中文 · 由 AI 生成**

用 Codex 在 Unity 中为 VRChat 角色接入原生面捕（Face Tracking），或从已有面捕方案迁移。你可以先做只读检查，确认目标后再在独立副本上迁移，保留原角色供对照。

[让 Codex 自动安装](#让-codex-自动安装) · [下载 v2.1.2 安装包](https://github.com/NOR-SEKUN/nor-sekun-vrc-native-face-tracking/releases/download/v2.1.2/nor-sekun-vrc-native-face-tracking-v2.1.2.zip) · [发行说明](https://github.com/NOR-SEKUN/nor-sekun-vrc-native-face-tracking/releases/tag/v2.1.2) · [验收清单](skills/nor-sekun-vrc-native-face-tracking/references/acceptance-checklist.md)

## 这个 Skill 能帮你检查什么

- **面捕网格是否用对了**　从动画绑定反查脸部网格。遇到缺键或多个候选时，列出当前引用和差异，请你判断是否漏装、未生成或绑定有误。
- **换网格后捏脸有没有变**　检查网格兼容性，经你确认后在副本上试换。按形态键名称恢复权重，重载后逐项比对。
- **为什么眼睛或嘴不动**　核对输入、动画参数、控制器和 Gesture Manager 实际控制的角色，区分 Unity 模拟结果和仍需在 VRChat 中实测的部分。

## 第一次使用

### 1. 安装到 Codex

#### 让 Codex 自动安装

**复制下面整段文字，发到 Codex 对话里即可。** 无需手动下载、解压或移动文件。

```text
请用 $skill-installer 把下面的 Skill 安装到我的 Codex。
https://github.com/NOR-SEKUN/nor-sekun-vrc-native-face-tracking/tree/main/skills/nor-sekun-vrc-native-face-tracking
若已安装同名 Skill，请核对版本并保留现有文件。完成后请检查 SKILL.md 和配套文件，告诉我安装结果和调用方式。
```

- **安装完成**　在下一条消息里输入 `$nor-sekun-vrc-native-face-tracking`，或直接使用第 2 步的只读检查指令。安装 Skill 这一步不会修改 Unity 工程或安装 Unity MCP。
- **从旧版升级**　从 v2.1.2 起，文件夹名和调用名都加了 `nor-sekun-` 前缀。新版可以单独安装。确认新版可用后，只将确定来自本仓库的旧版移出技能目录备份。若无法确认旧版来源，请保留原文件，直接用新调用名。

#### 手动安装到 Windows

如果无法使用自动安装，可以用浏览器下载 ZIP。手动安装无需 Git。

1. [下载 v2.1.2 安装包](https://github.com/NOR-SEKUN/nor-sekun-vrc-native-face-tracking/releases/download/v2.1.2/nor-sekun-vrc-native-face-tracking-v2.1.2.zip)并解压。无需登录 GitHub。
2. 复制解压后直接包含 `SKILL.md` 的整个 `nor-sekun-vrc-native-face-tracking` 文件夹。如果下载的是 **Code → Download ZIP** 提供的完整仓库，请在 `skills` 下找到这个文件夹。
3. 在资源管理器地址栏输入 `%USERPROFILE%\.codex\skills` 并回车，粘贴刚才的文件夹。若设置了 `CODEX_HOME`，请放到它的 `skills` 子目录。更新旧版时先把旧目录移到技能目录外备份，再放入新版，避免残留旧文件。
4. 核对文件的位置。默认路径应为 `%USERPROFILE%\.codex\skills\nor-sekun-vrc-native-face-tracking\SKILL.md`。同一层还应有 `assets`、`references`、`scripts` 三个文件夹。
5. 在 Codex 新开对话并输入 `$nor-sekun-vrc-native-face-tracking`。若找不到，先检查文件夹是否多套了一层，再重启 Codex。

这个文件夹供 Codex 使用，请勿将它导入 Unity 的 `Assets`。仓库只包含操作说明、模板和核查脚本。请自行准备有使用权限的角色、Unity 工程、VRChat SDK 和所需的面捕资源。

### 2. 先做一次只读检查

打开目标 Unity 工程和场景。从 Hierarchy 复制角色根对象的名称或完整层级路径。将下面方括号内的两处内容换成自己的信息，发给 Codex。

```text
请用 $nor-sekun-vrc-native-face-tracking 先做只读检查。
Unity 工程路径为 [工程目录或 Assets 的完整路径]。
层级里的目标角色为 [角色根对象名称或完整层级路径]。
请确认 MCP 连接、实际使用的脸部网格、缺少的形态键和控制器冲突。
发现异常时把证据和可选操作发给我，先不要改动工程。
```

Unity MCP 让 Codex 读取当前编辑器里的场景和对象。没有连接时，Codex 会先区分工程缺包、服务未运行、编辑器未打开和连接异常。确认需要安装时，会说明准备修改哪个工程以及要装什么。

### 3. 根据检查结果决定下一步

| 你看到的情况 | 可以怎样回复 | Codex 接下来会做什么 |
| --- | --- | --- |
| 提示当前工程缺少 Unity MCP | **安装 MCP** | 备份配置，安装适配版本，核对编译、连接和目标角色 |
| 需要确认面捕包是否漏装或网格是否生成 | **先查安装和生成情况，保留当前网格** | 核查资源版本、生成步骤和构建后的形态键 |
| 找到兼容的专用面捕网格 | **只在副本试换指定网格，保持现有形态键权重** | 核对拓扑、蒙皮、材质和共有键形变，按名称恢复权重并重载复查 |
| 只想在 Unity 里看效果 | **只做 Unity 测试，确认 Gesture Manager 控制的是副本** | 检查实际受控对象、参数和动画响应，标出仍需客户端验证的项目 |

说明原因和授权操作可以分开。回复“可能漏装了”时，Codex 会继续排查。只确认安装 MCP 时，操作范围限于 MCP 安装和连接验证。

### 4. 确认迁移范围

确认目标无误后，可以继续发给 Codex 以下要求。

```text
请在独立副本上迁移到 VRChat 原生面捕，保留原角色、捏脸、手势和口型。
遇到无法确认的绑定请先问我。完成后告诉我副本位置、恢复方法、
权重差异、测试通过项和未验证项。不要上传角色。
```

Codex 会按眼部、嘴部等区域选择直接驱动形态键或转发参数到现有动画。验收时请重点检查单眼闭合、左右视线、张嘴、说话、手势，以及关闭面捕后表情能否恢复。

**如何理解测试结果**　Unity 动画模拟和 Gesture Manager 可以帮助确认动画响应。摄像头、头显输入、VRChat 客户端和远端同步需要分别验证。只完成本地模拟时，报告会把其他环节列为未验证。

## 离线核查工具

日常使用可以让 Codex 运行这两个工具。手动运行时需要 Python 3，仅依赖标准库。请从 `skills/nor-sekun-vrc-native-face-tracking` 目录运行，并将文件名换成自己的本地路径。

| 工具 | 命令与用途 |
| --- | --- |
| [权重校验](skills/nor-sekun-vrc-native-face-tracking/scripts/verify_weights.py) | `python scripts/verify_weights.py before.csv after.csv` 按渲染器路径和键名比较两份 UTF-8 的 `renderer,shape,weight` 表格。退出码 `0` 表示匹配，`1` 表示有差异，`2` 表示输入无效。 |
| [人工检查单](skills/nor-sekun-vrc-native-face-tracking/scripts/build_review.py) | `python scripts/build_review.py review.json check.html` 按[清单字段](skills/nor-sekun-vrc-native-face-tracking/references/review-format.md)生成离线页面。可加入对比图，选择处理方式并填写备注。关闭页面前请导出意见 JSON。 |

权重一致只能说明数值复核通过，仍需检查网格变形和实际外观。离线页面可能包含图片和工程信息，请在本地保存，分享前核对内容与权限。

## 详细说明

- [查看 Skill 完整工作流程](skills/nor-sekun-vrc-native-face-tracking/SKILL.md)
- [Unity MCP 连接、安装与恢复](skills/nor-sekun-vrc-native-face-tracking/references/connection.md)
- [网格异常判断与捏脸保护](skills/nor-sekun-vrc-native-face-tracking/references/mesh-review.md)
- [形态键扫描与迁移路线](skills/nor-sekun-vrc-native-face-tracking/references/discovery-and-mapping.md) · [参数映射表](skills/nor-sekun-vrc-native-face-tracking/references/mapping-template.csv)
- [眼嘴冻结排查、控制器与测试方法](skills/nor-sekun-vrc-native-face-tracking/references/migration-workflow.md)
- [分阶段验收清单](skills/nor-sekun-vrc-native-face-tracking/references/acceptance-checklist.md)
