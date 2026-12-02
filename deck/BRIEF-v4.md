# BRIEF v4 — 终版 9 屏（含 Suno 闭环、jitter 与音域拆页、博客收尾）

> 2026-12-02 22:20。v4 在 v3 基础上扩为 **9 屏**，文案以下面为准，v3 对应段落作废。
> 视觉延续 v3。新增：第 5 屏揭晓动画、第 9 屏引文卡、页面底部可折叠的 Sources 抽屉。

## 0. 硬约束

1. 文案一字不改（本文件为准），英文不使用冒号、分号、破折号。
2. 9 屏，16:9 固定舞台，单文件 + 相对路径，断网可开，键盘 ← → 翻页，音频互斥。
3. Spoken Script 只进备注（按 N 打开）。

## 1. 素材（前缀 /home/yuno/projects/class/ucug2603-pop-music/layerstrip/）

- 图：`figures/deck/fig_pitch.png`（S4 左）、`figures/deck/fig_transposition.png`（S4 右）、`figures/deck/fig_jitter.png`（**S6**，标签已更新为 Wild shifted mix）、`figures/deck/fig_coverage.png`（**S7**）
- 截图：`figures/deck/shots/blog.png`（S2 与 S9）、`figures/deck/shots/bili_video.png`（S3）、`figures/deck/shots/bili_search.png`（S3 左）、`figures/suno_block.png`（S2）
- 人物/专辑：沿用 v3 的 `figures/deck/*.jpg`
- 音频（全部 −20 dBFS）：
  - S1：`s1_B_mix_10s.wav`、`s1_S_mix_10s.wav`
  - S4：`s4_S_8s.wav`、`s4_B_8s.wav`、`s4_Y_8s.wav`
  - S5：`s5_yujian_ai_12s.wav`（**Clip 1**）、`s5_yujian_real_12s.wav`（**Clip 2**）
  - S7：`s6_Y0_8s.wav`、`s6_Yminus4_8s.wav`、`s6_Yminus7_8s.wav`

## 2. 逐屏文案

### S1 封面

> Splitting Voice from Performance in East Asian AI Covers
> An acoustic audit of Hair Like Snow across Jay Chou (2005) and AI Stefanie Sun (2023, 3.84M views)
> Yunuo Wang · Siming Huang
> `[ Play AI Cover, 2023 ]`  `[ Play Original, 2005 ]`

### S2 历史三栏（1989 / 2023 保持 v3，2026 栏改为）

> **2026**
> Commercial platforms like Suno block copyrighted tracks with audio fingerprinting. Open-source models like So-VITS bypass that wall by separating timbre from the underlying track.

### S3 三臂设计（右栏）

> **Three Experimental Arms**
>
> **Wild cross-singer mashup (B)**
> Bilibili AI Stefanie Sun singing Jay Chou's Hair Like Snow (3.84M views). Tests performance mismatch across singers.
>
> **Controlled self-conversion (Yu Jian)**
> Bilibili AI Stefanie Sun singing her own 2003 vocal take (292K views). Same song and same singer, isolating the model.
>
> **White-box range control (Y0, Y minus 4, Y minus 7)**
> Because commercial tools block copyrighted stems, we trained our own So-VITS model on 6.3 minutes of a male teammate's voice (mostly below 226 Hz) and fed it Jay Chou's dry vocal.

左栏保持 v3（B 站搜索截图 + 两行更正 + 采集日期）。

### S4 时间与音高

> **Timing and Pitch**
>
> **B is a remixed patchwork**
> The vocal locks onto Jay Chou's 2005 album performance (r = 0.87) while the uploader pairs it with a remade backing track at the same 117.2 BPM.
>
> **Fixed production key shift**
> B sits 210 cents above S across 11 windows with only 10 cents of variation. Harmonic pitch-class alignment confirms the same 2 semitone upward shift (r = 0.872), reflecting a fixed software setting rather than a musical choice.
>
> **Locked performance trajectory**
> Our model Y follows Jay Chou's pitch curve with a median error of just 3 cents (r = 0.938).
>
> `[ Play S Vocal ]` `[ Play B Vocal ]` `[ Play Y Vocal ]`

### S5 盲听（新增揭晓动画）

> **Blind Listening Check on Yu Jian**
> Same song, same backing track, same 2003 vocal take. Which clip was converted by AI?
> `[ Play Clip 1, 12 sec ]`  `[ Play Clip 2, 12 sec ]`
>
> Reveal（默认收起，点击后播放动画）
> **Clip 1 is the Bilibili AI conversion**
> Even when singer, song, and backing track stay identical, paired acoustic measurement reveals a subtle loss of human pitch micro-variation.

动画要求：两张卡片（Clip 1 / Clip 2）各带波形条与黑胶纹；Reveal 后真唱卡缩小变暗并加标签 `2003 Original Studio Take`，AI 卡放大、点亮红棕描边并弹出 `AI Conversion · 292K views` 徽章，底部滑出结论句。

### S6 音高微抖动（拆出的第一页）

> **What Actually Changes in Conversion**
>
> **Brightness and noise remain inconclusive**
> Across 14 paired windows on Yu Jian, HNR and high-frequency brightness do not significantly reproduce the drop seen in B (p = 0.068). Those earlier gaps appear sensitive to recording and mixing conditions.
>
> **Smoothed pitch micro-jitter**
> Frame-to-frame pitch jitter drops by 12.1 percent on Yu Jian (p = 0.003) and by 32.3 percent in our clean dry-stem model Y (p = 0.006). In the heavily shifted and remixed wild track B, external processing noise masks this smoothing (p = 0.622). Across controlled pairs, the model consistently removes tiny human pitch instabilities.

布局：左侧 fig_jitter.png 占主要面积，右侧两段文字卡片。

### S7 音域与 Suno 对照（拆出的第二页）

> **Why High Notes Break in Open Source VC**
>
> **The cost of bypassing the border**
> Large commercial models like Suno draw on massive vocal datasets to sing smoothly across registers, yet they block copyrighted covers. Open source tools like So-VITS move around that wall with only minutes of audio, and the price of that shortcut is range breakdown.
>
> **Testing the range hypothesis**
> Our male teammate's training data sits mostly below 226 Hz while Jay Chou's chorus centers around 251 Hz. Shifting our model down 4 and 7 semitones brings F0 back inside the training distribution and moves the first vowel formant from 383 Hz down to 351 Hz, closer to the speaker's natural 270 to 290 Hz range.
>
> `[ Play Y0, Original Key ]`  `[ Play Y minus 4 ]`  `[ Play Y minus 7 ]`

布局：左侧 fig_coverage.png，右侧两段文字与三个按钮。

### S8 双海报对比

> 左卡不变（1989 Human Cover）。
> 右卡：**2023 to 2026 Voice Conversion**
> What gets replaced. Timbre layer only.
> Who owns the timing. The original source singer.
> Unasked machine artifacts. Smoothed pitch micro-jitter and out-of-range timbre breaks.

### S9 收尾（孙燕姿博客 callback）

> **Why This Matters**
>
> 左侧引文卡：
> Stefanie Sun, My AI (22 May 2023)
> "You might argue that you can still tell the difference, that it has no emotion, no tiny variations, or whatever technical term you can think of."
> 引文下方小字：`Translation of her 22 May 2023 post, our translation`
>
> 右侧正文：
> What Stefanie Sun intuited as a listener in 2023 shows up directly in our measurements. Voice conversion borrows the physical timing and phrasing of the original singer while smoothing away those tiny vocal variations. Public debates often focus on whether a model sounds like a celebrity, yet the deeper shift happens when a singer's performance is detached from their own voice.
>
> Project Tool and Key References（保留 v3 的四条）

## 3. 页面底部 Sources 抽屉（新增，默认收起）

一个 `<details>` 折叠条，标题 `Sources and Audio Credits`，内容分三组：

- **Audio and timestamps**：Jay Chou, Hair Like Snow (2005, November's Chopin), 0:59 to 1:13；AI Stefanie Sun (BV1yv4y1H7wz, uploader 陈墨瞳1995, 2023-04-14), 0:58 to 1:12；Stefanie Sun, Yu Jian (2003, The Moment), 1:10 to 1:22；AI Stefanie Sun, Yu Jian (BV1hL411Y7Uq), 1:05 to 1:17；Priscilla Chan, Qian Qian Que Ge (1989)。
- **Primary sources**：Stefanie Sun, My AI, MAKE MUSIC, 22 May 2023；Suno audio fingerprint policy；中国《互联网信息服务深度合成管理规定》2023-01-10 施行。
- **Tools and papers**：So-VITS-SVC 4.1、Demucs、SVCC 2023 (arXiv 2310.05118)、ROCLING 2019、University of Amsterdam 2025 thesis、arXiv 2607.19688。

## 4. 交付与验收

- 覆盖 `presentation/final/index.html`，保留 v3 备份为 `index-v3.html`。
- 验收：9 屏；文案逐字；S5 默认收起且动画可播；9 个音频按钮文件与时长正确、互斥；断网零请求；1920×1080 等比。
