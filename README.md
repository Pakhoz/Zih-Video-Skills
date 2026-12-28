# Zih 本地剪辑 Skill 插件

把这一句发给运行在剪辑电脑上的 Codex。

> 请下载 https://github.com/Pakhoz/Zih-Video-Skills ，审查代码后按 README 的「完整安装」在本机安装全部 5 个 Skill 和依赖，执行验收并报告结果，保留已有配置，登录和付费步骤留给我。

适用 Windows x64，macOS 可按平台调整。安装由 Codex 和 install.py 配合完成。Zih 自带 18 个命令，第三方组件从各自来源获取，版本可能随上游变化。剪映、EGO 和账号插件需要客户端或授权。仅运行 install.py 不会配置这些服务。

## 完整安装

请 Codex 执行下列全部步骤。使用本机终端，检查代码和下载来源。某个组件失败时继续独立步骤，最后修复和复测。不要上传用户素材、切换账号、提交付费任务、覆盖已有技能或关闭安全防护。

1. 用当前 Codex 的 MCP 管理工具查看全部服务，含禁用项，按服务名、别名及启动包识别剪映。遵循 [剪映官方安装指南](https://jianying.com/jianying-pc-mcp.md) 的先后次序。已有服务时保留原配置，若缺配套技能则报告。无法读取配置时仅暂停剪映部分。
2. 确认操作系统、磁盘和硬件。用可信包管理器或官方安装器补齐 Git、Bash、Python 3.11/3.12、pip、venv、FFmpeg 和 ffprobe、Node.js LTS、npm、npx、pnpm、Codex CLI。Windows 检查 PowerShell 7 和 VC++ 运行库。可用 winget search 确认 Git.Git、Python.Python.3.12、Gyan.FFmpeg、OpenJS.NodeJS.LTS 等标识后逐项安装缺项。macOS 可用 Homebrew。刷新 PATH，实测版本。确保 Bash 能调用 python3 和 FFmpeg，检查字体、drawtext、subtitles、libx264 和 AAC。缺外部动态库时根据具体报错补齐。
3. 在新目录克隆本仓库。进入仓库，记录 git rev-parse HEAD。选择全新或此前 Zih 专用的工作目录。Windows 运行 `py -3.12 -B install.py`，macOS 可用 `python3.12 -B install.py`。若使用 3.11 相应替换。可加 `--root "工作目录"` 和 `--skills "当前 Codex 用户技能目录"`，默认 ~/Zih-Studio 与 $CODEX_HOME/skills 或 ~/.codex/skills。确认实际客户端会发现该目录。仅离线安装 Zih 时用 --local-only。
4. 检查工作目录的 install-manifest-*.json。安装器创建项目目录、zih-edit、[read-video](https://github.com/chitienhsiehwork-ai/read-video)、[remotion-markup](https://github.com/remotion-dev/remotion/tree/main/packages/skills/skills/remotion-markup)、.venv 和 remotion 项目。遇到 KEEP 比较文件，不覆盖。补齐 requirements.txt 中失败的依赖并运行 pip check。核对 read-video 的三个脚本和模型配置，按可用 CLI 适配，不能使用时用 Zih 本地抽帧。检查官方 remotion-best-practices 是否可用并按需安装。
5. 按第一步的官方指南安装缺少的剪映专业版、@capcut/jianying-mcp 与 jianying-create。只验证工具列表和只读查询。根据 [EGO Lite 官网](https://lite.ego.app/) 安装支持当前平台的客户端，运行 ego-browser skill 并核对 ego-browser 的 SKILL.md 和 CLI。若缺登录或系统授权，说明具体步骤。
6. 检查 Codex 插件目录的视频理解、Sound、ElevenLabs、图片生成、文档、PDF、表格、演示、电脑操作及 Skill 创建和安装工具。补齐官方可直接安装的免费组件。需要同意条款、登录、订阅或 API 密钥时由用户处理。不要复制他人的配置或安装不明替代品。

## 验收

先用工作目录的虚拟环境运行 `python -B verify.py --out "新的验收目录"`，若技能安装位置不同，加 `--skills "技能根目录"`。脚本自动测试下列本地流程，结果保存在新建子目录，详细日志见 log。它只检查 Whisper 导入，还须单独测试模型和 Remotion、剪映、EGO。已固定 PyAV 16.0.1 和 faster-whisper 1.2.1，避免 PyAV 19.1.0 读取媒体失败。若 npm.cmd 报找不到 npm-cli.js，先修复 Node LTS 安装或使用指向已验证 npm-cli.js 和 npx-cli.js 的临时启动脚本，确认 npm 和 npx 均能输出版本后重试。

使用工作目录 .venv 下的 Python，Windows 在 Scripts，macOS 在 bin。下列命令中的脚本位于已安装的 zih-edit/scripts。测试输出放到新的临时目录。

- 核对 5 个 SKILL.md 和脚本。运行 python studio.py 查看参数表，逐个入口测试 --help。运行 python environment_check.py 实测硬件编码。
- 运行 python render_test.py test.mp4 和 python check.py test.mp4 --decode。测试片为 15 秒竖屏动态图案和测试音。使用 contact_sheet.py 和 extract_frames.py 检查画面。运行 scene_detect.py、video_qc.py 与 audio_check.py，检测结果见 FFmpeg 日志。
- 写入时间轴 JSON 数组，例如 `[{"file":"test.mp4","in":0,"out":3},{"file":"test.mp4","in":5,"out":8,"at":3}]`。源文件相对 JSON 定位，时间单位为秒。先 timeline_check.py 再 rough_cut.py，后者输出 1080×1920。用 `[{"start":0,"end":2,"text":"剪辑测试"}]` 测试 subtitle_export.py，使用 export_video.py 输出干净版、预览和字幕版。检查中文字形及解码。
- 在 remotion 子目录运行 `npx remotion render Zih.jsx Zih title.mp4`，检查 90 帧中文标题。确认模型来源及空间后用 faster-whisper tiny 测试加载，有合适测试语音再转写。只用合成测试素材。
- 生成中文验收报告，记录路径、来源、版本、通过项、失败原因、待授权和待重启项。核实新会话能发现技能。没有实测的项目标记未验证。

## 日常使用

- 使用 Zih 把产品介绍写成 30 秒竖屏脚本，按镜头列旁白、动作、时间和音效。
- 使用 Zih 扫描素材，按景别和可用时间段生成镜头表。
- 使用 Zih 对照定稿和配音做粗剪，缺口单列。
- 使用 Zih 分析参考片每次切镜的动机。
- 使用 Zih 生成一张带时间码的联系表。
- 使用 Zih 制作 3 秒中文标题动画。
- 使用 Zih 生成 SRT 并检查字幕安全区。
- 使用 Zih 查询剪映草稿，不改动工程。
- 使用 Zih 输出带字幕和无字幕两版。
- 使用 Zih 检查成片解码、响度、黑帧和音画同步。

## 恢复与卸载

查看本机清单。仅移走标为 NEW 且确认未修改的技能，KEEP 保留。单独备份项目后再处理虚拟环境和依赖。MCP、系统软件、模型与账号插件独立管理。清单含本机路径，请勿公开。
