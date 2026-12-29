# 缪斯AIX ｜ 把一次真实提问拍成商业观察短片

同一间房便宜了，早餐还在吗？用一张房卡、一份早餐和三句字幕，练习怎么把一个疑问拍清楚。下面从左到右是封面和三个镜头，均由本包生成。

![订房比价练习的封面、房卡、早餐和结尾](preview.jpg)

**第一次用，下载 [学员版 v1.0.0](https://github.com/keyzii2024-sys/museaix-business-video/raw/refs/heads/main/museaix-business-video-v1.0.0.zip)**，解压到单独的 `museaix-business-video` 文件夹。打开后应直接看到 `SKILL.md` 和 `demo.py`。已解压的同学可以直接开始。

## 用 Codex 做第一条练习

在 Codex 中打开解压后的文件夹，粘贴下面这段话。

> 请先读 README.md 和 SKILL.md，检查本机依赖，在新的练习目录运行 demo.py。打开两版封面并抽看三个镜头，核对字幕、裁切和多余小字。把 6 秒无声练习片和两张封面给我。不要付费，不要发布，也别改源文件。

练习使用虚构情境，不需要账号、旁白和音乐。安装完环境后，渲染可以离线完成。练习用来检查纸纹、撕边、红条、物件入场和字幕节奏。正式作品还需你自己的实测、口播和授权素材。

## 在终端运行

在解压目录打开终端。需要 Python 3.10 或更高版本、C++17、FFmpeg（含 ffprobe 和 libx264）、Cairo、FreeType 和中文字体。

- **macOS** 已安装 Homebrew 时可用 `brew install python ffmpeg cairo freetype pkg-config`。缺编译器时先运行 `xcode-select --install`。
- **Ubuntu / Debian** 可用 `sudo apt install python3 g++ pkg-config libcairo2-dev libfreetype6-dev ffmpeg fonts-noto-cjk`。Windows 可尝试 WSL。首版在 Apple Silicon Mac 上实测，其他平台未实测。
- 缺中文字体或字形异常时，在解压目录的 `fonts/` 中放入可用的中文宋体和黑体，分别命名为 `song.ttf`、`sans.otf`。项目会复制到本机工作目录，请勿随工程转发受限字体。

```sh
python3 -B demo.py ../demo01
```

在相邻的 `demo01/out/` 查看 `demo.mp4`（1080×1920，30 帧/秒）、`9x16.png`、`3x4.png` 和 `film.srt`。目录已存在时换成 `../demo02`。第二次练习可以把 `demo01/plan.json` 的 cover 第三行改成“还含双早吗？”，从解压目录执行以下命令后查看新封面。

```sh
S="$PWD"
(cd ../demo01 && python3 -B "$S/render.py" cover)
```

## 换成你的选题

> 请按 SKILL.md 制作一期商业观察。选题是【填一个真实问题】，我提供【原始截图、录音或链接】，署名用【你的名字】。先核对证据，给我开场、关键转折、两种比例封面和一帧正文。保留必要限定，封面和片内都不要加“产品示意”“场景示意”等小字。缺证据请标出缺口，先不付费、不发布。

也可以从解压目录手动建一个新工程。

```sh
python3 -B episode.py "为什么同一家酒店报了两个价？" ../my-episode --project "$PWD"
```

1. 按[导演笔记](director.md)梳理问题。将原件和核验记录放入新工程的 `sources/`，在 `brief.json` 写顺口的讲稿。参考[往期字幕](ep01.srt)与[发布稿](ep01-post.txt)的节奏，换成自己的事实与署名。
2. 照[工程操作](engine.md)填写 `plan.json`，放入透明 PNG、证据图、字幕和母带。可对照练习工程看完整字段。先出封面和静帧，再做有声样片和整片。初始化只创建空白工程。
3. 按[声音与制作](production.md)准备自己的声音、配乐和拟音。用[审片清单](release.md)检查引用、音画、两版封面及三平台文案。脚本不会登录或发布。

## 版本与使用范围

v1.0.0 包含制作指引、示例、渲染源码、练习与检查脚本。纸张质感和动效可以复用，最终镜头需要根据实际证据、字体和干声调整。未附原片工程、账号、音色、字体、商业音乐和客户资料。事实检索、在线助手与可选的 MiniMax 配音需要联网，服务和费用由使用者自行选择。请先脱敏，并确认声音、图片和音乐可用。

请阅读 [LICENSE](LICENSE)。反馈可在本仓库 Issues 留下系统版本、执行命令和脱敏后的错误信息，勿上传私人原件或凭证。
