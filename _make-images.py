# Makes the social share card (1200x630) and WebP copies of the screenshots:  python _make-images.py
# (GitHub Pages skips files starting with "_", so this script isn't published.)
import os
from PIL import Image, ImageDraw, ImageFont
D = os.path.dirname(os.path.abspath(__file__))
F = 'C:/Windows/Fonts/'
W, H = 1200, 630
NAVY, INK, BG = (30, 58, 138), (12, 25, 48), (8, 21, 41)

card = Image.new('RGB', (W, H), (255, 255, 255))
d = ImageDraw.Draw(card)
d.rectangle([0, 0, W, 10], fill=NAVY)
mark = Image.open(os.path.join(D, 'assets/brand/logo-mark-512.png')).convert('RGBA')
mark.thumbnail((96, 96), Image.LANCZOS)  # keeps its shape
card.paste(mark, (64, 64), mark)
d.text((176, 80), 'AI Project Hub', font=ImageFont.truetype(F + 'segoeuib.ttf', 54), fill=INK)
big = ImageFont.truetype(F + 'segoeuib.ttf', 46)
for i, line in enumerate(['A shared brain for your', 'Claude projects']):
    d.text((64, 214 + i * 58), line, font=big, fill=NAVY)
small = ImageFont.truetype(F + 'segoeui.ttf', 26)
for i, line in enumerate(['Claude Code threads, claude.ai chats,', 'groups, and bots in one desktop app.', 'Windows and Mac.']):
    d.text((64, 356 + i * 36), line, font=small, fill=(70, 80, 100))
d.text((64, 548), 'getaiprojecthub.com', font=ImageFont.truetype(F + 'segoeuib.ttf', 26), fill=NAVY)
shot = Image.open(os.path.join(D, 'assets/shots/hero-devices.png')).convert('RGBA')
shot.thumbnail((560, 560), Image.LANCZOS)  # keeps its shape
panel = Image.new('RGB', (W - 610, H - 10), BG)
card.paste(panel, (610, 10))
card.paste(shot, (610 + (W - 610 - shot.width) // 2, 10 + (H - 10 - shot.height) // 2), shot)
card.save(os.path.join(D, 'assets/brand/social-card.png'), optimize=True)

for name in ['hero-devices', 'laptop-large', 'bot-flow']:
    im = Image.open(os.path.join(D, f'assets/shots/{name}.png'))
    im.save(os.path.join(D, f'assets/shots/{name}.webp'), 'WEBP', quality=84, method=6)
print('images made')
