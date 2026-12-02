# BRIEF v3 — 终版（新标题 / 三臂设计 / 遇见盲听 / jitter 主结论）

> 2026-12-02 21:50。v3 在 v2 基础上改 6 处：标题、S3、S4 小注、S5、S6、S7、S8。
> S2 与 S4 主体保持不变。文案以下面为准，v2 的对应段落作废。

## 0. 硬约束（与 v2 相同）

1. 文案一字不改（本文件为准），Spoken Script 只进备注。
2. 严格 8 屏，16:9 固定舞台，单文件 + 本地相对路径，断网可开。
3. 键盘 ← → 翻页，音频互斥（播新的先停旧的）。
4. 英文文案不使用冒号、分号、破折号。
5. 视觉延续 v2：墨绿 #1B4332、红棕 #B34A32、青灰 #4A7C7E、米 #F6F1E7、黑胶纹路、倾斜封面。

## 1. 素材（绝对路径前缀 /home/yuno/projects/class/ucug2603-pop-music/layerstrip/）

### 图（英文、透明底）
- `figures/deck/fig_pitch.png`（S4 左）
- `figures/deck/fig_transposition.png`（S4 右）
- `figures/deck/fig_coverage.png`（S6 右）
- `figures/deck/fig_jitter.png`（**S6 左，新增，本次主图**）

### 截图
- `figures/deck/shots/blog.png`（S2）
- `figures/deck/shots/bili_video.png`（S3 右）
- `figures/deck/shots/bili_search.png`（S3 左）
- `figures/suno_block.png`（S2）

### 人物与专辑（沿用 v2）
`figures/deck/jay_chopin_album.jpg`、`jay_chou_portrait.jpg`、`priscilla_chan_album.jpg`、`priscilla_chan_portrait.jpg`、`stefanie_sun_portrait.jpg`

### 音频（全部 −20 dBFS RMS）

| 文件 | 用途 | 时长 |
|---|---|---|
| `audio/deck/s1_B_mix_10s.wav` | S1 播放 B | 10 s |
| `audio/deck/s1_S_mix_10s.wav` | S1 播放 S | 10 s |
| `audio/deck/s4_S_8s.wav` / `s4_B_8s.wav` / `s4_Y_8s.wav` | S4 三段干声 | 8 s |
| `audio/deck/s5_yujian_ai_12s.wav` | **S5 Clip 1 = AI 版** | 12 s |
| `audio/deck/s5_yujian_real_12s.wav` | **S5 Clip 2 = 真唱** | 12 s |
| `audio/deck/s6_Y0_8s.wav` / `s6_Yminus4_8s.wav` / `s6_Yminus7_8s.wav` | S6 三个音域按钮 | 8 s |

## 2. 逐屏文案

### Screen 1（标题更换，音频 10 秒 ×2）

**On-screen**

> Splitting Voice from Performance in East Asian AI Covers
> An acoustic audit of Jay Chou (2005) and AI Stefanie Sun (2023, 3.84M views on Bilibili)
> `[ Play B, AI Stefanie Sun ]`  `[ Play S, Jay Chou Original ]`

**Spoken (notes)**

> We start with the same line sung twice. First the 2023 Bilibili upload tagged as AI Stefanie Sun. (play 10 s) Now Jay Chou's 2005 album track. (play 10 s) Stefanie Sun never recorded this song and Jay Chou does not sound like that. So the question is simple. In an AI cover like this, which parts of the singing still belong to the original performer, and which parts were replaced.

### Screen 2（不变）

### Screen 3（右栏改为三臂）

**On-screen 右栏**

> **Three Experimental Arms**
>
> **Cross-singer mashup (B)**
> AI Stefanie Sun singing Jay Chou's Hair Like Snow (3.84M views). Tests performance mismatch across singers.
>
> **Controlled self-conversion (Yu Jian)**
> AI Stefanie Sun singing her own 2003 vocal take (292K views). Same song and same singer, isolating the model.
>
> **White-box range control (Y0, Y minus 4, Y minus 7)**
> Our own So-VITS model trained on 6.3 minutes of voice, shifted down 4 and 7 semitones to test range limits.

左栏保持 v2（B 站搜索截图 + 更正后的两行 + 采集日期）。

**Spoken (notes)**

> We ended up with three arms. B is the viral cross-singer cover, where we hear the result but do not know the settings. The second arm is the one we did not expect to find. Someone uploaded an AI version of Yu Jian using her own original vocal take. Same song, same singer, same performance, so the model is the only variable. The third arm is ours, a So-VITS model trained on 6.3 minutes of one team member's voice, which we can transpose down to test its range.

### Screen 4（主体不变，加一行小注）

在 +210 音分卡片下加一行小字：

> Chroma rotation of 10 semitones matches the same shift (r = 0.872).

**Spoken 追加一句**

> Two independent measures agree on the same shift, pitch tracking and chroma.

### Screen 5（改为《遇见》盲听）

**On-screen**

> **Blind Listening Check on Yu Jian**
>
> Same song, same backing track, same 2003 vocal take. Which clip was converted by AI?
>
> `[ Play Clip 1 (12 sec) ]`  `[ Play Clip 2 (12 sec) ]`
>
> 1. Clip 1 is the AI conversion
> 2. Clip 2 is the AI conversion

**Reveal（点击展开）**

> Clip 1 is the Bilibili AI conversion (BV1hL411Y7Uq). Even when singer and song match, paired testing shows the model quietly strips away tiny human pitch fluctuations.

**Spoken (notes)**

> Two clips, twelve seconds each. Same song, same backing, same original vocal take. One is her, one is the model. Raise your hand if you think Clip 1 is the AI version. (pause) Now raise your hand if you think Clip 2 is it. (pause) Clip 1 is the AI version. Most of us cannot reliably tell, and that is the point. The difference is not in the timbre or the song. It is in how steady the pitch is.

### Screen 6（重构为双机制页，主图换成 jitter）

**On-screen 左栏**

> **What Actually Changes in Conversion**
>
> **No added darkness or noise**
> In self-conversion on Yu Jian, harmonic-to-noise ratio and high-frequency brightness show no significant change (p = 0.068). Earlier gaps came from recording and platform compression.
>
> **Smoothed pitch micro-jitter**
> Frame-to-frame pitch jitter drops by 12.1 percent on Yu Jian (p = 0.003) and 32.3 percent in our model Y (p = 0.006), while an unmatched cross-singer pair shows no effect (p = 0.62). The machine removes small human instability.

**On-screen 右栏**

> **Why High Notes Break**
> Training data p99 sits at 226 Hz, while target output sits at 251 Hz. Shifting our model down 4 and 7 semitones brings F0 back inside the training range and moves the first vowel formant from 383 Hz down to 351 Hz, closer to the speaker's own 270 to 290 Hz range.
>
> `[ Play Y0 ]`  `[ Play Y minus 4 ]`  `[ Play Y minus 7 ]`

图：左栏放 `fig_jitter.png`，右栏放 `fig_coverage.png`。

**Spoken (notes)**

> We first thought the AI voice was darker and cleaner. On an identical performance that does not hold. The ratio between harmonic and noise energy does not change significantly, and high frequency brightness does not either. What does change is pitch stability. Frame to frame, her real voice moves slightly and unpredictably. The model smooths that away, by twelve percent in the Bilibili self-conversion and by thirty two percent in our own model, while a pair of different singers shows no such effect. The machine does not add noise. It removes instability. On the right, the second defect. Our model was trained almost entirely below 226 hertz, but this chorus sits around 251. When we transpose it down four and seven semitones the formants move toward the speaker's own range, which is why the low notes sound like him and the high notes do not.

### Screen 7（右侧三个高亮词同步）

**On-screen 右侧卡片**

> **2023 to 2026 Voice Conversion**
> What gets replaced. Timbre layer only.
> Who owns the timing. The original source singer.
> Unasked machine artifacts. Constant 210 cent pitch shift, smoothed pitch jitter, out-of-range timbre breaks.

左栏 1989 卡片不变。

**Spoken (notes)**

> In 1989 a cover meant a new performer took over the whole song. In voice conversion the performance stays frozen to the source and only the timbre is swapped. Along the way the machine adds things nobody asked for. A rigid pitch shift, unnaturally steady pitch, and a timbre that collapses whenever the melody leaves the training range.

### Screen 8（结语同步）

**On-screen**

> **Why This Matters**
> Public debates about AI covers usually focus on whether a voice sounds like a specific celebrity. Our acoustic audit points to a different mechanism. Voice conversion borrows the physical timing and phrasing of the original singer, while smoothing out the microscopic pitch instabilities that make a vocal sound human.
> Project Tool and Data. Interactive web comparator and Python audit scripts available in our submission package.
> Key References (keep the four from v2)

**Spoken (notes)**

> To wrap up, most debates about AI music ask whether a model sounds too much like a particular singer. What we found is that voice conversion borrows the physical timing and phrasing of the source singer, and smooths away the small instabilities that make a voice sound alive. Everything we played is in this offline page, with the scripts, so anyone can check the numbers. Thank you.

## 3. 交付与验收

- 交付：覆盖 `presentation/final/index.html`，素材放 `assets/`，并保留 v2 备份。
- 验收：8 屏；本文件文案逐字上屏；每个按钮播放对应文件且互斥；S5 的 Reveal 默认收起；断网可开；1920×1080 等比缩放。
- 回复里列出：改动清单、用到的素材、任何需要人工确认的点。

## 4. 追加修改（2026-12-02 21:46，优先级最高）

1. **封面加讲者姓名**：在副标题下方增加一行

> Yunuo Wang · Siming Huang

   与课程信息（UCUG2603 东亚流行音乐 · 期末项目 · 2026 年 12 月 3 日）同层或紧邻，字号小一号。不要写学号。

2. **Screen 5 去掉两个投票选项卡片**（`1. Clip 1 is the AI conversion` / `2. Clip 2 is the AI conversion`）。
   现场投票用独立网页，切换出去完成。Screen 5 只保留：
   - 标题 `Blind Listening Check on Yu Jian`
   - 问题 `Same song, same backing track, same 2003 vocal take. Which clip was converted by AI?`
   - 两个播放按钮 `[ Play Clip 1 (12 sec) ]` `[ Play Clip 2 (12 sec) ]`
   - Reveal 区（默认收起）

3. **Screen 5 备注改为**：

> Two clips, twelve seconds each. Same song, same backing, same original vocal take. One is her, one is the model. We will vote on a separate page, so keep this screen here. (switch to the voting page, collect votes) Back to the slides. Clip 1 is the AI conversion. Most of us cannot reliably tell, and that is the point. The difference is not in the timbre or the song. It is in how steady the pitch is.

4. 其余按第 1–3 节执行。

