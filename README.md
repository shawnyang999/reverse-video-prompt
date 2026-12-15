# 反推提示词 / reverse-video-prompt

一个 WorkBuddy Skill：从一条参考短视频反推出**可直接复制到豆包 / 即梦等国产 AI 视频工具的中文提示词**，只反推、不生成视频。

## 它能做什么

- 探测视频参数（宽高 / 9:16 等比例 / fps / 时长）
- 均匀抽帧，逐帧分析人物、场景、镜头、光线、风格
- Whisper 转录台词，并按画面烧录字幕校正中文错字
- 产出结构化中文提示词（人物 / 场景 / 分秒台词时间轴 / 声音 / 画面要求 / 负面排除）
- 把提示词全文直接贴在对话里，一键复制

## 安装

把本仓库的 `reverse-video-prompt/` 目录放到 WorkBuddy 技能目录：

- 用户级：`~/.workbuddy/skills/reverse-video-prompt/`
- 项目级：`<项目>/.workbuddy/skills/reverse-video-prompt/`

也可直接下载 release 里的 `reverse-video-prompt.zip` 解压到上述目录。

## 使用

对 WorkBuddy 说：

> 帮我反推这条视频的提示词：[视频路径]  
> 给我能直接复制到豆包的提示词

触发词：反推提示词、帮我反推、照这个视频出同款提示词、分析这条视频怎么写提示词。

## 依赖

- Python 环境需有 `opencv-python` 与 `openai-whisper`
- 系统需有 `ffmpeg`（Whisper 转录时调用；缺失会导致 `[WinError 2]`）
- 详细环境排坑见 `reverse-video-prompt/references/prompt_guide.md`

## 目录结构

```
reverse-video-prompt/
├── SKILL.md                     # 技能主说明与工作流
├── scripts/analyze_video.py     # 探测 + 抽帧 + 转录脚本
└── references/prompt_guide.md   # 提示词模板、台词校正、环境排坑
```

## License

MIT
