"""Render lightweight animated portfolio chapters with Pillow in GitHub Actions."""
import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "docs" / "assets" / "animations"
WIDTH, HEIGHT = 640, 360
CHAPTERS = {
    "01-architecture-agents.gif": [
        ("TestSentinel AI", "Agentic quality engineering for synthetic banking."),
        ("The quality challenge", "Translate business requirements into traceable tests."),
        ("System architecture", "FastAPI, workflow, retrieval, SQLite and human review."),
        ("Seven target agent roles", "Analyst, retrieval, design, automation, review, defect, report."),
        ("Bounded orchestration", "Typed state and explicit review limit uncontrolled behavior."),
    ],
    "02-rag-providers.gif": [
        ("Knowledge ingestion", "Validate synthetic sources and assign stable IDs."),
        ("Current retrieval path", "SQLite chunks and lexical fallback; persistent FAISS pending."),
        ("Evidence retrieval", "Cite matching text or report insufficient evidence."),
        ("Provider boundary", "Mock by default; GPT, Claude, Ollama are optional."),
        ("Context and schemas", "Manage context and validate structured Pydantic outputs."),
    ],
    "03-test-traceability.gif": [
        ("Requirement to scenarios", "Transform synthetic banking rules into test cases."),
        ("Boundary analysis", "Exercise balance and daily-limit edges."),
        ("Security and regression", "Check idempotency, masking and historical risks."),
        ("Traceability", "Connect scenarios to requirement and evidence IDs."),
        ("Automation artifacts", "Export structured specs; generated code stays unexecuted."),
    ],
    "04-mcp-security-evaluation.gif": [
        ("Controlled MCP tools", "Narrow knowledge tools; auth hardening remains pending."),
        ("Human review", "Bind a review to artifact digest, operation and expiry."),
        ("Execution stays locked", "Execution remains disabled until isolation is verified."),
        ("Evaluation signals", "Measure citations and coverage from real workflow data."),
        ("Engineering delivery", "Pytest, Ruff and GitHub Actions support reviewable changes."),
    ],
}

PURPLE = (139, 92, 246)
LAVENDER = (192, 132, 252)
WHITE = (245, 240, 255)
MUTED = (190, 174, 215)
FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")
FONT = ImageFont.truetype(str(FONT_DIR / "DejaVuSans.ttf"), 14)
TITLE = ImageFont.truetype(str(FONT_DIR / "DejaVuSans-Bold.ttf"), 27)


def draw_frame(chapter: int, scene: int, frame: int, title: str, caption: str) -> Image.Image:
    image = Image.new("RGB", (WIDTH, HEIGHT), (9, 5, 18))
    draw = ImageDraw.Draw(image, "RGBA")
    draw.ellipse((350, -160, 780, 280), fill=(48, 18, 77, 100))
    for dot in range(24):
        x = (dot * 83 + frame * (2 + dot % 3) + chapter * 29) % WIDTH
        y = (dot * 47 + int(10 * math.sin(frame / 4 + dot))) % HEIGHT
        radius = 1 + dot % 3
        draw.ellipse((x-radius, y-radius, x+radius, y+radius), fill=(*LAVENDER, 210))
    draw.rounded_rectangle((28, 24, 612, 330), radius=22,
                           fill=(9, 5, 18, 210), outline=(*PURPLE, 150), width=1)
    draw.text((52, 45), "TESTSENTINEL AI  /  CINEMATIC ENGINEERING", font=FONT, fill=LAVENDER)
    draw.text((52, 79), title[:38], font=TITLE, fill=WHITE)
    draw.text((54, 119), caption[:72], font=FONT, fill=MUTED)
    draw_visual(draw, chapter * 5 + scene, frame)
    draw.rectangle((52, 306, 588, 310), fill=(55, 35, 76, 230))
    end = 52 + int(536 * (scene + (frame + 1) / 22) / 5)
    draw.rectangle((52, 306, end, 310), fill=(*LAVENDER, 255))
    draw.text((52, 316), f"CHAPTER {chapter + 1:02} | SCENE {scene + 1:02}", font=FONT, fill=MUTED)
    return image


def draw_visual(draw: ImageDraw.ImageDraw, scene_id: int, frame: int) -> None:
    center = (320, 246)
    if scene_id in {2, 3, 4, 9, 14}:
        count = 7 if scene_id in {3, 4} else 5
        nodes = []
        for idx in range(count):
            angle = 2 * math.pi * idx / count + frame * 0.035
            point = (int(center[0] + 205 * math.cos(angle)),
                     int(center[1] + 66 * math.sin(angle)))
            nodes.append(point)
            draw.line((*center, *point), fill=(*PURPLE, 170), width=2)
            x, y = point
            draw.ellipse((x-17, y-17, x+17, y+17), fill=(36, 11, 69),
                         outline=(*LAVENDER, 255), width=2)
        draw.ellipse((center[0]-32, center[1]-32, center[0]+32, center[1]+32),
                     fill=(36, 11, 69), outline=(*PURPLE, 255), width=3)
        draw.text((center[0]-12, center[1]-8), "AI", font=FONT, fill=WHITE)
    elif scene_id in {5, 6, 7, 8}:
        labels = ["DOCS", "CHUNKS", "EMBED", "FAISS", "CITATIONS"]
        for idx, label in enumerate(labels):
            x = 48 + idx * 134
            draw.rounded_rectangle((x, 220, x+96, 266), radius=10,
                                   fill=(36, 11, 69), outline=(*PURPLE, 255), width=2)
            draw.text((x+12, 235), label, font=FONT, fill=WHITE)
            if idx < 4:
                draw.line((x+98, 243, x+130, 243), fill=(*LAVENDER, 220), width=3)
        px = 54 + frame * 17 % 520
        draw.ellipse((px-5, 239, px+5, 249), fill=(*LAVENDER, 255))
    elif scene_id in {10, 11, 12, 13}:
        labels = ["POSITIVE", "NEGATIVE", "BOUNDARY", "SECURITY"]
        for idx, label in enumerate(labels):
            x = 90 + idx % 2 * 235
            y = 192 + idx // 2 * 58
            draw.rounded_rectangle((x, y, x+205, y+42), radius=9,
                                   fill=(24, 13, 41), outline=(*PURPLE, 240), width=1)
            draw.text((x+13, y+12), f"TS-0{idx+1}  /  {label}", font=FONT, fill=WHITE)
    else:
        for idx in range(6):
            x = 70 + idx * 92
            y = 210 + int(24 * math.sin(frame / 4 + idx))
            draw.rounded_rectangle((x, y, x+72, y+40), radius=9,
                                   fill=(36, 11, 69), outline=(*PURPLE, 230), width=2)
            draw.ellipse((x+31, y+12, x+41, y+22), fill=(*LAVENDER, 245))


def main() -> None:
    OUTPUT.mkdir(parents=True, exist_ok=True)
    for chapter, (filename, scenes) in enumerate(CHAPTERS.items()):
        frames = [draw_frame(chapter, scene, frame, *copy)
                  for scene, copy in enumerate(scenes) for frame in range(22)]
        palette = frames[0].quantize(colors=96, method=Image.Quantize.FASTOCTREE)
        indexed = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
        target = OUTPUT / filename
        indexed[0].save(target, save_all=True, append_images=indexed[1:], duration=200,
                        loop=0, optimize=True, disposal=2)
        print(f"Rendered {filename}: {len(indexed)} frames, {target.stat().st_size} bytes")


if __name__ == "__main__":
    main()
