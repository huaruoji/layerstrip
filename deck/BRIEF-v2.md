# BRIEF v2 — 8 屏 HTML 演示（视觉升级版）

> 2026-12-02 21:00。上一版已交付并验收；这一版只做**视觉与素材升级**，文案保持上一版。

## 0. 你的任务

在现有 `presentation/final/index.html` 的基础上重做一版，用于 2026-12-03 的 10 分钟课堂演讲。
先读 `~/.agents/skills/frontend-slides/SKILL.md` 并按其规范执行（单文件、零依赖、固定 16:9 舞台、动效规范、不要 AI 味）。
**跳过它的 Phase 2 三方向预览**，视觉方向见第 4 节，直接做最终版。

## 1. 硬约束

1. **文案一字不改**，唯一例外是第 5 节列出的三处（事实更正与时长更正），已给出最终措辞。
2. Spoken Script 只进演讲者备注，不上屏。
3. 严格 8 屏，顺序不变。
4. 单文件 HTML + 本地相对路径素材，断网可用。
5. 键盘 ← → 翻页；音频互斥（播新的先停旧的）。

## 2. 现有基础

- 旧版：`presentation/final/index.html`（52 KB，8 屏，已验收文案与音频逻辑）
- 旧版预览：`presentation/final/preview/deck_*.png`
- 文案原文：`presentation/final/BRIEF.md`（第 1 节的 8 屏 On-screen Text + Spoken Script，以此为准）

## 3. 素材（全部本地绝对路径）

### 3.1 实验图（**已重做：英文、透明底、统一配色**）

| 文件 | 用途 |
|---|---|
| `/home/yuno/projects/class/ucug2603-pop-music/layerstrip/figures/deck/fig_pitch.png` | Screen 4 左：S/B/Y 三条 F0 曲线（B 已下移 2.1 半音以便同图比较，图例已注明） |
| `/home/yuno/projects/class/ucug2603-pop-music/layerstrip/figures/deck/fig_transposition.png` | Screen 4 右：+210 ± 10 音分，11 个窗口 |
| `/home/yuno/projects/class/ucug2603-pop-music/layerstrip/figures/deck/fig_coverage.png` | Screen 6 右：训练音域 vs Y 输出（density 归一化） |

三张图都是 **transparent=True**，请放在浅色或深色底上都能融。

### 3.2 真实文化素材（新增）

| 文件 | 内容 | 建议位置 |
|---|---|---|
| `/home/yuno/projects/class/ucug2603-pop-music/layerstrip/figures/deck/shots/blog.png` | 孙燕姿《我的 AI》博客原文整页截图（1400×900） | Screen 2 的 2023 栏 |
| `/home/yuno/projects/class/ucug2603-pop-music/layerstrip/figures/deck/shots/bili_video.png` | B 站 AI 孙燕姿《发如雪》页面，可见 384.7 万播放、上传者、2023-04-14 | Screen 1 或 Screen 3 |
| `/home/yuno/projects/class/ucug2603-pop-music/layerstrip/figures/deck/shots/bili_search.png` | B 站搜索「AI孙燕姿 遇见」结果页 | Screen 3 左栏（见第 5 节文案更正） |
| `/home/yuno/projects/class/ucug2603-pop-music/layerstrip/figures/suno_block.png` | Suno 版权拦截弹窗截图 | Screen 2 的 2026 栏 |

### 3.3 人物与专辑（沿用）

- `figures/deck/jay_chopin_album.jpg`（周杰伦《11月的萧邦》封面）
- `figures/deck/jay_chou_portrait.jpg`
- `figures/deck/priscilla_chan_album.jpg`（陈慧娴专辑）
- `figures/deck/priscilla_chan_portrait.jpg`
- `figures/deck/stefanie_sun_portrait.jpg`

### 3.4 音频（**已重新制作并统一到 −20 dBFS RMS**）

| 文件 | 内容 | 屏 |
|---|---|---|
| `audio/deck/s1_B_mix_14s.wav` | AI 孙燕姿《发如雪》**带伴奏** 14 秒 | 1 |
| `audio/deck/s1_S_mix_14s.wav` | 周杰伦原版**带伴奏** 14 秒 | 1 |
| `audio/deck/s4_S_10s.wav` | 原唱干声 10 秒 | 4 |
| `audio/deck/s4_B_10s.wav` | AI 版干声 10 秒 | 4 |
| `audio/deck/s4_Y_10s.wav` | Y（自训模型）干声 10 秒 | 4 |
| `audio/deck/s5_B_mix_14s.wav` | 投票用，带伴奏 14 秒 | 5 |
| `audio/deck/s6_vowel_S_2s.wav` | **同一句长音**：原唱 2 秒 | 6 |
| `audio/deck/s6_vowel_Y_2s.wav` | **同一句长音**：Y 2 秒（同一位置，只换了模型） | 6 |
| `audio/deck/s6_vowel_B_2s.wav` | **同一句长音**：AI 版 2 秒（同一位置） | 6 |
| `audio/deck/s6_Y_range_5s.wav` | Y 的低音→高音 5 秒，展示音域断层 | 6 |

全部路径前缀：`/home/yuno/projects/class/ucug2603-pop-music/layerstrip/`

## 4. 视觉方向（来自外部设计评审，请执行）

1. **延续第 1–2 页已建立的视觉语言**：深墨绿底、黑胶唱片纹路、倾斜的专辑封面、暖米色卡片、红棕色点缀。这是全场的基调，不要换风格。
2. **第 3 页之后不要再退化成纯文字框**。每一屏至少有一个真实素材（截图 / 专辑 / 人物 / 图表），并让排版节奏变化：文字屏、图片屏、深色屏交替。
3. **第 5 页改成深墨绿全屏**（与第 1 页呼应），中央一个大号播放键（带声波动画），左右两张超大选项卡片，点 Reveal 后平滑展开文献结论。
4. **第 6 页左侧不要再用中文截图**：用 HTML/CSS 原生写一个英文 checklist 卡片（绿勾 / 灰叉），四到五行，字体与页面一致。
5. **第 7 页不要用默认表格**：改成左右两张并排的对比海报卡片（左浅米色 / 右深墨绿），三个核心词用红棕色高亮。
6. **第 8 页回到深墨绿**，左侧结语、右侧工具链接与四条参考文献，干净收尾。
7. 配色锁定：墨绿 `#1B4332`、红棕 `#B34A32`、青灰 `#4A7C7E`、墨 `#16181D`、米 `#F6F1E7`。图表已按此配色重做。
8. 字体：标题可用衬线（如 Playfair/Georgia 类），正文无衬线；**全站不要出现中文图表标签**。

## 5. 唯一允许的文案改动（三处，最终措辞照抄）

**(a) Screen 3 左栏事实更正。** 旧文案写她自己的歌「0 uploads」，实测搜索「AI孙燕姿 遇见」存在一条 29.2 万播放的版本，因此不能写 0。改为：

> Her own hits (Yu Jian, Tian Hei Hei) -> a handful of uploads
> Other artists (Jay Chou, Teresa Teng, Faye Wong) -> hundreds of uploads

并在该栏下方加一行小字：

> Search results captured 2 December 2026

**(b) Screen 5 按钮时长**：`[ Play B, AI Stefanie Sun (8 sec) ]` → `[ Play B, AI Stefanie Sun (14 sec) ]`

**(c) Screen 1 舞台指示**（仅备注，不上屏）：放 B 与 S 各 14 秒带伴奏版本，不再用 6 秒。

## 6. 逐屏素材与音频映射

| 屏 | 视觉 | 音频按钮 |
|---|---|---|
| 1 | 封面：标题 + 孙燕姿现场照 + 周杰伦专辑封面 + 黑胶纹 | `[ Play B ]` → s1_B_mix_14s；`[ Play S ]` → s1_S_mix_14s |
| 2 | 三栏时间轴：陈慧娴专辑封面 / 《我的 AI》截图 / Suno 拦截截图 | 无 |
| 3 | 左：B 站搜索结果截图 + 更正的表格；右：黑盒/白盒流程示意（可用 CSS 画） | 无 |
| 4 | 左 fig_pitch.png，右 fig_transposition.png；下方三个干声按钮 | s4_S / s4_B / s4_Y |
| 5 | 深墨绿全屏 + 大播放键 + 两个选项卡片 + Reveal | s5_B_mix_14s |
| 6 | 左：HTML checklist（英文）；右：fig_coverage.png + 断层按钮；另有三个长音按钮 | s6_vowel_S / s6_vowel_Y / s6_vowel_B / s6_Y_range_5s |
| 7 | 两张对比海报卡片 | 无 |
| 8 | 深墨绿收尾 + 链接 + 4 条参考文献 | 无 |

## 7. 交付与验收

- 交付：`presentation/final/index.html`（新版覆盖或另存 v2 目录）+ 素材相对路径。
- 验收标准：8 屏；文案与旧版逐字一致（除第 5 节三处）；所有按钮能播且互斥；断网可开；1920×1080 等比缩放。
- 请自检后在回复里列出：改动清单、新增素材清单、以及任何你认为需要人工确认的点。
