"""Render one continuous 60-second, 16:9 TestSentinel portfolio film."""
from __future__ import annotations

import math
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "assets" / "animations" / "TestSentinel-AI-Cinematic.gif"
LEGACY = ROOT / "docs" / "assets" / "animations"
WIDTH, HEIGHT, FPS = 640, 360, 20
SAFE = (28, 20, WIDTH - 28, HEIGHT - 18)
BLACK = (9, 5, 18)
ROYAL = (36, 11, 69)
VIOLET = (139, 92, 246)
LAVENDER = (192, 132, 252)
WHITE = (245, 240, 255)
MUTED = (190, 174, 215)
FONT_ROOT = Path("/usr/share/fonts/truetype/dejavu")
FONT = ImageFont.truetype(str(FONT_ROOT / "DejaVuSans.ttf"), 13)
SMALL = ImageFont.truetype(str(FONT_ROOT / "DejaVuSans.ttf"), 10)
TITLE = ImageFont.truetype(str(FONT_ROOT / "DejaVuSans-Bold.ttf"), 25)
WORDMARK = ImageFont.truetype(str(FONT_ROOT / "DejaVuSans-Bold.ttf"), 34)
TIMELINE = [
    (4, "TESTSENTINEL AI", "EVIDENCE-AWARE QUALITY ENGINEERING", "logo"),
    (4, "Why TestSentinel AI", "Turn scattered business rules into reviewable quality evidence.", "purpose"),
    (
        6,
        "One governed system",
        "Requirements, agents, retrieval, providers, human review and audit.",
        "architecture",
    ),
    (
        6,
        "Seven-agent target workflow",
        "Analyst / retrieval / design / automation / review / defect / report",
        "agents",
    ),
    (
        6,
        "Retrieve before you generate",
        "Documents / chunks / embeddings / vector search / evidence citations",
        "rag",
    ),
    (
        5,
        "Model choice stays explicit",
        "Mock / GPT / Claude / Ollama / prompts / context / schemas",
        "providers",
    ),
    (
        6,
        "Requirement to test",
        "Positive / negative / boundary / security / regression / traceability",
        "tests",
    ),
    (
        5,
        "MCP with controlled tools",
        "Agent request / authorization boundary / scoped tool / audited result",
        "mcp",
    ),
    (
        5,
        "Human review is a security gate",
        "Artifact digest / reviewer decision / expiry / audit / execution locked",
        "security",
    ),
    (
        5,
        "Measure what the run can prove",
        "Coverage / citation validity / duplicates / latency / token usage",
        "evaluation",
    ),
    (
        4,
        "Built with engineering discipline",
        "Python / FastAPI / Streamlit / SQLite / Pytest / Ruff / CI",
        "stack",
    ),
    (4, "Nidhi Dongre", "Data Engineering / Generative AI / Agentic Automation", "closing"),
]


def make_backdrop() -> Image.Image:
    image = Image.new("RGB", (WIDTH, HEIGHT))
    draw = ImageDraw.Draw(image)
    for y in range(HEIGHT):
        blend = y / HEIGHT
        color = (int(9 + 11 * blend), int(5 + 2 * blend), int(18 + 25 * blend))
        draw.line((0, y, WIDTH, y), fill=color)
    haze = Image.new("RGBA", (WIDTH, HEIGHT), (0, 0, 0, 0))
    haze_draw = ImageDraw.Draw(haze)
    for radius, alpha in ((190, 10), (145, 13), (95, 16)):
        haze_draw.ellipse((450-radius, 92-radius, 450+radius, 92+radius),
                          fill=(*VIOLET, alpha))
    image = Image.alpha_composite(image.convert("RGBA"), haze)
    draw = ImageDraw.Draw(image, "RGBA")
    for x in range(14, WIDTH, 32):
        draw.line((x, 0, x, HEIGHT), fill=(192, 132, 252, 10), width=1)
    for y in range(10, HEIGHT, 32):
        draw.line((0, y, WIDTH, y), fill=(192, 132, 252, 8), width=1)
    return image


BACKDROP = make_backdrop()


def rounded(draw: ImageDraw.ImageDraw, box: tuple[int, int, int, int], radius: int = 12) -> None:
    draw.rounded_rectangle(box, radius=radius, fill=(19, 11, 32, 225),
                            outline=(*LAVENDER, 175), width=1)


def centered(draw: ImageDraw.ImageDraw, xy: tuple[int, int], text: str,
             font: ImageFont.FreeTypeFont, fill=WHITE) -> None:
    draw.text(xy, text, font=font, fill=fill, anchor="mm")


def particles(draw: ImageDraw.ImageDraw, frame: int, count: int = 24) -> None:
    phase = 2 * math.pi * frame / (60 * FPS)
    for idx in range(count):
        x = idx * 97 + int(20 * math.cos(phase + idx))
        y = idx * 53 % HEIGHT + int(15 * math.sin(phase + idx))
        x %= WIDTH
        radius = 1 + idx % 3
        draw.ellipse((x-radius, y-radius, x+radius, y+radius),
                     fill=(*LAVENDER, 145 + (idx * 3) % 105))


def header(draw: ImageDraw.ImageDraw, title: str, subtitle: str, frame: int) -> None:
    draw.text((38, 28), "TESTSENTINEL AI  /  QUALITY ENGINEERING", font=SMALL, fill=LAVENDER)
    draw.text((38, 53), title, font=TITLE, fill=WHITE)
    draw.text((40, 88), subtitle[:76], font=SMALL, fill=MUTED)
    draw.line((38, 109, 602, 109), fill=(192, 132, 252, 75), width=1)


def draw_scene(draw: ImageDraw.ImageDraw, kind: str, title: str, subtitle: str,
               frame: int, local_frame: int, elapsed: int, total: int) -> None:
    if kind == "closing":
        phase = 2 * math.pi * frame / (60 * FPS)
        center_x, center_y = 320, 150
        for index in range(5):
            radius = 42 + index * 15 + int(2 * math.sin(phase + index))
            draw.ellipse(
                (center_x - radius, center_y - radius, center_x + radius, center_y + radius),
                outline=(*VIOLET, 70 + index * 22),
                width=1,
            )
        centered(draw, (320, 100), "ENGINEERED WITH INTENT", SMALL, LAVENDER)
        centered(draw, (320, 153), "NIDHI DONGRE", WORDMARK)
        draw.line((160, 203, 480, 203), fill=(*LAVENDER, 190), width=2)
        centered(draw, (320, 231), "DATA ENGINEERING  /  GENERATIVE AI  /  AUTOMATION", SMALL)
        centered(draw, (320, 264), "github.com/nidhi2025-arch", FONT, LAVENDER)
        centered(draw, (320, 310), "TESTSENTINEL AI  -  QUALITY ENGINEERING", SMALL, MUTED)
        return

    if kind == "logo":
        phase = 2 * math.pi * frame / (60 * FPS)
        pulse = 5 + int(4 * math.sin(phase))
        for radius, alpha in ((100 + pulse, 18), (74 + pulse, 27), (48 + pulse, 42)):
            draw.ellipse((320-radius, 194-radius, 320+radius, 194+radius),
                         outline=(*LAVENDER, alpha), width=3)
        draw.polygon([(320, 131), (365, 150), (358, 204), (320, 231),
                      (282, 204), (275, 150)], fill=(36, 11, 69, 245),
                     outline=(*LAVENDER, 255))
        draw.line((292, 181, 310, 181, 321, 161, 333, 201, 343, 181, 351, 181),
                  fill=WHITE, width=4)
        centered(draw, (320, 259), "TESTSENTINEL AI", WORDMARK)
        centered(draw, (320, 294), "NIDHI DONGRE", FONT, LAVENDER)
        return

    header(draw, title, subtitle, frame)
    if kind == "purpose":
        rounded(draw, (45, 135, 294, 292), 18)
        rounded(draw, (346, 135, 595, 292), 18)
        centered(draw, (169, 162), "TODAY", FONT, LAVENDER)
        centered(draw, (470, 162), "WITH TESTSENTINEL", FONT, LAVENDER)
        before = ("Manual interpretation", "Scattered test evidence", "Slow regression prep")
        after = ("Structured scenarios", "Source-linked evidence", "Human-reviewed artifacts")
        for i, label in enumerate(before):
            centered(draw, (169, 201 + i * 27), label, SMALL)
        for i, label in enumerate(after):
            centered(draw, (470, 201 + i * 27), label, SMALL)
        draw.line((302, 213, 337, 213), fill=(*LAVENDER, 255), width=3)
        draw.polygon([(338, 213), (329, 207), (329, 219)], fill=LAVENDER)
    elif kind == "architecture":
        labels = ["REQ", "RAG", "AGENTS", "LLM", "REVIEW", "AUDIT", "API"]
        points = []
        for i, _label in enumerate(labels):
            angle = 2 * math.pi * i / len(labels) + local_frame * 0.008
            x, y = 320 + 220 * math.cos(angle), 211 + 74 * math.sin(angle)
            points.append((x, y))
        for x, y in points:
            draw.line((320, 211, x, y), fill=(139, 92, 246, 105), width=2)
        draw.ellipse((282, 173, 358, 249), fill=(36, 11, 69, 250),
                     outline=(*LAVENDER, 255), width=2)
        centered(draw, (320, 211), "CORE", FONT)
        for (x, y), label in zip(points, labels, strict=True):
            draw.ellipse((x-26, y-20, x+26, y+20), fill=(36, 11, 69, 255),
                         outline=(*VIOLET, 255), width=2)
            centered(draw, (x, y), label, SMALL)
    elif kind == "agents":
        labels = ["ANALYST", "RETRIEVAL", "TEST DESIGN", "AUTOMATION", "REVIEW", "DEFECT AI", "REPORTS"]
        points = []
        for i, label in enumerate(labels):
            angle = 2 * math.pi * i / 7 - math.pi / 2 + local_frame * 0.012
            x, y = 320 + 210 * math.cos(angle), 218 + 87 * math.sin(angle)
            points.append((x, y, label))
        for x, y, _ in points:
            draw.line((320, 218, x, y), fill=(139, 92, 246, 125), width=2)
        draw.ellipse((288, 186, 352, 250), fill=(36, 11, 69, 255),
                     outline=(*LAVENDER, 255), width=3)
        centered(draw, (320, 218), "GRAPH", SMALL)
        for x, y, label in points:
            rounded(draw, (int(x-42), int(y-18), int(x+42), int(y+18)), 10)
            centered(draw, (x, y), label, SMALL)
    elif kind == "rag":
        labels = ["DOCS", "CHUNKS", "EMBED", "FAISS", "CITATION"]
        xs = [64, 190, 316, 442, 568]
        for i, (x, label) in enumerate(zip(xs, labels, strict=True)):
            rounded(draw, (x-43, 190, x+43, 236), 12)
            centered(draw, (x, 213), label, SMALL)
            if i < len(xs)-1:
                draw.line((x+46, 213, xs[i+1]-47, 213), fill=(*LAVENDER, 210), width=2)
        px = 64 + (local_frame * 7) % 504
        draw.ellipse((px-6, 207, px+6, 219), fill=WHITE)
        centered(draw, (320, 270), "Current local path: SQLite chunks + lexical fallback", SMALL, MUTED)
        centered(draw, (320, 290), "FAISS and embeddings are optional / incomplete", SMALL, LAVENDER)
    elif kind == "providers":
        labels = ["MOCK", "GPT", "CLAUDE", "OLLAMA"]
        xs = [100, 247, 393, 540]
        for x, label in zip(xs, labels, strict=True):
            rounded(draw, (x-52, 157, x+52, 204), 15)
            centered(draw, (x, 180), label, FONT)
        draw.line((100, 229, 540, 229), fill=(*VIOLET, 230), width=3)
        centered(draw, (320, 229), "EXPLICIT PROVIDER GATEWAY", SMALL, WHITE)
        rounded(draw, (92, 256, 548, 298), 13)
        centered(draw, (320, 277), "Versioned prompts / context budgets / Pydantic schemas", SMALL)
    elif kind == "tests":
        rounded(draw, (45, 155, 184, 211), 14)
        centered(draw, (114, 183), "REQ-001", FONT)
        cases = [("POSITIVE", 244, 151), ("NEGATIVE", 407, 151),
                 ("BOUNDARY", 244, 222), ("SECURITY", 407, 222)]
        for label, x, y in cases:
            rounded(draw, (x, y, x+138, y+45), 12)
            centered(draw, (x+69, y+22), label, SMALL)
            draw.line((184, 183, x, y+22), fill=(192, 132, 252, 170), width=2)
        centered(draw, (320, 290), "REQ-001  /  TS-01  TS-02  TS-03  TS-04", SMALL, LAVENDER)
    elif kind == "mcp":
        labels = [(105, "AGENT"), (268, "MCP CLIENT"), (431, "POLICY"), (564, "TOOL")]
        for x, label in labels:
            rounded(draw, (x-48, 180, x+48, 230), 14)
            centered(draw, (x, 205), label, SMALL)
        for (left, _), (right, _) in zip(labels, labels[1:], strict=False):
            draw.line((left+50, 205, right-50, 205), fill=(*LAVENDER, 230), width=3)
        px = 107 + (local_frame * 9) % 455
        draw.ellipse((px-5, 200, px+5, 210), fill=WHITE)
        centered(draw, (320, 268), "Narrow tools / validated inputs / access policy", SMALL, MUTED)
    elif kind == "security":
        draw.polygon([(320, 131), (390, 158), (382, 230), (320, 275),
                      (258, 230), (250, 158)], fill=(36, 11, 69, 245),
                     outline=(*LAVENDER, 255))
        draw.line((291, 196, 312, 218, 353, 171), fill=WHITE, width=7)
        for i, text in enumerate(("ARTIFACT HASH", "REVIEWER DECISION", "EXPIRY + AUDIT")):
            rounded(draw, (55, 150+i*45, 200, 183+i*45), 9)
            centered(draw, (127, 167+i*45), text, SMALL)
        centered(draw, (500, 177), "EXECUTION", SMALL, LAVENDER)
        centered(draw, (500, 204), "LOCKED", FONT, WHITE)
    elif kind == "evaluation":
        labels = ["CITATIONS", "COVERAGE", "DUPLICATES", "LATENCY"]
        for i, label in enumerate(labels):
            x = 85 + i * 125
            rounded(draw, (x-48, 151, x+48, 186), 10)
            centered(draw, (x, 168), label, SMALL)
        points = [(74+i*24, 270-int(44*abs(math.sin(i/5 + local_frame/8)))) for i in range(21)]
        draw.line(points, fill=(*LAVENDER, 255), width=3)
        draw.line((72, 282, 570, 282), fill=(192, 132, 252, 100), width=1)
        centered(
            draw,
            (320, 303),
            "Illustrative visualization / no fabricated benchmark values",
            SMALL,
            MUTED,
        )
    elif kind == "stack":
        technologies = ["PYTHON", "FASTAPI", "STREAMLIT", "SQLITE", "PYTEST", "RUFF", "ACTIONS"]
        for i, label in enumerate(technologies):
            x = 67 + i * 84
            rounded(draw, (x-37, 180, x+37, 224), 10)
            centered(draw, (x, 202), label, SMALL)
        for i in range(6):
            draw.line((104+i*84, 246, 151+i*84, 246), fill=(*VIOLET, 220), width=2)
        centered(draw, (320, 277), "Lint / test / coverage / publish static presentation", SMALL, LAVENDER)

    # Shared progress marker; all typography remains inside the 16:9 safe margin.
    draw.rounded_rectangle((38, 329, 602, 333), radius=2, fill=(55, 35, 76, 230))
    progress_x = 38 + int(564 * elapsed / total)
    draw.rounded_rectangle((38, 329, max(40, progress_x), 333), radius=2, fill=(*LAVENDER, 255))


def main() -> None:
    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    base = BACKDROP.copy()
    frames: list[Image.Image] = []
    elapsed = 0
    previous_frame = None
    for seconds, title, subtitle, kind in TIMELINE:
        scene_frames = []
        for local_frame in range(seconds * FPS):
            image = base.copy()
            draw = ImageDraw.Draw(image, "RGBA")
            particles(draw, elapsed + local_frame)
            draw_scene(draw, kind, title, subtitle, elapsed + local_frame,
                       local_frame, elapsed + local_frame, 60 * FPS)
            current = image.convert("RGB")
            if previous_frame is not None and local_frame < 5:
                current = Image.blend(previous_frame, current, (local_frame + 1) / 5)
            scene_frames.append(current)
        frames.extend(scene_frames)
        previous_frame = scene_frames[-1]
        elapsed += seconds * FPS

    opening_frame = frames[0]
    for blend_index in range(5):
        frame_index = len(frames) - 5 + blend_index
        blend = (blend_index + 1) / 5
        frames[frame_index] = Image.blend(frames[frame_index], opening_frame, blend)

    palette = frames[0].quantize(colors=96, method=Image.Quantize.FASTOCTREE)
    indexed = [frame.quantize(palette=palette, dither=Image.Dither.NONE) for frame in frames]
    frame_duration_ms = 1000 // FPS
    indexed[0].save(OUTPUT, save_all=True, append_images=indexed[1:], duration=frame_duration_ms,
                    loop=0, optimize=True, disposal=1)
    total_ms = 0
    with Image.open(OUTPUT) as check:
        frame_count = check.n_frames
        for frame_number in range(frame_count):
            check.seek(frame_number)
            total_ms += check.info.get("duration", 0)
        expected_frames = 60 * FPS
        minimum_frames = expected_frames * 9 // 10
        if (
            check.size != (WIDTH, HEIGHT)
            or frame_count < minimum_frames
            or total_ms != 60_000
        ):
            raise RuntimeError(
                "Unexpected film dimensions, frame count or duration: "
                f"{check.size}, {frame_count}, {total_ms}"
            )
    for old in LEGACY.glob("0[1-4]-*.gif"):
        old.unlink()
    size = OUTPUT.stat().st_size
    print(
        f"Film: {OUTPUT.relative_to(ROOT)} | {WIDTH}x{HEIGHT} | "
        f"{frame_count} frames | {total_ms} ms | {size} bytes"
    )


if __name__ == "__main__":
    main()
