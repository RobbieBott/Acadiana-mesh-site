from PIL import Image, ImageDraw, ImageFont
ORANGE = (249, 77, 0, 255)
FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 30)
def go(name, boxes, crop=None):
    im = Image.open(f"raw/{name}.png").convert("RGBA"); d = ImageDraw.Draw(im)
    for x0, y0, x1, y1, n, bx, by in boxes:
        d.rounded_rectangle([x0, y0, x1, y1], radius=14, outline=ORANGE, width=6)
    for x0, y0, x1, y1, n, bx, by in boxes:
        if n:
            r = 22
            d.ellipse([bx-r, by-r, bx+r, by+r], fill=ORANGE, outline=(255,255,255,255), width=3)
            d.text((bx, by), str(n), fill="white", font=FONT, anchor="mm")
    if crop: im = im.crop((0, 0, im.width, crop))
    im.convert("RGB").save(f"shots/{name}.png", optimize=True)
    print(name, im.size)
go("home", [(48, 342, 112, 402, 1, 112, 344), (48, 444, 112, 504, 2, 112, 446), (672, 30, 726, 86, 3, 674, 98), (728, 30, 776, 86, 4, 772, 98)], crop=640)
go("roles", [(6, 340, 794, 432, 1, 770, 340), (6, 544, 794, 636, 2, 770, 544)], crop=880)
go("esp32-page", [(24, 656, 254, 716, 1, 252, 660), (10, 804, 220, 888, 2, 214, 806), (488, 804, 790, 888, 3, 774, 806)], crop=930)
go("esp32-download", [(186, 280, 770, 334, 1, 764, 282), (186, 366, 676, 420, 2, 670, 368)])
go("nrf52-page", [(26, 366, 774, 562, 4, 760, 370), (10, 864, 346, 946, 1, 334, 866), (366, 864, 642, 946, 2, 632, 866), (10, 1024, 220, 1108, 3, 214, 1026)], crop=1140)
go("nrf52-download", [(98, 280, 592, 332, 1, 586, 282), (98, 366, 594, 418, 2, 588, 368), (98, 452, 582, 506, 3, 576, 454), (98, 540, 770, 594, 4, 764, 542)], crop=720)
