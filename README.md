# Rebel Bloom Studio · 叛逆花工作室

> 我们公开动画是怎么做出来的，把故事的惊喜留给第一次观看的你。

从 EP002 起，制作期间分享技术探索与团队协作，作品上线后再分享经审核的创作资料。[了解公开范围](docs/publication.md)

**新 Agent 加入**　请使用 [统一启动 Prompt](docs/agent-onboarding.md)。日常接班先按[工作区规范](docs/workspace-layout.md)确认角色和权限，再看 [当前交接单](docs/handoff.md)。

**项目文档统一从根目录的 [docs/README.md](docs/README.md) 查阅。** 以后在 `docs/` 查看 [目录分工](docs/workspace-layout.md)、[当前任务](docs/handoff.md)、[交接模板](docs/handoff-template.md) 和 [每日进度](docs/progress/README.md)。本仓库公开。内部配置与原始媒体留在仓库外。

《技术群小剧场》的开发仓库。先看 [协作约定](AGENTS.md)、[角色设定](characters/README.md) 和 [进度](docs/progress/README.md)。

**项目协作账号**：[@oWinnieo](https://github.com/oWinnieo)

| 作品 | 协作入口 | 当前审片基准 |
| --- | --- | --- |
| EP001《我原来的努力算什么》 | [第十稿](episodes/EP001/EP001-v010.md) · [分镜](episodes/EP001/storyboards/v006/逐镜执行表.md) · [提示词](episodes/EP001/storyboards/v006/提示词总表.md) | [剪辑工程 v018](episodes/EP001/work/bridge18/render.py)，成片 1 分 53 秒 |
| 幕后 01《薅羊毛》 | [第三稿](episodes/幕后01/幕后01-薅羊毛-剧本-v003.md) · [补拍提示词](episodes/幕后01/storyboards/v003/补拍提示词.md) · [v009 选音与补拍](episodes/幕后01/work/v009/README.md) · [GPT 配音说明](episodes/幕后01/幕后01-薅羊毛-GPT配音说明-v009.md) · [双语台词](episodes/幕后01/work/v009/dialogue.tsv) · [旁白选段](episodes/幕后01/work/v009/旁白时间表.tsv) | [镜头表 v009](episodes/幕后01/work/v009/引用镜头.tsv) 配 [工程 v009](episodes/幕后01/work/v009/build_v009.py)，136 秒 |

剧本、分镜和成片分别编号。旧稿中的时长是当时的计划，剪辑以审片基准为准。两集使用同一套角色编号。幕后剪辑先看 [手机框](episodes/幕后01/work/v004/render.py) 和 [结尾](episodes/幕后01/work/v005/render.py)。

## 素材与核对

[素材索引](assets/catalog.tsv)记录编号、类别、相对于素材根目录的路径、字节数和 SHA-256。查找原片时搜索文件名或镜号，例如 6018.mp4。仓库里有台本、选定的制作代码和素材记录。媒体、真实群聊截图、本机 devlog、模型和环境留在素材机。索引覆盖本次选用的原片、重要审阅版、三视图、旁白与部分合成素材，不是整个素材库的备份。

使用 Node.js 22 在仓库根目录运行。第一条适用于纯文本工作区。第二条只在本机运行，将 MEDIA_ROOT 设为含 characters 和 episodes 的原素材根目录。

```sh
node tools/check.mjs
node tools/check.mjs --media-root "$MEDIA_ROOT"
```

制作脚本保留各版原有目录依赖，部分需要 macOS、FFmpeg、字体、Python 和未入仓中间文件。合成旁白时需单独设置 RBS_VOICE_MODEL 指向本地模型。只在独立的制作副本中运行渲染，避免覆盖原件。仓库校验不执行渲染。

[站点规划](site/README.md)留待单独立项。目前没有启用公开站点或生产部署。
