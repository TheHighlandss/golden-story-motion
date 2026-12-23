# 黑金叙事动画 · Golden Story Motion

一个用来制作中文叙事短片的 Codex Skill。先把故事里的冲突画成能看懂的动作，再用三维翻牌、人物剪影和音乐重拍推进剧情。可先看分镜和关键帧，也可以直接导出 MP4。

> 五点五十九分，领导说「顺手帮个忙」。你每点一次头，手上的文件就多一摞。最后，你把两份任务摆在桌上，问了一句「哪件往后排？」

仓库自带这个 15 秒的示例工程，默认画幅为 1280 × 720，每秒 60 帧。你可以换掉情境、文案和动作，保留需要的镜头。

## 安装

```bash
git clone https://github.com/TheHighlandss/golden-story-motion.git ~/.agents/skills/golden-story-motion
```

在 Codex 里新开一个对话，试试下面的提示词。

> 用 $golden-story-motion 做一条 20 秒的黑金动画。主题是「为什么越帮忙，别人越觉得理所当然」。让观众在前两秒看懂麻烦，最后用同一个道具收尾。先给我看每个镜头的代表帧。

有配乐时，可以把音频文件和要求一起发给 Codex。

> 用 $golden-story-motion 分析这段音乐。先标出重拍，给结尾留一次短暂停顿，让主标题和人物反应分别踩中最后两次重音。先渲染结尾给我看。

## 本地试跑

在可写的工作目录执行以下命令。需要 Node.js、支持 WebGL 2 的 Chrome 和中文字体。在 macOS、Node.js 24、Chrome Headless Shell 143 下测试过。如果浏览器不在 Puppeteer 缓存中，可用 `CHROME` 指定可执行文件路径。

```bash
SK="$HOME/.agents/skills/golden-story-motion"
node "$SK/scripts/new.cjs" ./my-episode --cinematic
cd my-episode
npm install --ignore-scripts
node render.cjs proof frames
node render.cjs movie demo.mp4
```

修改生成目录中的 `episode.json` 可以调整镜头、文案和时长。使用 `--cinematic` 会额外复制街景、笔刷、碎片、火花、碰杯等绘图函数，可在 `story.js` 中按需导入。默认示例自带合成音效，渲染时加 `--audio mix.wav` 可替换为自己的混音。

## 制作指南

| 想做什么 | 从这里开始 |
| --- | --- |
| 设计故事和镜头 | [Skill 工作流程](SKILL.md) |
| 调整翻牌、角色动作、光线和构图 | [画面与节奏](references/direction.md) |
| 配置依赖、字幕、声音和渲染 | [工程与渲染](references/production.md) |
| 分析节拍、设计情绪爆发、导出左右对照 | [卡点与情绪设计](references/beat-direction.md) |

节拍分析需要 Python 3、NumPy 和 FFmpeg。左右对照需要 Python 3、FFprobe 及含 drawtext 和 libx264 的 FFmpeg。仓库不含参考视频或配乐，请使用有权使用的音视频素材。

模板使用 Three.js、GSAP 和 HyperFrames。仓库保留了 [Three.js 许可文件](assets/starter/base/vendor/THREE-LICENSE.txt) 和 [GSAP](https://gsap.com/standard-license/) 文件头中的许可说明。
