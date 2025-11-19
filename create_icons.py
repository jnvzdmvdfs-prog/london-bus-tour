#!/usr/bin/env python3
"""
Generate PWA icons for London Bus Tour
"""

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:
    print("Pillow not installed. Installing now...")
    import subprocess
    subprocess.check_call(['pip', 'install', 'Pillow'])
    from PIL import Image, ImageDraw, ImageFont

import os

# TfL Red color
TFL_RED = (220, 36, 31)
WHITE = (255, 255, 255)

def create_icon(size, output_path):
    """Create a simple bus icon"""
    # Create image with TfL red background
    img = Image.new('RGB', (size, size), TFL_RED)
    draw = ImageDraw.Draw(img)

    # Calculate dimensions
    margin = size // 10
    bus_width = size - (2 * margin)
    bus_height = int(bus_width * 0.7)
    bus_x = margin
    bus_y = (size - bus_height) // 2

    # Draw bus body (white rectangle)
    draw.rectangle(
        [bus_x, bus_y, bus_x + bus_width, bus_y + bus_height],
        fill=WHITE,
        outline=WHITE
    )

    # Draw windows (red rectangles to show through)
    window_margin = size // 20
    window_width = (bus_width - 3 * window_margin) // 2
    window_height = bus_height // 3
    window_y = bus_y + window_margin

    # Left window
    draw.rectangle(
        [bus_x + window_margin, window_y,
         bus_x + window_margin + window_width, window_y + window_height],
        fill=TFL_RED
    )

    # Right window
    draw.rectangle(
        [bus_x + 2 * window_margin + window_width, window_y,
         bus_x + 2 * window_margin + 2 * window_width, window_y + window_height],
        fill=TFL_RED
    )

    # Draw wheels (white circles)
    wheel_radius = size // 15
    wheel_y = bus_y + bus_height - wheel_radius // 2
    wheel1_x = bus_x + bus_width // 4
    wheel2_x = bus_x + 3 * bus_width // 4

    draw.ellipse(
        [wheel1_x - wheel_radius, wheel_y - wheel_radius,
         wheel1_x + wheel_radius, wheel_y + wheel_radius],
        fill=WHITE
    )
    draw.ellipse(
        [wheel2_x - wheel_radius, wheel_y - wheel_radius,
         wheel2_x + wheel_radius, wheel_y + wheel_radius],
        fill=WHITE
    )

    # Add emoji-style bus if size is large enough
    if size >= 512:
        try:
            # Try to use a system font for the emoji
            font_size = size // 3
            # Try to load a font that supports emojis
            try:
                font = ImageFont.truetype("/System/Library/Fonts/Apple Color Emoji.ttc", font_size)
            except:
                try:
                    font = ImageFont.truetype("/usr/share/fonts/truetype/noto/NotoColorEmoji.ttf", font_size)
                except:
                    font = None

            if font:
                emoji = "🚌"
                # Get text bounding box
                bbox = draw.textbbox((0, 0), emoji, font=font)
                text_width = bbox[2] - bbox[0]
                text_height = bbox[3] - bbox[1]
                text_x = (size - text_width) // 2
                text_y = (size - text_height) // 2
                draw.text((text_x, text_y), emoji, font=font, fill=WHITE)
        except Exception as e:
            print(f"Could not add emoji: {e}")

    # Save image
    img.save(output_path, 'PNG')
    print(f"Created {output_path}")

def main():
    # Get the frontend directory
    script_dir = os.path.dirname(os.path.abspath(__file__))
    frontend_dir = os.path.join(script_dir, 'frontend')

    # Create icons
    create_icon(192, os.path.join(frontend_dir, 'icon-192.png'))
    create_icon(512, os.path.join(frontend_dir, 'icon-512.png'))

    print("\n✅ Icons created successfully!")
    print("Icons are located in the frontend/ directory")

if __name__ == '__main__':
    main()
