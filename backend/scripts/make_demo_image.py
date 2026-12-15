"""Render docs/demo.png from a real engine run on the ferry example."""
import sys
import textwrap
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from app.core import check_answer  # noqa: E402
from PIL import Image, ImageDraw, ImageFont  # noqa: E402

ANSWER = ("The ferry leaves every 45 minutes and an adult return ticket "
          "costs 18 dollars. Children travel free on weekends. "
          "The crossing takes two hours in rough weather.")
SOURCES = [{"title": "Harbour timetable",
            "text": "The ferry to the island leaves the harbour every 45 "
                    "minutes. A return ticket costs 18 dollars for adults "
                    "and 9 dollars for children."}]
COLOURS = {"supported": (30, 107, 58), "partial": (154, 106, 0),
           "unsupported": (164, 38, 31)}


def font(size, bold=False):
    names = ["/usr/share/fonts/truetype/dejavu/DejaVuSerif-Bold.ttf" if bold
             else "/usr/share/fonts/truetype/dejavu/DejaVuSerif.ttf"]
    for name in names:
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def main() -> None:
    result = check_answer(ANSWER, SOURCES)
    img = Image.new("RGB", (1200, 760), (247, 243, 234))
    draw = ImageDraw.Draw(img)
    draw.text((60, 44), "GROUNDCHECK AI", font=font(20, True),
              fill=(107, 100, 85))
    draw.text((60, 84), "Is that answer in the sources?", font=font(44),
              fill=(28, 26, 22))
    draw.text((60, 150), f"{result['groundedness']:.0f}% grounded",
              font=font(34, True), fill=(28, 26, 22))
    counts = result["counts"]
    draw.text((430, 160),
              f"{counts['supported']} supported   {counts['partial']} "
              f"partial   {counts['unsupported']} unsupported",
              font=font(22), fill=(107, 100, 85))
    y = 224
    for claim in result["claims"]:
        colour = COLOURS[claim["verdict"]]
        draw.rounded_rectangle([60, y, 300, y + 36], 18, outline=colour,
                               width=2)
        draw.text((78, y + 6),
                  f"{claim['verdict'].upper()}  {claim['score']:.2f}",
                  font=font(19, True), fill=colour)
        y += 50
        for line in textwrap.wrap(claim["claim"], 78):
            draw.text((60, y), line, font=font(24), fill=(28, 26, 22))
            y += 32
        for line in textwrap.wrap("Evidence: " + claim["evidence"], 84):
            draw.text((84, y), line, font=font(20), fill=(90, 84, 70))
            y += 28
        y += 26
    out = Path(__file__).resolve().parents[2] / "docs" / "demo.png"
    out.parent.mkdir(parents=True, exist_ok=True)
    img.save(out)
    print(f"wrote {out}")


if __name__ == "__main__":
    main()
