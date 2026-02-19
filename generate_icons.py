from PIL import Image, ImageDraw, ImageFont
import os

def create_icon():
    # Create a 256x256 image with a nice blue gradient-like background
    size = (256, 256)
    image = Image.new('RGBA', size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(image)
    
    # Draw a rounded rectangle for the icon base (matches the blue in user image)
    margin = 10
    blue_color = (0, 102, 204, 255) # A vibrant blue
    draw.rounded_rectangle([margin, margin, size[0]-margin, size[1]-margin], 
                           radius=50, fill=blue_color)
    
    # Draw a white checkmark
    # Coordinates for a checkmark: (start), (inflection), (end)
    checkmark_points = [
        (size[0] * 0.25, size[1] * 0.5),
        (size[0] * 0.45, size[1] * 0.7),
        (size[0] * 0.75, size[1] * 0.3)
    ]
    draw.line(checkmark_points, fill=(255, 255, 255, 255), width=25, joint='curve')

    # Save as PNG
    image.save('icon.png')
    
    # Save as ICO for Windows
    image.save('icon.ico', format='ICO', sizes=[(256, 256), (128, 128), (64, 64), (32, 32)])
    print("Icons generated: icon.png and icon.ico")

if __name__ == "__main__":
    create_icon()
