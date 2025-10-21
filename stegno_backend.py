from PIL import Image
import numpy as np
import cv2
import os

# Global paths
d_path = ""
s_path = ""
dec_path = ""

# Convert image to PNG format
def img_ConvToPNG(source_path, dest_folder, filename):
    global d_path, s_path
    s_path = source_path
    d_path = os.path.join(dest_folder, filename + ".png")
    im = Image.open(s_path)
    im.save(d_path)
    return d_path

# Get image details
def img_details(path):
    im = Image.open(path)
    w, h = im.size
    return w, h

# Get image pixel data as 1D array
def imgData(path):
    global dataSize, data_1d
    image = Image.open(path)
    image = np.array(image)
    dataSize = image.shape
    data_1d = image.ravel()

# Convert text message to binary
def message_to_binary(text):
    global binarytxt
    length = bin(len(text))[2:].zfill(10)
    binarytxt = bin(int.from_bytes(text.encode(), 'big'))[2:]
    binarytxt = length + binarytxt
    binarytxt = [int(x) for x in binarytxt]
    return binarytxt

# Convert to even value
def evenConvt(value):
    return max(0, min(254, value + 1))

# Convert to odd value
def oddConvt(value):
    return max(0, min(255, value + 1))

# Encode binary message in image pixels
def encode_message():
    for i in range(len(binarytxt)):
        val = data_1d[i] % 2
        if binarytxt[i] == 1:
            if val == 0:
                data_1d[i] = oddConvt(data_1d[i])
        else:
            if val == 1:
                data_1d[i] = evenConvt(data_1d[i])
    global img_3d
    img_3d = data_1d.reshape(dataSize)

# Save encoded image
def save_image(path):
    sa = cv2.cvtColor(img_3d, cv2.COLOR_BGR2RGB)
    cv2.imwrite(path, sa)

# Decode hidden message from image
def decode_message(path):
    image = Image.open(path)
    image = np.array(image)
    data_1d = image.ravel()
    length = ''.join(str(data_1d[i] % 2) for i in range(10))
    length = int(length, 2)
    strData = ''.join(str(data_1d[i] % 2) for i in range(10, 10 + length * 8 + 1))
    n = int(strData, 2)
    asciiData = n.to_bytes((n.bit_length() + 7) // 8, 'big').decode()
    return asciiData
