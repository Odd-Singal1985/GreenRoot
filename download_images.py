from io import BytesIO
from pathlib import Path
import requests
from PIL import Image, ImageDraw

IMAGES_DIR = Path(__file__).resolve().parent / "static" / "images"
HEADERS = {
    "User-Agent": "GreenRootNurseryCollegeProject/1.0 (contact@greenroot.in)"
}

# Direct image URLs (Wikimedia Commons & Pexels)
IMAGE_SOURCES = [
    (
        "money_plant.jpg",
        "Money Plant",
        "https://images.pexels.com/photos/4503273/pexels-photo-4503273.jpeg?auto=compress&cs=tinysrgb&w=900",
        (600, 600),
    ),
    (
        "snake_plant.jpg",
        "Snake Plant",
        "https://images.pexels.com/photos/2123482/pexels-photo-2123482.jpeg?auto=compress&cs=tinysrgb&w=900",
        (600, 600),
    ),
    (
        "aloe_vera.jpg",
        "Aloe Vera",
        "https://images.pexels.com/photos/2239676/pexels-photo-2239676.jpeg?auto=compress&cs=tinysrgb&w=900",
        (600, 600),
    ),
    (
        "peace_lily.jpg",
        "Peace Lily",
        "https://images.pexels.com/photos/4503751/pexels-photo-4503751.jpeg?auto=compress&cs=tinysrgb&w=900",
        (600, 600),
    ),
    (
        "ceramic_planter.jpg",
        "Ceramic Planter",
        "https://images.pexels.com/photos/4503269/pexels-photo-4503269.jpeg?auto=compress&cs=tinysrgb&w=900",
        (600, 600),
    ),
    (
        "terracotta_pot.jpg",
        "Terracotta Pot",
        "https://images.pexels.com/photos/4505166/pexels-photo-4505166.jpeg?auto=compress&cs=tinysrgb&w=900",
        (600, 600),
    ),
    (
        "garden_tool_set.jpg",
        "Garden Tool Set",
        "https://images.pexels.com/photos/4505161/pexels-photo-4505161.jpeg?auto=compress&cs=tinysrgb&w=900",
        (600, 600),
    ),
    (
        "watering_can.jpg",
        "Watering Can",
        "https://images.pexels.com/photos/4505171/pexels-photo-4505171.jpeg?auto=compress&cs=tinysrgb&w=900",
        (600, 600),
    ),
    (
        "hero.jpg",
        "GreenRoot Nursery",
        "https://images.pexels.com/photos/4503270/pexels-photo-4503270.jpeg?auto=compress&cs=tinysrgb&w=1600",
        (1600, 600),
    ),
]


def crop_and_resize(img, target_size):
    target_w, target_h = target_size
    w, h = img.size
    target_ratio = target_w / target_h
    current_ratio = w / h

    if current_ratio > target_ratio:
        new_w = int(h * target_ratio)
        left = (w - new_w) // 2
        img = img.crop((left, 0, left + new_w, h))
    else:
        new_h = int(w / target_ratio)
        top = (h - new_h) // 2
        img = img.crop((0, top, w, top + new_h))

    return img.resize((target_w, target_h), Image.Resampling.LANCZOS)


def make_placeholder(label, target_size):
    img = Image.new("RGB", target_size, color=(205, 205, 200))
    draw = ImageDraw.Draw(img)
    draw.text((24, target_size[1] // 2 - 10), label, fill=(50, 50, 50))
    return img


def main():
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    for filename, label, url, size in IMAGE_SOURCES:
        out_path = IMAGES_DIR / filename
        try:
            resp = requests.get(url, headers=HEADERS, timeout=15)
            resp.raise_for_status()
            img = Image.open(BytesIO(resp.content)).convert("RGB")
            img = crop_and_resize(img, size)
            img.save(out_path, "JPEG", quality=88)
            print(f"Downloaded: {filename}")
        except Exception as exc:
            print(f"FAILED {filename}: {exc} -> generating placeholder")
            placeholder = make_placeholder(label, size)
            placeholder.save(out_path, "JPEG", quality=85)


if __name__ == "__main__":
    main()
