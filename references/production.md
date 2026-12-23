# 使用工程

## 运行条件

已实测 macOS、Node.js 24、Chrome Headless Shell 143、宋体-简、WebGL 2、HyperFrames 0.10.63 和 Puppeteer Core 25.19.0。直接使用随工程提供的 GSAP 和 Three.js。仅需本地播放成片时不需要开发环境。

项目生成器从自身目录找到模板。它拒绝覆盖已有目录。SK 可设为当前技能的实际目录，PROJECT 选一个新目录。生成后在该项目中运行渲染命令。

- 先检查本项目或所在工作区已有的依赖。若有另一份兼容的 node_modules，临时设置 `export NODE_PATH="/实际路径/node_modules"`，避免向仓库写入依赖。以下命令可在工作区根目录查找可复用的位置。
  ```bash
  find . -name node_modules -type d -prune -exec sh -c 'for d do if test -f "$d/hyperframes/dist/hyperframe.runtime.iife.js" && test -f "$d/puppeteer-core/package.json"; then (cd "$d" && pwd); fi; done' sh {} +
  ```
- 在生成的目录验证 `node -p "require.resolve('hyperframes/package.json')"` 和 `node -p "require.resolve('puppeteer-core')"`。没有兼容安装时在新工程使用 `npm install --ignore-scripts`，按 package.json 获取依赖。
- Chrome 默认使用本用户 Puppeteer 缓存中的 Headless Shell。可设置 CHROME 为已安装浏览器可执行文件。FFMPEG、FFPROBE 可分别指定可执行文件，未指定则依次尝试安装包与 PATH。FFmpeg 需有 libx264 和 AAC。脚本用管道控制独立浏览器，只读取工程内的页面和模块，无需启动服务。
- 宋体-简缺失时可在 index.html 和 light.js 指向本地思源宋体或已有的中文衬线字体，检查字重和标点。不要把本机路径、账户信息或其他工程名称写入模板。

## episode.json

按叙事需要增删、重排镜头。每个镜头用 `kind` 指定类别，用 `beats` 给出一组 `[持续帧数, "画面字幕"]`。帧数是正整数，字幕可留空。60 帧为一秒，镜头以各拍总时长自动缩放。建议单拍 8–14 个汉字，模板上限 20。避免过短的阅读时间。用 `node -e "import('./plan.mjs').then(p=>console.table(p.shots.map(({kind,start,end})=>({kind,start,end}))))"` 核对总时长和切点。区间含起点、不含终点。

| kind | 输入及含义 |
|---|---|
| deck | 全局 series 1–14 字。全局 cards 为五组上行、下行、英文短名，上下行各 1–4 字。第四张中选并拼成大标题。改中选内容时调换数组顺序，保持选中牌、光柱和飞散方向一致。没有 deck 时可删 series 和 cards。 |
| standoff | prop 选 files、gift、point 或 none。人物分别接文件、递礼、伸手或静立。右侧人物会转身。放在最后时默认保留人物反应和末句字幕，放在中间时默认沿电光俯冲。可用布尔值 hold 显式控制是否保留反应。 |
| reveal | headline 是 1–9 字主标题，cover 是 1–5 字书名。 |
| choices | 三拍对应三扇门。actions 依次选 offer、files、argue、avoid 或 agree。keep 为保留项的零基索引，-1 表示全否。其他门依次划叉。 |

例如在一个独立的 6 秒实验中，先给冲突，再落句子。以下内容可直接代替整个 episode.json。

```json
{
  "shots": [
    {"kind": "standoff", "prop": "gift", "beats": [[114,"他没回消息"],[96,"你又买了份礼物"]]},
    {"kind": "reveal", "headline": "先问问他", "cover": "对话", "beats": [[150,"这周方便聊十分钟吗？"]]}
  ]
}
```

## 运行与验证

- `node render.cjs proof proof-v1` 自动选取动作代表帧。需要检查转场时，用 `node render.cjs proof detail-v1 0 45 90` 指定零基帧号。输出目录或影片文件需是新路径。
- `node render.cjs movie cut-v1.mp4` 生成 H.264 视频和自主合成的动作音效。音效与切点共用同一时间轴。无旁白、无外部配乐。用 `--silent` 关闭音轨，或追加 `--audio 本地音频文件` 替代整条音轨。外部音频从零点开始，短则补静音，长则截断。需要旁白叠加时先按台词对齐并混音，勿将参考音轨用于其他作品。
- 先渲关键帧，再渲成片。成片脚本会创建临时 JPEG 序列，检查尺寸、帧数、时长和音轨，执行完整解码并清理临时帧。长片可按镜头拆分以节约磁盘。浏览器 PID 会写到终端，使用后核对退出。检查失败时保留明确错误，勿将失败文件交作成片。
- `index.html` 是渲染入口，由 film.js 在初始化时计算合成时长。以 MP4 和抽帧结果验收。若替换运行库，先确认每次 seek 后 frameIndex 与请求的帧号一致，再做整片。

## 完整短片和对照

新建时使用 `node "$SK/scripts/new.cjs" "$PROJECT" --cinematic`，可以把三个绘图模块一并复制到新项目。按分镜在 story.js 中导入。普通生成命令和旧项目不受影响。使用外部音轨时，让渲染命令的 `--audio` 指向最终混音。节拍分析、绝对帧号、可选模块接口与对照版命令见 [卡点与情绪设计](beat-direction.md)。
