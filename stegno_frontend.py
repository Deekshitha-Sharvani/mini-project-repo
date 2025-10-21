from tkinter import *
import os

from steg_backend import (
    img_ConvToPNG, img_details, imgData,
    message_to_binary, encode_message, save_image,
    decode_message
)

def run_encoding():
    img_ConvToPNG(l.get(), m.get(), c.get())
    img_details(d_path)
    imgData(d_path)
    message_to_binary(inputtxt.get("1.0", END))
    encode_message()
    save_image(d_path)

def run_decoding():
    message = decode_message(ds.get())
    display_message(message)

def encWin():
    root = Toplevel(parent)
    root.geometry("600x500")

    global l, m, c, inputtxt
    l = StringVar()
    m = StringVar()
    c = StringVar()

    Entry(root, textvariable=l).pack()  # Source image path
    Entry(root, textvariable=m).pack()  # Destination folder
    Entry(root, textvariable=c).pack()  # File name

    inputtxt = Text(root, height=10, width=50)
    inputtxt.pack()

    Button(root, text="Run", command=run_encoding).pack()
    root.mainloop()

def decWin():
    root = Toplevel(parent)
    root.geometry("600x300")

    global ds
    ds = StringVar()
    Entry(root, textvariable=ds).pack()
    Button(root, text="Decode", command=run_decoding).pack()

def display_message(msg):
    msg_win = Toplevel(parent)
    msg_win.geometry("400x200")
    Label(msg_win, text="Decoded Message:", font=('Arial', 14)).pack()
    Label(msg_win, text=msg, font=('Arial', 12), fg='blue').pack()

parent = Tk()
parent.geometry("300x300")
parent.title("STEGANOGRAPHY")

Button(parent, text="Encode", command=encWin).pack()
Button(parent, text="Decode", command=decWin).pack()

parent.mainloop()
