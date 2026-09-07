# Write a program that reads an image and prints its pixel values.
from PIL import Image

try:
	image = Image.open("./smiley.png").convert("RGBA")
except FileNotFoundError: # if error occur, do this
	print("Failure to find smiley.png")
	raise

with open("CS240_1_3.txt", "w") as file: #close the file automatically after this block
	for y in range (image.height):
		for x in range (image.width):
			r, g, b, a = image.getpixel((x,y)) 
			pixel = f"({r},{g},{b})"
			file.write(pixel)
			file.write(" ")
		file.write("\n")
