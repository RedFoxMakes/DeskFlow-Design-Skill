# DeskFlow Design 2.0

面向摄影师文件工作台的 Codex 设计 Skill，支持 macOS 和 Windows 原生界面的审查、精修与交互复验。

[下载 2.0 安装包](https://github.com/RedFoxMakes/DeskFlow-Design-Skill/releases/download/v2.0.0/deskflow-design-2.0.zip) · [版本说明](CHANGELOG.md) · [主指南](deskflow-design/SKILL.md) · [12 条复验路径](deskflow-design/references/checks.md) · [MIT 许可](LICENSE)

## 能帮你检查什么

从“在一组连拍里选出两张，打星并拖到另一个应用”开始。摄影师需要随时知道自己在看哪个文件、下一步会发生什么、原件在哪里。

| 遇到的问题 | 2.0 的检查方法 |
| --- | --- |
| 收起灵动岛时要不要也显示歌词？ | [核对偏好](deskflow-design/references/preferences.md)的适用范围。讨论中的提议不覆盖已确认的选择 |
| 封面加载完，指针下的播放键变了 | [固定窗口与探测点](deskflow-design/references/surfaces.md)，分别核对控件位置和实际点击对象 |
| A 的封面晚到，覆盖了 C 的内容 | [检查最终写入](deskflow-design/references/state.md)时的会话、对象和请求代次。撤权后也要防止旧内容回填 |
| 日历反向滚动误翻整页 | [分清手势归属](deskflow-design/references/motion.md)，检查惯性、反向接管和透明区域挡点击 |
| 断盘重试多出一份同名 RAW | [核实文件身份](deskflow-design/references/files.md)，重试前对账，区分移除引用、保存副本与删除原件 |
| 后台 CPU 很低，切页仍不流畅 | [分开看空闲与交互](deskflow-design/references/performance.md)，用匿名记录核对首帧、停顿和唤醒 |

[Windows 专项](deskflow-design/references/windows.md)覆盖跨屏缩放、键盘、读屏和文件还原。轻重工作流与浅深色外观分别检查。

## 安装、升级与回退

1. 下载 Release 附件 **deskflow-design-2.0.zip**，或使用[仓库内的同版 ZIP](https://github.com/RedFoxMakes/DeskFlow-Design-Skill/raw/refs/heads/main/deskflow-design-2.0.zip)。仓库根目录的 `deskflow-design.zip` 同步指向当前版本。
2. 已安装旧版时，将原目录完整备份到 Skill 搜索范围外，保留自己的修改。解压安装包至目标项目的 `.agents/skills/`，确认入口为 `.agents/skills/deskflow-design/SKILL.md`。只保留一个同名活动版本。
3. 在该项目打开 Codex，输入 `$deskflow-design` 调用，界面显示 **DeskFlow Design 2.0**。如列表未更新，重启 Codex。详见 [Codex 技能文档](https://developers.openai.com/codex/skills/)。

如需回退，换回原备份或[下载 1.0 安装包](https://github.com/RedFoxMakes/DeskFlow-Design-Skill/raw/9c0c08aefcedd56c1da6be934e9564f736e0585c/deskflow-design.zip)。[旧版源码](https://github.com/RedFoxMakes/DeskFlow-Design-Skill/tree/9c0c08aefcedd56c1da6be934e9564f736e0585c)和 [SHA-256 校验文件](SHA256SUMS)可用于核对版本。

## 三个使用示例

- `$deskflow-design 只审 Windows 收纳页截图，检查“移除”是否会被理解成删除原件，不改代码。`
- `$deskflow-design 给 macOS 双图选片台做精修方案，检查末位不同的 RAW 文件名、受评侧与键盘打星。`
- `$deskflow-design 日历回前台偶尔空白。分别给出撤权、读取失败和主动断开的界面与复验路径。`

也可以克隆本仓库，在根目录直接让 Codex 读取 `deskflow-design/SKILL.md`。只有截图时，实际操作结果应标为待测。

## 验证与维护

普通评审无需 Python。可选脚本使用 Python 3.9+ 标准库，在仓库根目录运行 `python3 verify.py` 复查安装包、文档引用和 CSV 工具。Windows 可用 `py -3 verify.py`。维护者修改源码后，可用 `python3 package.py` 重建版本包与通用包并刷新校验文件。

[布局复算](deskflow-design/references/checks.md)与[空闲采样复算](deskflow-design/references/performance.md)只读取已有数据，不采集桌面活动。请先准备匿名样本。仓库不包含 DeskFlow 应用、用户照片或插画素材。

## 许可与致谢

原创指南与脚本采用 [MIT License](LICENSE)。审查和分轮精修方法参考 Damir Sokolovsky 的 [unslop](https://github.com/heydamir/unslop)（[CC BY 4.0](https://creativecommons.org/licenses/by/4.0/)）。本项目围绕原生桌面摄影工作流独立编写。
