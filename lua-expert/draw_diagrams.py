"""Vẽ sơ đồ triệu chứng cho những bệnh chưa có ảnh ruộng nguồn mở."""

from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

OUT = Path(__file__).resolve().parent / "data" / "images"
W, H = 720, 420


def font(size):
    for path in (
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ):
        if Path(path).exists():
            return ImageFont.truetype(path, size)
    return ImageFont.load_default()


def canvas(title, note):
    image = Image.new("RGB", (W, H), "#f7f3e8")
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, W, 46), fill="#1f7a45")
    draw.text((16, 12), title, fill="white", font=font(20))
    draw.rectangle((0, H - 36, W, H), fill="#efe6d2")
    draw.text((16, H - 28), note, fill="#3d3426", font=font(13))
    return image, draw


def leaf(draw, box, fill="#7db354"):
    draw.polygon(
        [
            (box[0] + 30, (box[1] + box[3]) // 2),
            ((box[0] + box[2]) // 2, box[1]),
            (box[2] - 10, (box[1] + box[3]) // 2),
            ((box[0] + box[2]) // 2, box[3]),
        ],
        fill=fill,
    )
    mid_y = (box[1] + box[3]) // 2
    draw.line((box[0] + 40, mid_y, box[2] - 24, mid_y), fill="#2f6b32", width=2)


def save(image, name):
    path = OUT / name
    image.save(path, "PNG")
    return name


def dao_on_co_bong():
    image, draw = canvas("Đạo ôn cổ bông", "Sơ đồ minh họa, không phải ảnh chụp ngoài ruộng")
    draw.line((360, 80, 360, 250), fill="#d8c07a", width=8)
    draw.ellipse((330, 210, 390, 250), fill="#5a3418")
    for x in (300, 340, 380, 420):
        draw.line((360, 90, x, 70), fill="#efe6c2", width=4)
        draw.ellipse((x - 8, 60, x + 8, 78), fill="#f4f0e4")
    return save(image, "dao_on_co_bong.png")


def thoi_be():
    image, draw = canvas("Thối bẹ", "Sơ đồ minh họa, không phải ảnh chụp ngoài ruộng")
    draw.rectangle((300, 70, 420, 300), fill="#6fa84a")
    draw.rounded_rectangle((318, 120, 402, 210), radius=12, fill="#c7b299", outline="#7a3b24", width=4)
    draw.polygon([(330, 150), (360, 130), (390, 155), (360, 175)], fill="#f3e7b0")
    return save(image, "thoi_be.png")


def thoi_than():
    image, draw = canvas("Thối thân", "Sơ đồ minh họa, không phải ảnh chụp ngoài ruộng")
    draw.rectangle((250, 80, 330, 320), fill="#c4a15a")
    draw.rectangle((390, 80, 470, 320), fill="#c4a15a")
    draw.rectangle((330, 110, 390, 290), fill="#4a2c22")
    draw.ellipse((345, 180, 375, 205), fill="#1b1210")
    return save(image, "thoi_than.png")


def hoa_cuc():
    image, draw = canvas("Nấm hoa cúc", "Sơ đồ minh họa, không phải ảnh chụp ngoài ruộng")
    draw.line((180, 300, 540, 120), fill="#8a9a55", width=4)
    for center, color in (
        ((260, 250), "#d6c24a"),
        ((340, 210), "#7f9a3a"),
        ((430, 170), "#e0b04a"),
        ((500, 145), "#6e8f32"),
    ):
        draw.ellipse((center[0] - 28, center[1] - 22, center[0] + 28, center[1] + 22), fill=color, outline="#3d4a22")
    return save(image, "hoa_cuc.png")


def lem_lep():
    image, draw = canvas("Lem lép hạt", "Sơ đồ minh họa, không phải ảnh chụp ngoài ruộng")
    for index, color in enumerate(("#c4a46a", "#8a5a32", "#4e3426", "#b08968", "#6b4428")):
        x = 120 + index * 110
        draw.ellipse((x, 150, x + 70, 250), fill=color, outline="#3a2a18")
    return save(image, "lem_lep.png")


def bac_la():
    image, draw = canvas("Bạc lá", "Sơ đồ minh họa, không phải ảnh chụp ngoài ruộng")
    leaf(draw, (80, 90, 660, 300))
    draw.polygon([(520, 120), (640, 190), (520, 250), (470, 200), (560, 170)], fill="#f4f1df")
    draw.ellipse((600, 175, 618, 190), fill="#e1c15a")
    return save(image, "bac_la.png")


def kresek():
    image, draw = canvas("Kresek trên mạ", "Sơ đồ minh họa, không phải ảnh chụp ngoài ruộng")
    draw.rectangle((330, 250, 390, 320), fill="#6b4b2a")
    draw.polygon([(300, 250), (360, 90), (420, 250)], fill="#a7b56a")
    draw.polygon([(250, 230), (330, 120), (360, 230)], fill="#c2b06a")
    return save(image, "kresek.png")


def dom_soc():
    image, draw = canvas("Đốm sọc vi khuẩn", "Sơ đồ minh họa, không phải ảnh chụp ngoài ruộng")
    leaf(draw, (80, 100, 660, 310))
    for y in (150, 185, 220, 255):
        draw.line((180, y, 560, y - 10), fill="#d8c27a", width=6)
    return save(image, "dom_soc_vk.png")


def vang_lun():
    image, draw = canvas("Vàng lùn", "Sơ đồ minh họa, không phải ảnh chụp ngoài ruộng")
    draw.rectangle((250, 80, 470, 300), outline="#c8c0a4")
    draw.text((150, 70), "cây lành", fill="#607060", font=font(14))
    draw.line((300, 290, 300, 120), fill="#7aaa45", width=4)
    draw.polygon([(300, 130), (250, 190), (350, 190)], fill="#7aaa45")
    draw.line((560, 300, 560, 200), fill="#d7b13a", width=5)
    draw.polygon([(560, 210), (520, 250), (600, 250)], fill="#e0b84a")
    draw.text((500, 70), "cây bệnh", fill="#8a6a20", font=font(14))
    return save(image, "vang_lun.png")


def lun_xoan():
    image, draw = canvas("Lùn xoắn lá", "Sơ đồ minh họa, không phải ảnh chụp ngoài ruộng")
    draw.line((360, 320, 360, 150), fill="#2f7a32", width=6)
    draw.arc((300, 80, 420, 180), 200, 40, fill="#1d5c28", width=8)
    draw.polygon([(330, 150), (300, 210), (345, 190)], fill="#1f6a30")
    draw.line((300, 200, 250, 230), fill="#245c30", width=3)
    return save(image, "lun_xoan.png")


def lua_co():
    image, draw = canvas("Lúa cỏ", "Sơ đồ minh họa, không phải ảnh chụp ngoài ruộng")
    for x in range(220, 520, 28):
        draw.line((x, 310, x + 8, 120 + (x % 40)), fill="#8aaa45", width=3)
    return save(image, "lua_co.png")


def huu_co():
    image, draw = canvas("Ngộ độc hữu cơ", "Sơ đồ minh họa, không phải ảnh chụp ngoài ruộng")
    draw.rectangle((80, 230, 640, 340), fill="#6a5030")
    draw.line((360, 230, 360, 120), fill="#b9a24a", width=5)
    draw.line((300, 300, 250, 250), fill="#241810", width=4)
    draw.line((360, 310, 340, 250), fill="#1b140e", width=4)
    draw.line((420, 300, 460, 255), fill="#2a1c12", width=4)
    return save(image, "ngh_huu_co.png")


def phen():
    image, draw = canvas("Ngộ độc phèn", "Sơ đồ minh họa, không phải ảnh chụp ngoài ruộng")
    leaf(draw, (80, 100, 660, 320), fill="#b7c07a")
    draw.polygon([(500, 130), (630, 200), (500, 250)], fill="#a24b55")
    return save(image, "ngh_phen.png")


def man():
    image, draw = canvas("Ngộ độc mặn", "Sơ đồ minh họa, không phải ảnh chụp ngoài ruộng")
    leaf(draw, (80, 110, 660, 320))
    draw.polygon([(560, 140), (645, 210), (560, 250)], fill="#f4f4f0")
    return save(image, "ngh_man.png")


def thieu():
    image, draw = canvas("Thiếu dinh dưỡng", "Sơ đồ minh họa, không phải ảnh chụp ngoài ruộng")
    leaf(draw, (70, 80, 360, 250), fill="#d2c15a")
    leaf(draw, (380, 150, 670, 330), fill="#d8d3bf")
    draw.line((430, 240, 620, 240), fill="#f7f7f2", width=8)
    return save(image, "thieu_dinh_duong.png")


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    made = [
        dao_on_co_bong(),
        thoi_be(),
        thoi_than(),
        hoa_cuc(),
        lem_lep(),
        bac_la(),
        kresek(),
        dom_soc(),
        vang_lun(),
        lun_xoan(),
        lua_co(),
        huu_co(),
        phen(),
        man(),
        thieu(),
    ]
    print("\n".join(made))


if __name__ == "__main__":
    main()
