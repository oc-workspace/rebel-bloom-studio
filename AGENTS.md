# Rebel Bloom Studio 协作约定

**邀请任何新 Agent 加入时，统一使用 [新 Agent 启动 Prompt](docs/agent-onboarding.md) 的 main 最新版。** 首次接手只读了解并报告，等待主创分工。工作区或入组规则有变时同步修订该文档，既有会话需重读才能获得更新。

**接手先读根目录的 [docs/README.md](docs/README.md)。** 项目规范、交接和进度统一在 `docs/` 查询。先按 [工作区规范](docs/workspace-layout.md) 区分开发机、本机镜像 `rebel-bloom-studio` 与同级素材库 `small-video`，再核对 [当前交接单](docs/handoff.md)。交班用 [模板](docs/handoff-template.md)，由整合者更新共享状态。新增长期文档时同步登记文档首页。

先读 [项目索引](README.md)、[角色库](characters/README.md) 和 [当天进度](docs/progress/README.md)。按集号和版本交接。保留旧稿，新版本另存。CH001 兔子弟用 V3，CH002 国宝级叛逆花用 V2，新增角色从 CH003 起。

## 分工与交接

- 编剧负责新稿和台词，导演负责分镜、提示词与镜号，美术维护角色设定。素材操作员在有权限的素材机制作和审片。剪辑与声音分别维护镜头表和声音表。质检核对台词、引用、时长与版本。
- 每项工作先在当日日志或任务说明里写明集号、负责文件、输入版本及交付标准。并行工作用独立分支和独立 worktree，避免多个会话在同一目录切分支。指定一名整合者更新共享索引、汇总当天日志并合并到 main。
- 交接写明完成内容、文件、所依赖的素材编号、检查结果和下一步。缺原片时可以审文字和镜头表，不能宣称已审过画面。修改剧本、角色、分镜或成片时，在本地 devlog 记日期、集号、取舍、前后对比和真实来源。仓库只记录可共享的摘要。
- 幕后 01 的本集画面全屏，引用 EP001 的原片和成片均用 v004 手机框，保留 v005 片尾慢推和笑容。主创决定定稿与公开发布。
- 不上传原始聊天、账号资料、凭据、未脱敏日志和媒体文件。确需传输二进制资产先确认范围。禁止把编辑输出直接写入素材原件。

## 服务器端原地开发

开发机为 `rococo-oc-workplace`，根目录为 `/work/oc-projects/rebel-bloom-studio`，开发主线为 `oc-workspace/rebel-bloom-studio` 的 `main`。先核对 pwd、git rev-parse --show-toplevel、git status --short --branch、git remote -v。分支任务须核对自己的工作树和上游。

本机会话使用 SSH 和带单引号定界符的 Here-Doc 在开发机原地写入，新文件先 set -C。局部修改在远端用 Node.js 唯一块匹配替换。小范围跨文件变更先 git apply --check 再应用。也可以在核对过工作区的 Remote-SSH 中编辑。禁止在本地镜像、scratch 或临时目录先落草稿或补丁再上传。本地镜像用 git pull --ff-only 同步。

每个有工作记录的自然日只维护一个 docs/progress/YYYY-MM-DD.md，同日追加，并更新 docs/progress/README.md。记录范围、决策、完成项、提交、验证、部署证据、阻塞和下一步，未发生项可省。勿写入敏感信息。推送前执行以下检查并审阅新增与暂存内容。

```sh
source ~/.profile
git status --short --branch
git diff --check
git diff --cached --check
node tools/check.mjs
```

确认工作树所有变更都属于此次任务，且已核对当日日志和索引后，在开发机运行 `oc-push "提交说明"`。脚本会 git add -A，遇到并发或未知修改先停。首次建仓使用 oc-create-repo。确认 GitHub 分支提交后再同步本机镜像。

生产发布需单独授权，仅在 rococo-root 的隔离目录按 [发布脚本说明](https://github.com/oc-workspace/openclaw-workspace/blob/main/openclaw-开发与生产发布脚本说明.md) 操作。参见 [远程编辑规范](https://github.com/oc-workspace/openclaw-workspace/blob/main/docs/server-side-agent-editing-standard.md)。
