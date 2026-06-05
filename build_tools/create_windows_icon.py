"""Generate a Windows .ico file from the SVG application icon."""

from __future__ import annotations

from PIL import Image, ImageDraw

from project_paths import get_project_root


def draw_icon(size: int) -> Image.Image:
    """Draw the application icon at a requested square size."""

    image = Image.new("RGBA", (size, size), (239, 246, 255, 0))
    draw = ImageDraw.Draw(image)
    scale = size / 256

    def box(coords: tuple[int, int, int, int]) -> tuple[int, int, int, int]:
        return tuple(int(value * scale) for value in coords)

    draw.rounded_rectangle(
        box((22, 22, 234, 234)),
        radius=int(48 * scale),
        fill="#eff6ff",
    )
    draw.rounded_rectangle(
        box((47, 31, 193, 225)),
        radius=int(18 * scale),
        fill="#ffffff",
        outline="#1d4ed8",
        width=max(2, int(8 * scale)),
    )
    draw.polygon(
        [
            box((148, 32, 148, 32))[0:2],
            box((194, 102, 194, 102))[0:2],
            box((148, 102, 148, 102))[0:2],
        ],
        fill="#bfdbfe",
    )
    line_width = max(3, int(12 * scale))
    for y, x2 in ((124, 163), (151, 145), (178, 163)):
        draw.line(box((79, y, x2, y)), fill="#334155", width=line_width)

    draw.ellipse(
        box((142, 142, 226, 226)),
        fill="#2563eb",
        outline="#ffffff",
        width=max(2, int(8 * scale)),
    )
    draw.line(box((166, 184, 202, 184)), fill="#ffffff", width=max(3, int(10 * scale)))
    draw.line(box((184, 166, 184, 202)), fill="#ffffff", width=max(3, int(10 * scale)))
    return image


def main() -> int:
    project_root = get_project_root()
    output_path = project_root / "assets" / "app_icon.ico"
    output_path.parent.mkdir(parents=True, exist_ok=True)
    sizes = [16, 24, 32, 48, 64, 128, 256]
    base_image = draw_icon(256)
    base_image.save(
        output_path,
        format="ICO",
        sizes=[(size, size) for size in sizes],
    )
    print(f"Generated {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
