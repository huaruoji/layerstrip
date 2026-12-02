# 终版讲稿 v5 · 9 屏 / 9 分 16 秒口播 + 互动

> 英文口播 862 词，按 110 词/分钟约 7 分 50 秒；加音频与盲听互动约 1 分 25 秒，总计约 9 分 25 秒。
> 分工：Slide 1–4 Yunuo，Slide 5–9 Siming。
> 讲稿已同步进 deck 的 `N` 备注窗。

| 屏 | 主讲 | 词数 | 口播 | 音频/互动 | 本页 |
|---|---|---|---|---|---|
| 1 封面与项目介绍 | Yunuo | 80 | 44 s | ~20 s | 64 s |
| 2 历史脉络与 Suno 边界 | Yunuo | 89 | 49 s | — | 49 s |
| 3 B 站不对称与三臂设计 | Yunuo | 99 | 54 s | — | 54 s |
| 4 时间与音高层 | Yunuo | 102 | 56 s | ~18 s | 74 s |
| 5 遇见盲听投票 | Siming | 86 | 47 s | ~32 s | 79 s |
| 6 音高微抖动平滑 | Siming | 112 | 61 s | — | 61 s |
| 7 音域断层与降调 | Siming | 111 | 60 s | ~15 s | 75 s |
| 8 机器改了什么 | Siming | 79 | 43 s | — | 43 s |
| 9 博客呼应收尾 | Siming | 104 | 57 s | — | 57 s |

---

## Slide 1 · 封面与项目介绍

> Hi everyone. I am Yunuo, and this is Siming. For our final project, we built an acoustic audit and interactive web tool to test how AI voice conversion works in East Asian pop. Let us start with two clips from Hair Like Snow. First, the 2023 AI Stefanie Sun cover on Bilibili.
> *(play AI Cover about 10 seconds)*
> Now, Jay Chou's 2005 original.
> *(play Original about 10 seconds)*
> That AI video got 3.84 million views, yet Stefanie Sun never recorded it. Today we measure how the model splits voice from performance.

## Slide 2 · 历史脉络与 Suno 边界

> Covers have always shaped East Asian pop. Starting on the left, in 1989, Priscilla Chan covered Masahiko Kondo in Qian Qian Que Ge. She brought new lyrics, a new arrangement, and her own performance.
> In the center, by 2023, AI Stefanie Sun went viral, and she replied in her essay My AI.
> On the right is our own upload attempt on Suno. Its copyright filter blocked us. Commercial platforms built a border. Open source tools like So-VITS bypass that wall by splitting timbre from the track.

## Slide 3 · B 站不对称与三臂设计

> On the left is our Bilibili search. AI Stefanie Sun singing her own hits like Yu Jian gives only a handful of uploads. Covering other artists runs into the hundreds. Listeners want the mismatch.
> To test this, we used three arms on the right. First, the viral Hair Like Snow cover, called B. Second, that rare AI cover of her own 2003 hit Yu Jian. Same song and same singer isolate the model. Third, our white box model Y. We trained So-VITS on 6.3 minutes of a male teammate's voice and fed it Jay Chou's dry vocal.

## Slide 4 · 时间层与音高层

> Next, we measured timing and pitch. In the pitch chart on the left, dark green is Jay Chou, red is AI Stefanie Sun, and the dashed line is our model Y. All three curves sit right on top of each other. Model Y tracks Jay Chou within 3 cents.
> Beside it on the right, B stays a flat 210 cents above Jay Chou across 11 windows. That is a fixed two semitone software shift, not a musical choice.
> Let us hear the dry vocals. First Jay Chou, then AI Stefanie Sun, then Y.
> *(play S, then B, then Y, about 6 seconds each)*
> Every slide and pause belongs to Jay Chou. Now Siming will test your ears.

## Slide 5 · 遇见盲听投票

> Thanks Yunuo. Let us try a quick blind listening test on Stefanie Sun's 2003 hit Yu Jian. Both 12 second clips share the exact same song, backing track, and vocal take. Only one went through an AI model. Here is Clip 1.
> *(play Clip 1, full 12 seconds)*
> Now here is Clip 2.
> *(play Clip 2, full 12 seconds)*
> Quick show of hands. Who thinks Clip 1 is AI?
> *(pause 3 seconds)*
> Who thinks Clip 2 is AI?
> *(pause 3 seconds)*
> Let us reveal the answer.
> *(click Reveal, pause 2 seconds)*
> Even when singer and song match, something subtle changed. Let us see what the numbers show.

## Slide 6 · 音高微抖动平滑

> At first, we thought AI made vocals darker or cleaner. Across 14 paired windows on Yu Jian, brightness and noise ratios showed no significant shift, with p at 0.068. Recording and mixing heavily affect those numbers.
> What really changes appears on the left. We measured pitch micro jitter, the tiny frame to frame shifts in a human voice. Notice how almost every red AI dot sits below the dark green real recording.
> On the right bar chart, jitter drops by 12.1 percent on Yu Jian, and by 32.3 percent in our clean model Y. Processing noise hides this in wild track B, yet in clean pairs, the model consistently removes tiny human instability.

## Slide 7 · 为什么开源声音转换在高音区断层

> Next, why do high notes break in open source voice conversion? Large models like Suno train on massive datasets, so they sing high notes smoothly, yet they block copyrighted covers. So-VITS bypasses that wall with just minutes of audio, and the price is range breakdown.
> In the density plot on the left, grey is our male teammate's training voice, mostly below 226 Hertz. Red is Jay Chou's chorus around 251 Hertz. Up there, the model runs out of training examples.
> Listen as we shift our model down. First the original key, then minus 4, then minus 7 semitones.
> *(play Y0, Y minus 4, Y minus 7, about 5 seconds each)*
> Once the pitch enters the grey zone, his natural timbre comes back.

## Slide 8 · 回到课程核心问题

> Returning to our course question. What did the machine add that nobody asked for?
> Compare these two cards. On the left, a 1989 human cover like Qian Qian Que Ge replaces the lyrics, arrangement, and performer. The new singer owns the timing, and the studio adds analog color.
> On the right, voice conversion swaps only the timbre layer. The original singer keeps the timing. Meanwhile, the machine adds smoothed pitch jitter and out of range timbre breaks.

## Slide 9 · 孙燕姿博客呼应与结语

> To wrap up, we come back to Stefanie Sun's 2023 blog quote on the left. She wrote that listeners might still tell the difference, saying the AI has no emotion and no tiny variations.
> What she intuited shows up directly in our measurements. Voice conversion borrows the physical timing of the original singer while smoothing away those tiny vocal variations.
> Public debates usually ask if AI sounds like a celebrity. Our audit points to a deeper shift. Voice conversion detaches a singer's performance from their own voice.
> Our web tool and scripts are in the submission package. Thank you, and we welcome your questions.
