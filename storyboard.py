"""Deterministic lyric-MV storyboard engine. No external APIs.

Input lyrics (plain / "12.5 lyric" / LRC) -> one storyboard row per line.
Repeated lyric lines get different scenes. Sample data is simulated.
"""
import csv, io, re

PRESETS = {
    "古风战歌": dict(en="ancient Chinese war epic, cinematic, bronze and crimson palette",
                     palette="bronze/crimson/ink-black", subtitle="Ma Shan Zheng calligraphy, white, bottom center",
                     cameras=["slow push-in", "crane up", "tracking shot", "static wide"]),
    "DV记录片": dict(en="DV handheld documentary, cool blue-gray reality, warm amber flashback, film grain",
                     palette="cool blue-gray / warm amber", subtitle="KaiTi, white with thin outline, bottom center",
                     cameras=["handheld static", "handheld follow", "slow pan", "handheld close-up"]),
    "水彩动画": dict(en="soft watercolor animation, no real people, storybook light",
                     palette="pastel green/cream/sky blue", subtitle="rounded handwritten, deep green, bottom center",
                     cameras=["gentle push-in", "slow pan", "static frame", "tilt up"]),
    "武侠": dict(en="wuxia, misty bamboo forest, moonlit rooftops, flowing robes",
                 palette="ink green/moon white/cinnabar red", subtitle="Ma Shan Zheng, white, bottom center",
                 cameras=["tracking shot", "slow push-in", "orbit shot", "static wide"]),
}
SHOTS = ["远景", "全景", "中景", "近景", "特写"]
SHOT_EN = {"远景": "extreme wide shot", "全景": "wide shot", "中景": "medium shot", "近景": "medium close-up", "特写": "close-up"}
# imagery keyword -> (scene_zh, scene_en); fallback rotates by line index
IMAGERY = [
    ("夜|月", "月夜之下，人物独行，衣袂被夜风轻轻掀起", "walking alone under the moon, robes stirred by night wind"),
    ("剑|刀|枪", "兵刃出鞘的瞬间，寒光划破雾气", "blade drawn in a flash, cold light cutting through mist"),
    ("酒", "酒旗之下举杯，酒面映着灯火", "raising a cup beneath a wine-shop banner, lamplight on the wine"),
    ("梦|故人|归", "梦境与现实交叠，旧人背影渐远", "dream overlapping reality, an old friend's back fading away"),
    ("风|雨|雪", "风雨扑面，人物迎风而立不退", "facing wind and rain head-on, unmoving"),
    ("江|河|海|潮", "江水奔涌，人物临水远望", "standing by rushing river water, gazing far"),
    ("花|梅|桃", "花瓣纷落，人物伸手接住一瓣", "petals falling, catching one in an open palm"),
    ("城|巷|街", "长街空无一人，脚步声回荡", "empty long street, footsteps echoing"),
    ("箫|琴|歌|曲", "乐声起处，人物闭目聆听", "eyes closed, listening as music begins"),
    ("少年|江湖", "少年回望来路，目光清亮", "young hero looking back at the road travelled, eyes bright"),
]
FALLBACK = [
    ("人物在场景中缓步前行，情绪随歌词推进", "walking slowly through the scene as emotion builds"),
    ("人物停步回望，光线落在侧脸", "pausing to look back, light falling on the profile"),
    ("衣袂与发丝被风带起，画面留白", "robes and hair lifted by wind, generous negative space"),
    ("人物抬手触碰身旁之物，细节放大", "reaching out to touch an object nearby, detail emphasized"),
]
VARIANTS = ["（换角度：侧逆光）", "（换时刻：黎明将至）", "（换景别：拉远收束）", "（换细节：手部特写）"]

def parse_lyrics(text):
    rows = []
    for raw in (text or "").splitlines():
        line = raw.strip()
        if not line:
            continue
        m = re.match(r"\[(\d+):(\d+(?:\.\d+)?)\]\s*(.+)", line)
        if m:
            rows.append((int(m.group(1)) * 60 + float(m.group(2)), m.group(3).strip())); continue
        m = re.match(r"(\d+(?:\.\d+)?)\s+(.+)", line)
        if m:
            rows.append((float(m.group(1)), m.group(2).strip())); continue
        rows.append((None, line))
    return rows

def split_phrases(lyric):
    parts = [p for p in re.split(r"[，。！？、；：,.!?;:\s]+", lyric) if p]
    if len(parts) == 1 and len(lyric) > 8:
        n = 3 if len(lyric) > 12 else 2
        step = -(-len(lyric) // n)
        parts = [lyric[i:i + step] for i in range(0, len(lyric), step)]
    return parts or [lyric]

def generate(lyrics_text, character="", preset="武侠", aspect="16:9"):
    """Return (rows, note). On unusable input, return alternate sample-based result."""
    parsed = parse_lyrics(lyrics_text)
    note = ""
    if not parsed:
        parsed = parse_lyrics(SAMPLE_LYRICS)
        note = "未收到可用歌词，已改用内置示例（simulated）生成备选分镜。"
    if preset not in PRESETS:
        note = (note + f" 未知风格「{preset}」，已改用武侠。").strip()
        preset = "武侠"
    p = PRESETS[preset]
    seen = {}
    rows = []
    for i, (t, lyric) in enumerate(parsed):
        scene_zh = scene_en = None
        for pat, zh, en in IMAGERY:
            if re.search(pat, lyric):
                scene_zh, scene_en = zh, en; break
        if scene_zh is None:
            scene_zh, scene_en = FALLBACK[i % len(FALLBACK)]
        dup = seen.get(lyric, 0)
        seen[lyric] = dup + 1
        if dup:
            scene_zh += VARIANTS[(dup - 1) % len(VARIANTS)]
            scene_en += ", alternate angle/moment (repeated lyric, new visual)"
        shot = SHOTS[(i + dup) % len(SHOTS)]
        camera = p["cameras"][(i + dup) % len(p["cameras"])]
        prompt = ", ".join(x for x in [character.strip(), scene_en, SHOT_EN[shot], camera,
                                       p["en"], f"aspect ratio {aspect}"] if x)
        rows.append(dict(n=i + 1, time=t, lyric=lyric, scene=scene_zh, shot=shot,
                         camera=camera, subtitle=p["subtitle"],
                         phrases=split_phrases(lyric), prompt=prompt))
    return rows, note

def to_markdown(rows):
    head = "| # | 时间 | 歌词 | 场景 | 景别 | 运镜 | 字幕拆分 | 提示词 |\n|---|---|---|---|---|---|---|---|\n"
    body = "\n".join(
        f"| {r['n']} | {'' if r['time'] is None else r['time']} | {r['lyric']} | {r['scene']} | "
        f"{r['shot']} | {r['camera']} | {' / '.join(r['phrases'])} | {r['prompt']} |" for r in rows)
    return head + body + "\n"

def to_csv(rows):
    buf = io.StringIO()
    w = csv.writer(buf)
    w.writerow(["n", "time", "lyric", "scene", "shot", "camera", "subtitle", "phrases", "prompt"])
    for r in rows:
        w.writerow([r["n"], "" if r["time"] is None else r["time"], r["lyric"], r["scene"],
                    r["shot"], r["camera"], r["subtitle"], " / ".join(r["phrases"]), r["prompt"]])
    return buf.getvalue()

def format_reply(rows, note=""):
    lines = ["🎬 歌词 MV 分镜表（simulated demo，规则引擎生成）"]
    if note:
        lines.append(note)
    for r in rows:
        t = "" if r["time"] is None else f"[{r['time']}s] "
        lines.append(f"{r['n']}. {t}{r['lyric']}｜{r['shot']}·{r['camera']}｜{r['scene']}\n   prompt: {r['prompt']}")
    return "\n".join(lines)

SAMPLE_LYRICS = """0.0 夜色漫过青石巷
4.2 谁的箫声断了肠
8.5 剑穗轻摇风里晃
12.8 故人只在梦中央
17.0 夜色漫过青石巷
21.3 酒旗斜挂月如霜
25.6 一骑踏碎满城光
29.9 归来仍是少年郎"""
SAMPLE_CHARACTER = "a young swordsman in white robes, long black hair in a topknot, jade pendant"
