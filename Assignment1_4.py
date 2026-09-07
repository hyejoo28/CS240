### Write a program that consumes pixel values and creates an image.
from PIL import Image

# Fuction definition
def parse_pixel(pixel_str):
    pixel_str = pixel_str.strip("()")
    parts = pixel_str.split(",")
    r, g, b = int(parts[0]), int(parts[1]), int(parts[2])
    return (r,g,b)

# open file, throw the error
try:
    with open("CS240_1_3.txt", "r") as file:
        lines = file.readlines()
except FileNotFoundError:
    print ("Failure to find CS240_1_3.txt")
    raise

# Get height and width
h, w = len(lines), lines[0].count(" ")

# Make a new image
image = Image.new("RGB", (w, h))

# Set a color for each pixel
for y, line in enumerate(lines):
    pixel_strings = line.split()
    for x, pixel_str in enumerate(pixel_strings):
        rgb = parse_pixel(pixel_str)
        image.putpixel((x,y), rgb)

# Save the Image
image.save("CS240_1_4_output.png")