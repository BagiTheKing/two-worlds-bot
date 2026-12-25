"""The film's credits: white on black, rolling up once."""
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CREDITS = [("TWO WORLDS, ONE GLITCH", "title"), ("", "gap"), ("a fan animation", "small"), ("", "gap"),
           ("STEVE", "head"), ("THE NOOB", "head"), ("PATCH", "head"), ("NULL", "head"), ("", "gap"),
           ("Voices: AI (Gemini), directed by @GLITCHBOUND2469", "small"),
           ("Animated in Blender", "small"), ("Steve rig: EpicPiggy_1401356 (BlendSwap, CC-BY), reworked", "small"),
           ("Block textures: the MCprep default pack", "small"), ("", "gap"),
           ("Minecraft and Roblox are trademarks of their owners.", "tiny"),
           ("This fan film is not affiliated with or endorsed by them.", "tiny"), ("", "gap"),
           ("Thank you for watching.", "small"), ("@GLITCHBOUND2469", "head")]


def credits_frame(path, t, length, w, h):
    """t: seconds since the credits began (one second of black first)."""
    from PIL import Image, ImageDraw, ImageFont
    sys.path.insert(0, os.path.join(HERE, ".."))
    import assemble as A
    im = Image.new("RGB", (w, h), (0, 0, 0))
    if t >= 1.0:
        d = ImageDraw.Draw(im)
        k = h / 1080
        size = {"title": 86, "head": 54, "small": 36, "tiny": 28}
        step = {"title": 120, "head": 78, "small": 58, "tiny": 44, "gap": 60}
        fonts = {n: ImageFont.truetype(A.FONT, int(v * k)) for n, v in size.items()}
        total = sum(step[n] for _, n in CREDITS) * k
        u = min(1.0, (t - 1.0) / (length - 2.6))
        y = h + 20 * k - u * (total + h * 0.62)
        for text, n in CREDITS:
            if n != "gap" and -100 < y < h + 100:
                col = (255, 255, 255) if n in ("title", "head") else (200, 200, 210)
                d.text(((w - d.textlength(text, font=fonts[n])) / 2, y), text, font=fonts[n], fill=col)
            y += step[n] * k
        fade = max(0.0, min(1.0, (t - 1.0) / 0.6, (length - 0.1 - t) / 0.8))
        if fade < 1:
            im = Image.eval(im, lambda v: int(v * fade))
    im.save(path)
