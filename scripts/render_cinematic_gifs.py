"""Render optimized, source-informed cinematic GIF chapters using Pillow in CI."""
from pathlib import Path
import math

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "assets" / "animations"
SIZE = (640, 360)
BG = (9, 5, 18)
PURPLE = (139, 92, 246)
LAVENDER = (192, 132, 252)
WHITE = (245, 240, 255)
MUTED = (190, 174, 215)
FONT_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_BOLD_PATH = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FONT = ImageFont.truetype(FONT_PATH, 17)
SMALL = ImageFont.truetype(FONT_PATH, 13)
TITLE = ImageFont.truetype(FONT_BOLD_PATH, 29)
BRAND = ImageFont.truetype(FONT_BOLD_PATH, 22)

CHAPTERS = {
    "01-architecture-agents.gif": [
        ("TestSentinel AI", "Agentic quality engineering for synthetic banking."),
        ("The quality challenge", "Translate requirements into trustworthy, traceable test design."),
        ("A governed architecture", "FastAPI · workflow graph · retrieval · SQLite · human review."),
        ("Seven target roles", "Analyst · retrieval · design · automation · review · defect · report."),
        ("Bounded orchestration", "Typed state and explicit review reduce uncontrolled agent behavior."),
    ],
    "02-rag-providers.gif": [
        ("Knowledge ingestion", "Validate synthetic documents, extract text, assign stable source IDs."),
        ("Current retrieval path", "SQLite chunks and lexical fallback; persistent FAISS remains pending."),
        ("Evidence retrieval", "Return source-backed passages; report insufficient evidence honestly."),
        ("Provider boundary", "Mock by default; GPT, Claude and Ollama are explicit optional providers."),
        ("Context and schemas", "Budget context and validate structured outputs with Pydantic."),
    ],
    "03-test-traceability.gif": [
        ("Requirement to scenarios", "Turn a synthetic banking rule into positive and negative cases."),
        ("Boundary analysis", "Exercise amount, balance and daily-limit edges."),
        ("Security and regression", "Test idempotency, masking and historical defect patterns."),
        ("Traceability", "Link each scenario to requirement IDs and cited source chunks."),
        ("Automation artifacts", "Export structured test specifications; arbitrary code stays unexecuted."),
    ],
    "04-mcp-security-evaluation.gif": [
        ("Controlled MCP tools", "Expose narrow knowledge search; authorization hardening remains pending."),
        ("Human review", "Bind approval to artifact digest, operation and expiry."),
        ("Execution stays locked", "Generated-code execution is disabled until isolation is verified."),
        ("Evaluation signals", "Measure citation validity, duplicates and coverage from actual run data."),
        ("Engineering delivery", "Pytest · Ruff · GitHub Actions · reproducible, reviewable changes."),
    ],
}


def background(frame_index: int, chapter_index: int) -> Image.Image:
    image = Image.new("RGB", SIZE)
    pixels = image.load()
    for y in range(SIZE[1]):
        for x in range(SIZE[0]):
            glow = max(0, 1 - math.sqrt(((x - 480) / 520) ** 2 + ((y - 50) / 420) ** 2))
            pixels[x, y] = (BG[0] + int(24 * glow), BG[1] + int(7 * glow), BG[2] + int(42 * glow))
    draw = ImageDraw.Draw(image, "RGBA")
    for i in range(24):
        x = (i * 83 + frame_index * (2 + i % 3) + chapter_index * 29) % SIZE[0]
        y = (i * 47 + int(10 * math.sin(frame_index / 4 + i))) % SIZE[1]
        radius = 1 + (i % 3)
        draw.ellipse((x-radius, y-radius, x+radius, y+radius), fill=(*LAVENDER, 100 + i % 120))
    return image


def draw_visual(draw: ImageDraw.ImageDraw, scene_index: int, frame_index: int, chapter: int) -> None:
    cx, cy = 320, 246
    if scene_index in {2, 3, 4, 9, 14}:
        count = 7 if scene_index in {3, 4} else 5
        points = []
        for i in range(count):
            angle = (2 * math.pi * i / count) + frame_index * 0.035
            point = (int(cx + 205 * math.cos(angle)), int(cy + 66 * math.sin(angle)))
            points.append(point)
        for point in points:
            draw.line((cx, cy, *point), fill=(*PURPLE, 150), width=2)
            x, y = point
            draw.ellipse((x-18, y-18, x+18, y+18), fill=(36, 11, 69), outline=(*LAVENDER, 255), width=2)
        draw.ellipse((cx-33, cy-33, cx+33, cy+33), fill=(36, 11, 69), outline=(*PURPLE, 255), width=3)
        draw.text((cx-20, cy-8), "AI", font=SMALL, fill=WHITE)
    elif scene_index in {5, 6, 7, 8}:
        labels = ["DOCS", "CHUNKS", "EMBED", "FAISS", "CITATIONS"]
        x0, y = 52, 225
        for i, label in enumerate(labels):
            x = x0 + i * 132
            draw.rounded_rectangle((x, y, x+92, y+48), radius=12, fill=(36, 11, 69), outline=(*PURPLE, 255), width=2)
            draw.text((x+12, y+15), label, font=SMALL, fill=WHITE)
            if i < len(labels)-1:
                draw.line((x+95, y+24, x+128, y+24), fill=(*LAVENDER, 220), width=3)
        px = 58 + ((frame_index * 17) % 520)
        draw.ellipse((px-6, y+18, px+6, y+30), fill=(*LAVENDER, 255))
    elif scene_index in {10, 11, 12, 13}:
        for i, (name, cat) in enumerate([("TC-01", "POSITIVE"), ("TC-02", "NEGATIVE"),
                                         ("TC-03", "BOUNDARY"), ("TC-04", "SECURITY")]):
            x, y = 95 + (i % 2) * 230, 195 + (i // 2) * 58
            draw.rounded_rectangle((x, y, x+195, y+42), radius=10, fill=(24, 13, 41), outline=(*PURPLE, 240), width=1)
            draw.text((x+12, y+11), f"{name}  ·  {cat}", font=SMALL, fill=WHITE)
    else:
        for i in range(6):
            x = 70 + i * 92
            y = 210 + int(25 * math.sin(frame_index / 4 + i))
            draw.rounded_rectangle((x, y, x+72, y+40), radius=10, fill=(36, 11, 69), outline=(*PURPLE, 230), width=2)
            draw.ellipse((x+31, y+12, x+41, y+22), fill=(*LAVENDER, 245))


def render_scene(chapter_index: int, scene_index: int, title: str, subtitle: str) -> list[Image.Image]:
    frames = []
    for frame_index in range(22):
        image = background(frame_index, chapter_index)
        draw = ImageDraw.Draw(image, "RGBA")
        draw.rounded_rectangle((28, 24, 612, 330), radius=22, fill=(9, 5, 18, 145), outline=(*PURPLE, 105), width=1)
        draw.text((52, 47), "TESTSENTINEL AI  /  CINEMATIC ENGINEERING", font=SMALL, fill=(*LAVENDER, 255))
        draw.text((52, 83), title[:38], font=TITLE, fill=WHITE)
        draw.text((54, 127), subtitle[:68], font=SMALL, fill=MUTED)
        draw_visual(draw, chapter_index * 5 + scene_index, frame_index, chapter_index)
        draw.rectangle((52, 306, 588, 310), fill=(55, 35, 76, 220))
        draw.rectangle((52, 306, 52 + int(536 * (scene_index + (frame_index + 1) / 22) / 5), 310), fill=(*LAVENDER, 255))
        draw.text((52, 316), f"CHAPTER {chapter_index + 1:02}  ·  SCENE {scene_index + 1:02}", font=SMALL, fill=MUTED)
        frames.append(image)
    return frames


def palette_frames(frames: list[Image.Image]) -> list[Image.Image]:
    palette = frames[0].quantize(colors=96, method=Image.Quantize.FASTOCTREE)
    return [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for chapter_index, (filename, scenes) in enumerate(CHAPTERS.items()):
        frames = []
        for scene_index, (title, subtitle) in enumerate(scenes):
            frames.extend(render_scene(chapter_index, scene_index, title, subtitle))
        optimized = palette_frames(frames)
        optimized[0].save(OUT / filename, save_all=True, append_images=optimized[1:], duration=200,
                          loop=0, optimize=True, disposal=2)
        print(f"Rendered {filename}: {len(optimized)} frames, {(OUT / filename).stat().st_size} bytes")


if __name__ == "__main__":
    main()
