# DeskFlow Design

面向摄影师文件管理与桌面工作台的 **Codex 设计 Skill**，用于审查、设计和精修 macOS 与 Windows 原生界面。

[下载安装包](https://github.com/RedFoxMakes/DeskFlow-Design-Skill/raw/refs/heads/main/deskflow-design.zip) · [阅读主指南](deskflow-design/SKILL.md) · [查看验收方法](deskflow-design/references/checks.md) · [MIT 许可](LICENSE)

## 它会检查什么

从一条真实操作路径开始。比如从一组连拍里选出两张，打星，加入暂存，再拖给另一个应用。摄影师需要随时知道自己在看哪个文件、下一步会发生什么、原件在哪里。

| 场景 | 精修重点 |
| --- | --- |
| 文件中心 | 让路径、编号和扩展名容易辨认，减少重复说明与装饰框。分别检查轻量和多扩展工作流、浅色与深色外观 |
| 选片台 | 区分受评侧与固定侧，检查打星、筛选、自动下一张和键盘焦点。淘汰只作标记 |
| 桌面与日历 | 保留文件夹套装、节气插画和拖入反馈，检查小尺寸、强对比和读屏体验 |
| 灵动岛 | 检查半程反向、过期回调、点击穿透、跨屏缩放与收起后的后台开销 |
| 文件操作 | 让提示与实际执行计划一致，分清引用、复制、移动和删除，验证离线与部分失败 |

## 在 Codex 中使用

**项目内安装**。下载上方 ZIP，解压到目标项目的 `.agents/skills/`。也可以从本仓库复制整个 [deskflow-design](deskflow-design/) 目录。确认入口路径是 `.agents/skills/deskflow-design/SKILL.md`。在该项目打开 Codex，输入 `$deskflow-design` 调用。若列表未更新，重启 Codex。详见 [Codex 技能文档](https://developers.openai.com/codex/skills/)。

**直接试用**。克隆或下载本仓库，在仓库根目录开启 Codex 对话，附一张界面截图，再输入下面这段话。

> 请读取并遵循 deskflow-design/SKILL.md，按需查阅它引用的资料。只审查附图，指出最影响操作的两处，说明要保留什么、怎么改、如何验收。不要修改代码。

## 三个使用示例

- `$deskflow-design 只审 Windows 灵动岛文件页截图。减少卡片，保留文件夹套装，检查移除操作是否清楚。`
- `$deskflow-design 给 macOS 双图选片台做精修方案。区分受评侧和固定侧，检查打星、淘汰和自动下一张。`
- `$deskflow-design 修复当前工程中灵动岛半程反向时的闪回。保留节气插画，验证减少动态效果和收起后的点击穿透。`

前两例可从截图或描述开始。第三例会涉及代码修改，需在目标应用工程中使用。仓库仅包含设计指南、辅助脚本和安装包，不含 DeskFlow 应用源码、照片或插画素材。

## 如何复验

以文件页的“移除”按钮为例。先核实命令作用。若只解除暂存引用，可改成“从收纳移除”，保留勾号与已选数。再用两份临时样本验证移除后原件仍在。只有截图时，将文件结果列为待测。

在本仓库根目录运行以下命令，可检查安装包与源码是否一致、参考文档链接是否有效，以及性能复算是否正确。需要 Python 3.9 或以上版本，无第三方依赖。Windows 可将 `python3` 换成 `py -3`。

```sh
python3 verify.py
```

可选的 [空闲采样工具](deskflow-design/scripts/idle_report.py) 只读取已有 CSV。输入格式和示例见[复验方法](deskflow-design/references/checks.md)。普通设计审查无需 Python。

## 许可与致谢

本仓库的原创指南与脚本采用 [MIT License](LICENSE)。审查与分轮精修的方法参考 Damir Sokolovsky 的 [unslop](https://github.com/heydamir/unslop)（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)）。本项目围绕原生桌面的摄影工作流独立编写。
