# 工作区目录与素材管理规范

[文档中心](README.md) · [当前交接单](handoff.md) · [协作约定](../AGENTS.md)

## 先确认自己在哪台机器

工作室已授权的内部 Agent 在当前机器读取 ~/.config/rebel-bloom-studio/environment.env 和同目录 private-instructions.md。配置按键值读取，仅展开路径开头的 $HOME，不执行文件内容。切换机器后重新读取该机配置。配置缺失、不可读或角色不匹配时，按外部协作者模式阅读公开资料和核验文本，说明受影响的步骤。不得猜测连接信息、索要配置原文或尝试内部推送。

下表以配置键表示位置。STUDIO_ROLE 为 media 时使用 Mac 两行，为 development 时使用开发机一行。DEV_HOST 供授权连接使用，PUSH_COMMAND 供开发机提交使用。下方命令假定已把核实的路径赋给当前终端的同名变量。首次只读接手跳过同步。

| 工作区 | 位置 | 读写范围 |
| --- | --- | --- |
| 开发机 | `DEV_ROOT` | 在这里编辑、校验、提交和推送。公开开发仓为 `oc-workspace/rebel-bloom-studio`，主线为 `main`。 |
| Mac 本地镜像 | `LOCAL_ROOT` | 阅读仓库文件，运行只读核验。同步只用 `git pull --ff-only`，禁止在镜像改稿、提交、推送或渲染。 |
| Mac 影视素材库 | `MEDIA_ROOT` | 保存和读取原片、三视图、录音、穿帮素材、制作记录与历史导出。在独立制作副本中渲染，按新版本保存结果。 |

两个本机目录独立定位。开发机没有素材路径时，只核验文本和素材索引。

开发机配置中的 `STORY_ROOT` 指向仓库外的新集私稿目录。按[公开制作与发布规则](publication.md)区分内部交接与公开进度。

## 从哪个入口接手

1. **打开本机工作区**时，把上表中的两个本机目录添加为独立工作区根。先读各自根目录的 AGENTS.md 和 README.md，再进入 docs/README.md。若工具不自动加载这些文件，手动打开。工作区只显示一边时，先核实是否有权读取另一边。
2. **改剧本、台词、文档、代码或清单**时，经 SSH 或 Remote-SSH 在开发机工作。先核对路径、分支、远端、工作树与交接单。按 [服务器端原地开发规则](../AGENTS.md) 修改，推送后核实 GitHub 提交，再同步本机镜像。
3. **做视频或声音**时，先在 [交接单](handoff.md) 确认基准版本，再按 [素材索引](../assets/catalog.tsv) 找到本机文件。目录名相同不代表内容相同，禁止整树复制、覆盖或双向同步。远程会话无法直接读取 Mac 时，记录所需素材 ID、时间码和待验证项，交给有素材权限的 Agent。
4. **出现分歧**时，已合并的制作文本、脚本、角色编号和规则以开发仓 main 为准，进行中的工作以交接单指向的分支和提交为准。媒体内容以核验过的本机原件为准。素材库的同名历史脚本仅供复现旧版。若校验不一致，先保留两边，查清版本再继续依赖该文件的任务。

## 接手时运行的检查

开发机在仓库根目录执行，分支任务改用自己分配的工作树。

```sh
cd "${DEV_ROOT:?}" || exit 1
pwd
git rev-parse --show-toplevel
git status --short --branch
git remote -v
git log -1 --oneline
node tools/check.mjs
```

Mac 在本地镜像执行。先核对分支为 main、origin 属于工作室开发仓、工作树干净。缺权限、分支错误或有未知修改时保留现场，不强制重置。

```sh
cd "${LOCAL_ROOT:?}" || exit 1
git status --short --branch
git remote -v
```

确认无误后同步。下列检查只读取素材，覆盖清单中的项目。通过文件校验不能代替观看、审听或实际渲染。

```sh
git pull --ff-only
: "${MEDIA_ROOT:?}"
node tools/check.mjs --media-root "$MEDIA_ROOT"
```

## 素材如何落盘与登记

- 本机路径从 MEDIA_ROOT 起算。角色三视图沿用 `characters/角色编号/版本/`，动画原片放在 `episodes/集号/animation/批次/`，分镜放在 `storyboards/版本/`，音轨和中间文件放在 `work/版本/`，审阅片和成片放在 `exports/`。后面三项均以集目录为基准。实际集目录为 `episodes/EP001` 和 `episodes/幕后01`。BTS001 是幕后 01 的清单编号前缀。
- 例如 `BTS001-animation-v001-6018.mp4` 对应 `$MEDIA_ROOT/episodes/幕后01/animation/v001/6018.mp4`。镜头表内的来源按该集目录解析，清单的 path 列始终按素材根目录解析。
- 新增或换用素材时另存新版本，保留旧版本与旧 ID。素材操作员核对源文件、字节数与 SHA-256，把 ID、类别、相对路径、字节数、摘要交给整合者。整合者在开发机更新 assets/catalog.tsv 和受影响的镜头表、作品索引、交接单、进度日志。清单按制表符分隔，列为 `id / kind / path / bytes / sha256`，ID 与路径各自唯一。先在开发机校验，再由素材机复核并回报。
- 素材机可用下列命令读取上述样例的字节数和摘要。上传前只交接必要的脱敏元数据。真实群聊、原始账号信息、凭据、私密日志、音视频及模型不提交。没有素材访问权限的 Agent 可以审台本、做剪辑计划和文本校验。

```sh
file="$MEDIA_ROOT/episodes/幕后01/animation/v001/6018.mp4"
wc -c < "$file"
shasum -a 256 "$file"
```

## 并行、交接与发布

每项任务指定一个负责人、一个交付范围。并行任务各用独立分支、独立工作树和独立输出目录。交接时按 [模板](handoff-template.md) 汇报，整合者统一更新 [交接单](handoff.md) 和 [进度](progress/README.md)。发现相同目标文件被其他人修改时先协调，注意内部提交工具会暂存全部变更。

网站仅预留 [site](../site/README.md)。公开页面只使用逐项获批的发布副本或公开地址。禁止将素材库、内部清单、工作日志或整个仓库作为公开静态目录。创建生产仓、发布站点和外发素材均须单独确认。
