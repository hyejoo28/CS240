# CS 240

## The repository
This repository is for 'CS 240' in SDSU. Every assignment is in here.

## Assignment 1
1. ASCII-to-decimal converter
2. Number-base converter (binary / decimal / octal / hexadecimal, with 8-bit two's-complement support for negative numbers)
3. Image pixel reader (reads an image and writes its pixel values to a text file)
4. Image pixel writer (reads pixel values from a text file and reconstructs an image)

### Files
| File | Description |
|---|---|
| `CS240_1_1.py` | ASCII-to-decimal converter |
| `CS240_1_2.py` | Number-base converter |
| `CS240_1_3.py` | Reads `smiley.png` and writes pixel values to `CS240_1_3.txt` |
| `CS240_1_4.py` | Reads `CS240_1_3.txt` and writes `CS240_1_4_output.png` |
| `smiley.png` | Input image used by program 3 |
| `CS240_1_4_output.png` | Output image produced by program 4 |


### How to Run

#### 1. ASCII-to-decimal converter
```
python CS240_1_1.py
```
Enter a single character when prompted. The program prints its ASCII decimal value.
Tested boundary cases: empty input, multiple characters (only the first character is used).

#### 2. Number-base converter
```
python CS240_1_2.py
```
You will be prompted to:
1. Select the base of your input number (1=Binary, 2=Decimal, 3=Octal, 4=Hexadecimal)
2. Enter the number in that base
3. Select the base to convert to

Negative numbers are supported and are shown using 8-bit two's-complement representation when the target base is binary, octal, or hexadecimal. Valid range: -128 to 255.
Tested boundary cases: 0, 255 (largest unsigned value), -1 (two's-complement).

#### 3. Image pixel reader
```
python CS240_1_3.py
```
Reads `smiley.png` from the same folder and writes each pixel's RGB value to `CS240_1_3.txt`.

#### 4. Image pixel writer
```
python CS240_1_4.py
```
Reads `CS240_1_3.txt` and reconstructs the image as `CS240_1_4_output.png`.

## Sources and Collaboration
This 'README' is written by Hyejoo Lee, with supporting 'Claude.ai'.
