# Agent Skills

Personal agent skills maintained by SemiStack. Each skill is a portable `SKILL.md`
folder with optional scripts and references.

中文说明见下方。

## Skills

### hive115-transfer

Search authorized HDHive movie/TV resources, rank the best 115 resource, and
transfer it into configured 115 movie or TV folders through a local CLI.

It is useful for requests such as:

- Transfer a movie into 115.
- Transfer a TV series into 115.
- Search HDHive resources and pick the best 4K/HDR/Chinese-subtitle result.
- Bootstrap a new Mac with the bundled `hive115` CLI.
- Refresh HDHive or 115 login state through dedicated Chrome profiles.

### image-subject-assets

Extract the main subject from a normal image, clean it onto a transparent PNG,
and optionally adapt it into Apple platform assets.

It is useful for requests such as:

- Extract a subject into a transparent PNG.
- Generate a macOS menu bar icon.
- Generate in-app brand marks for a home page or settings page.
- Generate iOS/iPadOS Spotlight, Settings, notification, Home Screen, and App Store icon assets.
- Generate macOS `.appiconset` sizes for Dock, Finder, Launchpad, and Spotlight.
- Generate watchOS, tvOS, visionOS, and iMessage icon assets.
- Generate App Store screenshot/product-page canvases for iPhone, iPad, Mac, Apple TV, Apple Watch, and Vision Pro.

The skill includes Apple preset tables and writes an `AssetReport.txt` for preset
outputs with canvas size, visible subject bounds, and margin percentages.

## Install

### Codex Skill Installer

In Codex, ask:

```text
$skill-installer install https://github.com/SemiStack/agent-skills/tree/main/skills/hive115-transfer
$skill-installer install https://github.com/SemiStack/agent-skills/tree/main/skills/image-subject-assets
```

Restart Codex after installation so the skill is discovered.

### Manual Install

```bash
git clone https://github.com/SemiStack/agent-skills.git
mkdir -p ~/.codex/skills
rsync -a agent-skills/skills/hive115-transfer/ ~/.codex/skills/hive115-transfer/
rsync -a agent-skills/skills/image-subject-assets/ ~/.codex/skills/image-subject-assets/
```

Then restart Codex.

## Requirements

`hive115-transfer` requires:

- macOS
- Google Chrome
- Node.js 20+ and npm
- Authorized HDHive and 115 accounts

Run its bootstrap after installation:

```bash
SKILL_DIR="${CODEX_HOME:-$HOME/.codex}/skills/hive115-transfer"
bash "$SKILL_DIR/scripts/bootstrap-hive115.sh"
```

It stores runtime credentials only in macOS Keychain and runtime config under
`~/.config/hive115`.

The bundled script is designed to run through `uv run --with ...`, so it does
not require a checked-in virtual environment. It uses:

- Python 3
- Pillow
- NumPy
- OpenCV
- Optional `rembg[cpu]` for higher-quality local subject extraction

Example:

```bash
uv run --with pillow --with numpy --with opencv-python --with 'rembg[cpu]' python \
  skills/image-subject-assets/scripts/extract_subject_assets.py \
  --input ./source.png \
  --output-dir ./out \
  --basename Subject \
  --preset mac-menu-bar-icon
```

## Security Notes

`hive115-transfer` is intended only for resources and accounts the user is
authorized to access. It does not include credentials, media files, cookies, or
browser profiles. Review any automation before using it with sensitive accounts.

The scripts process local image files and write PNG outputs. The optional
`rembg` path may download a local model cache on first use. Review scripts before
running them on sensitive files, as with any community skill.

## 中文说明

这个仓库用于维护 SemiStack 的个人 Agent Skills。每个 Skill 都是一个可移植的
`SKILL.md` 文件夹，可以附带脚本、参考资料和资源文件。

### hive115-transfer

这个 Skill 用来把已授权的 HDHive 电影 / 电视剧资源转存到 115 网盘。它会通过本地
`hive115` CLI 完成搜索、资源排序、登录态检查、链接提取和 115 接收，尽量减少视觉
自动化和 token 消耗。

适合这些场景：

- 转存一部电影到 115。
- 转存一部电视剧到 115。
- 搜索 HDHive 资源并优先选择 4K / HDR / 中文字幕 / 高码率结果。
- 在新 Mac 上初始化内置 `hive115` CLI。
- 使用固定 Chrome profile 恢复 HDHive 或 115 登录态。

### image-subject-assets

这个 Skill 用来从普通图片中提取主体，生成透明 PNG，并且可以按自然语言目标适配
Apple 平台资源。

适合这些场景：

- 把图片主体抠出来，生成透明背景 PNG。
- 生成 macOS 菜单栏图标。
- 生成 App 首页、设置页里的品牌 logo / brand mark。
- 生成 iOS / iPadOS 的 Spotlight、设置、通知、主屏幕、App Store 图标资源。
- 生成 macOS `.appiconset`，用于 Dock、Finder、Launchpad、Spotlight 等位置。
- 生成 watchOS、tvOS、visionOS、iMessage 相关图标资源。
- 生成 iPhone、iPad、Mac、Apple TV、Apple Watch、Vision Pro 的 App Store 截图 / 产品页画布。

Skill 内置了 Apple 常见图标和商店截图尺寸表。使用 preset 输出时，会额外生成
`AssetReport.txt`，里面包含画布尺寸、主体可见区域、像素边距和百分比边距，方便检查
图形是否太大或太小。

## 安装方式

### 使用 Codex Skill Installer

在 Codex 中输入：

```text
$skill-installer install https://github.com/SemiStack/agent-skills/tree/main/skills/hive115-transfer
$skill-installer install https://github.com/SemiStack/agent-skills/tree/main/skills/image-subject-assets
```

安装完成后重启 Codex，让 Codex 重新发现 Skill。

### 手动安装

```bash
git clone https://github.com/SemiStack/agent-skills.git
mkdir -p ~/.codex/skills
rsync -a agent-skills/skills/hive115-transfer/ ~/.codex/skills/hive115-transfer/
rsync -a agent-skills/skills/image-subject-assets/ ~/.codex/skills/image-subject-assets/
```

然后重启 Codex。

## 依赖

`hive115-transfer` 需要：

- macOS
- Google Chrome
- Node.js 20+ 和 npm
- 已授权的 HDHive 和 115 账号

安装后运行：

```bash
SKILL_DIR="${CODEX_HOME:-$HOME/.codex}/skills/hive115-transfer"
bash "$SKILL_DIR/scripts/bootstrap-hive115.sh"
```

它只把运行时凭证存入 macOS Keychain，配置位于 `~/.config/hive115`。

脚本推荐通过 `uv run --with ...` 运行，不需要在仓库里提交虚拟环境。主要依赖：

- Python 3
- Pillow
- NumPy
- OpenCV
- 可选：`rembg[cpu]`，用于更高质量的本地主体提取

示例：

```bash
uv run --with pillow --with numpy --with opencv-python --with 'rembg[cpu]' python \
  skills/image-subject-assets/scripts/extract_subject_assets.py \
  --input ./source.png \
  --output-dir ./out \
  --basename Subject \
  --preset mac-menu-bar-icon
```

## 安全说明

`hive115-transfer` 仅用于用户有权访问的账号和资源。仓库不包含凭证、媒体文件、
cookie 或浏览器 profile。涉及敏感账号时，建议先审阅自动化逻辑。

脚本只处理本地图片并输出 PNG。可选的 `rembg` 路径首次运行时可能会下载本地模型缓存。
和使用任何社区 Skill 一样，在处理敏感文件前建议先审阅脚本。
