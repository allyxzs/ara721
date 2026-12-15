"""Gera print.png e demo.gif (820x460): quadro de giz da oficina."""
import os
from PIL import Image, ImageDraw, ImageFont

RAIZ = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "assets")
os.makedirs(RAIZ, exist_ok=True)


def fonte(tam, negrito=False):
    for caminho in ("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf" if negrito
                    else "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
                    "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"):
        if os.path.exists(caminho):
            return ImageFont.truetype(caminho, tam)
    return ImageFont.load_default()


def cena(quadro=0):
    img = Image.new("RGB", (820, 460), (59, 42, 28))
    d = ImageDraw.Draw(img)
    for x in range(0, 820, 92):
        d.line([(x, 0), (x, 460)], fill=(52, 38, 26), width=3)
    d.rounded_rectangle([36, 28, 784, 400], 8, fill=(34, 57, 46), outline=(138, 90, 51), width=16)
    d.text((76, 56), "Regras da oficina", font=fonte(40, True), fill=(244, 241, 228))
    d.text((78, 108), "ARA 721 · Lint Personalizado", font=fonte(19), fill=(242, 209, 107))
    regras = ["1. linha até 88 caracteres", "2. nada de tabs · função em snake_case",
              "3. classe em PascalCase", "4. eval/exec nem pensar"]
    for i, r in enumerate(regras):
        d.text((82, 152 + i * 34), r, font=fonte(20), fill=(244, 241, 228))
    # giz sublinhando a regra da vez + nota riscada
    y = 178 + (quadro % 4) * 34
    d.line([(80, y), (80 + 30 * (quadro + 1), y)], fill=(242, 209, 107), width=4)
    d.ellipse([596, 250, 726, 366], outline=(242, 209, 107), width=4)
    d.text((622, 282), "73", font=fonte(52, True), fill=(242, 209, 107))
    d.text((634, 338), "/100", font=fonte(18), fill=(244, 241, 228))
    d.text((82, 306), "6 violações na demo", font=fonte(20), fill=(255, 157, 138))
    # bandeja com giz e apagador
    d.rectangle([60, 404, 760, 420], fill=(110, 72, 40))
    d.rounded_rectangle([120 + quadro * 22, 392, 210 + quadro * 22, 404], 6, fill=(244, 241, 228))
    d.rectangle([620, 384, 694, 404], fill=(91, 70, 50))
    d.rectangle([620, 376, 694, 386], fill=(43, 43, 43))
    return img


cena(3).save(os.path.join(RAIZ, "print.png"))
quadros = [cena(i) for i in range(12)]
quadros[0].save(os.path.join(RAIZ, "demo.gif"), save_all=True,
                append_images=quadros[1:], duration=140, loop=0)
print("print.png e demo.gif gerados em", RAIZ)
