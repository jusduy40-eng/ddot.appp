from PIL import Image, ImageDraw, ImageFont

img = Image.new('RGB', (256, 256), color='#0a0e14')
draw = ImageDraw.Draw(img)

# วงกลม
draw.ellipse([28, 28, 228, 228], fill='#3b82f6', outline='#2563eb', width=8)

# ตัว D
try:
    font = ImageFont.truetype("arial.ttf", 120)
except:
    font = ImageFont.load_default()

draw.text((88, 68), "D", fill="white", font=font)
draw.text((78, 148), "D", fill="white", font=font)

img.save('icon.ico', 'ICO')
print("✅ Created icon.ico")