import sys
from PIL import Image

def remove_black_background(input_path, output_path):
    img = Image.open(input_path).convert("RGBA")
    data = img.getdata()

    new_data = []
    for item in data:
        # Calculate brightness/luminance
        r, g, b, a = item
        # Calculate the max color value to determine alpha (keep colors opaque, but black transparent)
        # If the pixel is pure black (0,0,0), alpha will be 0.
        # If it's pure color, it will be somewhat opaque.
        # Let's use max(r,g,b) as the alpha channel, but scale it so bright colors are fully opaque.
        brightness = max(r, g, b)
        
        # If it's very dark, make it completely transparent
        if brightness < 20:
            new_data.append((r, g, b, 0))
        else:
            # We want to map brightness 20-255 to alpha 0-255
            # To avoid messing up colors, we can just use the color values and an alpha channel.
            # An easy trick is to use screen blending or just set alpha = brightness.
            alpha = int(min(255, (brightness - 20) * 1.5))
            new_data.append((r, g, b, alpha))

    img.putdata(new_data)
    img.save(output_path, "PNG")
    print(f"Saved to {output_path}")

remove_black_background(
    r"C:\Users\tinek\.gemini\antigravity-ide\brain\82f6d1bf-44bd-4ecd-9a50-c1055b079ea4\esports_logo_g_1779736462139.png",
    r"C:\Users\tinek\.gemini\antigravity\scratch\gameplus-v2\app\static\img\gameplus_logo.png"
)
