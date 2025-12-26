#!/usr/bin/env python3
import os

# Create icons directory if it doesn't exist
os.makedirs('static/icons', exist_ok=True)

# Create simple text files as placeholder icons
icon_sizes = [72, 96, 128, 144, 152, 192, 384, 512]

print("Creating placeholder icons...")

for size in icon_sizes:
    # Create a simple HTML file that can act as an icon
    icon_content = f"""<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}">
<rect width="100%" height="100%" fill="#667eea"/>
<text x="50%" y="50%" text-anchor="middle" dy=".3em" fill="white" font-size="{size//3}">📝</text>
</svg>"""
    
    with open(f'static/icons/icon-{size}x{size}.svg', 'w') as f:
        f.write(icon_content)
    
    # Also create a simple text file that can be renamed to .png if needed
    with open(f'static/icons/icon-{size}x{size}.txt', 'w') as f:
        f.write(f"Placeholder icon {size}x{size}\nRename to .png and add a real image")
    
    print(f"Created icon-{size}x{size}.svg")

print("\nAll icons created!")
print("Note: These are SVG placeholders. For production, use real PNG icons.")
print("You can download free icons from: https://www.flaticon.com/")
