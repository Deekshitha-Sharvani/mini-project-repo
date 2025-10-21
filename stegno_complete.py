from tkinter import *
from tkinter import ttk, filedialog, messagebox
from PIL import Image 
import numpy as np
import cv2  
import os

# Color scheme
COLORS = {
    'bg_primary': '#1a1a2e',      # Dark blue-purple
    'bg_secondary': '#16213e',     # Darker blue
    'bg_accent': '#0f3460',        # Medium blue
    'text_primary': '#ffffff',     # White
    'text_secondary': '#e94560',   # Red accent
    'button_primary': '#e94560',   # Red
    'button_secondary': '#0f3460', # Blue
    'button_success': '#27ae60',   # Green
    'button_warning': '#f39c12',   # Orange
    'entry_bg': '#2c3e50',         # Dark gray-blue
    'entry_fg': '#ecf0f1'          # Light gray
}

d_path=""
s_path=""
dec_path=""

def selection():
    p = int(q.get())
    if p==1:
        print(" you have selected Image")
    elif p==2:
        print(" you have selected video")
        print(" Feature not currently available")
    else:
        print("Invalid Input, run again ")

def img_ConvToPNG():
    global s_path, d_path
    s_path = str(l.get())
    d_path = os.path.join(str(m.get()), str(c.get()) + ".png")
    print(s_path)
    print(d_path)
    im = Image.open(s_path)
    im.save(d_path)

def img_details():
    print(d_path)
    im=Image.open(d_path)
    print((im.size))
    w,h=im.size
    print('width: ', w)
    print('height: ',h)

def imgData():
    a=d_path
    global dataSize, data_1d
    image= Image.open(a)
    image=np.array(image)
    dataSize = image.shape
    data_1d =image.ravel()

def message():
    inp = inputtxt.get("1.0", END)
    mytext=inp
    global binarytxt
    length=str(bin(len(mytext)))
    length=length[2:].zfill(10)
    binarytxt=str(bin(int.from_bytes(mytext.encode(),'big')))
    binarytxt= length + binarytxt[2:]
    binarytxt=[int(x) for x in list(binarytxt)]
    print(binarytxt)

def evenConvt(value):
    value= value+1
    return max(0, min(254, value))

def oddConvt(value):
    value=value+1
    return max(0, min(225,value))

def encode():
    for i in range(len(binarytxt)):
        val=data_1d[i]%2
        if binarytxt[i]==1:
            if val==1:
                pass
            else:
                data_1d[i]= oddConvt(data_1d[i])
        else:
            if val==0:
                pass
            else:
                data_1d[i]= evenConvt(data_1d[i])
    global img_3d
    img_3d=data_1d.reshape(dataSize)

def decode():
    global dec_path
    dec_path = str(ds.get())
    print("Decoding from:", dec_path)
    try:
        image = Image.open(dec_path)
        image = np.array(image)
        data_1d = image.ravel()
        strData = ""
        length = ""
        for i in range(10):
            val = data_1d[i] % 2
            length += str(val)
        length = '0b' + length
        length = int(length, 2)
        length_1 = length * 8 + 9
        for i in range(10, length_1):
            val = data_1d[i] % 2
            strData += str(val)
        strData = '0b' + strData
        n = int(strData, 2)
        global asciiData
        asciiData = n.to_bytes((n.bit_length() + 7) // 8, 'big').decode()
        print("Decoded message:", asciiData)
        global Decoded_message
        Decoded_message = str(asciiData)
        head_tail = os.path.split(dec_path)
        nice = head_tail[0] + "/DecMessage.txt"
        f11 = open(nice, "w")
        f11.write(str(asciiData))
        f11.close()
        messagebox.showinfo("Success", "Message decoded successfully!")
    except FileNotFoundError:
        messagebox.showerror("Error", f"File not found: {dec_path}")
    except Exception as e:
        messagebox.showerror("Error", f"Decoding failed: {str(e)}")

def save():
    sa = cv2.cvtColor(img_3d, cv2.COLOR_BGR2RGB)
    cv2.imwrite(d_path, sa)

def browse_source():
    filename = filedialog.askopenfilename(
        title="Select Source Image",
        filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.tiff"), ("All files", "*.*")]
    )
    if filename:
        l.set(filename)

def browse_destination():
    folder = filedialog.askdirectory(title="Select Destination Folder")
    if folder:
        m.set(folder)

def browse_decode():
    filename = filedialog.askopenfilename(
        title="Select Steganographic Image",
        filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.tiff"), ("All files", "*.*")]
    )
    if filename:
        ds.set(filename)

def p1():
    try:
        if not l.get() or not m.get() or not c.get():
            messagebox.showerror("Error", "Please fill in all required fields!")
            return
        
        message_text = inputtxt.get("1.0", END).strip()
        if not message_text:
            messagebox.showerror("Error", "Please enter a message to encode!")
            return
            
        selection()
        img_ConvToPNG()
        img_details()
        imgData()
        message()
        encode()
        save()
        messagebox.showinfo("Success", "Message encoded successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"Encoding failed: {str(e)}")

def p2():
    try:
        if not ds.get():
            messagebox.showerror("Error", "Please select an image to decode!")
            return
        decode()
        decMessage()
    except Exception as e:
        messagebox.showerror("Error", f"Decoding failed: {str(e)}")

def encWin():
    root = Toplevel(parent)
    root.grab_set()
    root.geometry("700x600")
    root.title("🔒 Encode Message")
    root.configure(bg=COLORS['bg_primary'])
    
    # Header
    header_frame = Frame(root, bg=COLORS['bg_secondary'], height=80)
    header_frame.pack(fill=X, padx=10, pady=10)
    header_frame.pack_propagate(False)
    
    title_label = Label(header_frame, text="🔒 ENCODE SECRET MESSAGE", 
                       font=("Arial", 18, "bold"), 
                       fg=COLORS['text_primary'], bg=COLORS['bg_secondary'])
    title_label.pack(pady=20)
    
    # Main content frame
    main_frame = Frame(root, bg=COLORS['bg_primary'])
    main_frame.pack(fill=BOTH, expand=True, padx=20, pady=10)
    
    global q, l, si_path, di_path, c, m, inputtxt
    
    # File format selection
    format_frame = LabelFrame(main_frame, text="📁 File Format", 
                             font=("Arial", 12, "bold"),
                             fg=COLORS['text_primary'], bg=COLORS['bg_primary'],
                             bd=2, relief="groove")
    format_frame.pack(fill=X, pady=10)
    
    q = IntVar(value=1)
    radio_frame = Frame(format_frame, bg=COLORS['bg_primary'])
    radio_frame.pack(pady=10)
    
    Radiobutton(radio_frame, text="📷 Image", variable=q, value=1, 
               font=("Arial", 11), fg=COLORS['text_primary'], 
               bg=COLORS['bg_primary'], selectcolor=COLORS['bg_accent'],
               activebackground=COLORS['bg_accent']).pack(side=LEFT, padx=20)
    
    Radiobutton(radio_frame, text="🎥 Video (Coming Soon)", variable=q, value=2, 
               font=("Arial", 11), fg=COLORS['text_secondary'], 
               bg=COLORS['bg_primary'], selectcolor=COLORS['bg_accent'],
               activebackground=COLORS['bg_accent'], state=DISABLED).pack(side=LEFT, padx=20)
    
    # Source file selection
    source_frame = LabelFrame(main_frame, text="📂 Source Image", 
                             font=("Arial", 12, "bold"),
                             fg=COLORS['text_primary'], bg=COLORS['bg_primary'],
                             bd=2, relief="groove")
    source_frame.pack(fill=X, pady=10)
    
    l = StringVar()
    source_entry_frame = Frame(source_frame, bg=COLORS['bg_primary'])
    source_entry_frame.pack(fill=X, padx=10, pady=10)
    
    Entry(source_entry_frame, textvariable=l, font=("Arial", 10),
          bg=COLORS['entry_bg'], fg=COLORS['entry_fg'], 
          insertbackground=COLORS['text_primary']).pack(side=LEFT, fill=X, expand=True)
    
    Button(source_entry_frame, text="📁 Browse", command=browse_source,
           bg=COLORS['button_secondary'], fg=COLORS['text_primary'],
           font=("Arial", 10, "bold"), relief="flat", bd=0,
           activebackground=COLORS['bg_accent']).pack(side=RIGHT, padx=(10,0))
    
    # Destination folder
    dest_frame = LabelFrame(main_frame, text="📁 Destination Folder", 
                           font=("Arial", 12, "bold"),
                           fg=COLORS['text_primary'], bg=COLORS['bg_primary'],
                           bd=2, relief="groove")
    dest_frame.pack(fill=X, pady=10)
    
    m = StringVar()
    dest_entry_frame = Frame(dest_frame, bg=COLORS['bg_primary'])
    dest_entry_frame.pack(fill=X, padx=10, pady=10)
    
    Entry(dest_entry_frame, textvariable=m, font=("Arial", 10),
          bg=COLORS['entry_bg'], fg=COLORS['entry_fg'],
          insertbackground=COLORS['text_primary']).pack(side=LEFT, fill=X, expand=True)
    
    Button(dest_entry_frame, text="📁 Browse", command=browse_destination,
           bg=COLORS['button_secondary'], fg=COLORS['text_primary'],
           font=("Arial", 10, "bold"), relief="flat", bd=0,
           activebackground=COLORS['bg_accent']).pack(side=RIGHT, padx=(10,0))
    
    # Output filename
    filename_frame = LabelFrame(main_frame, text="📝 Output Filename", 
                               font=("Arial", 12, "bold"),
                               fg=COLORS['text_primary'], bg=COLORS['bg_primary'],
                               bd=2, relief="groove")
    filename_frame.pack(fill=X, pady=10)
    
    c = StringVar()
    Entry(filename_frame, textvariable=c, font=("Arial", 10),
          bg=COLORS['entry_bg'], fg=COLORS['entry_fg'],
          insertbackground=COLORS['text_primary']).pack(fill=X, padx=10, pady=10)
    
    # Message input
    message_frame = LabelFrame(main_frame, text="💬 Secret Message", 
                              font=("Arial", 12, "bold"),
                              fg=COLORS['text_primary'], bg=COLORS['bg_primary'],
                              bd=2, relief="groove")
    message_frame.pack(fill=BOTH, expand=True, pady=10)
    
    inputtxt = Text(message_frame, height=8, font=("Arial", 10),
                   bg=COLORS['entry_bg'], fg=COLORS['entry_fg'],
                   insertbackground=COLORS['text_primary'],
                   selectbackground=COLORS['bg_accent'])
    inputtxt.pack(fill=BOTH, expand=True, padx=10, pady=10)
    
    # Action button
    button_frame = Frame(root, bg=COLORS['bg_primary'])
    button_frame.pack(fill=X, padx=20, pady=10)
    
    Button(button_frame, text="🚀 ENCODE MESSAGE", command=p1,
           bg=COLORS['button_success'], fg=COLORS['text_primary'],
           font=("Arial", 14, "bold"), relief="flat", bd=0,
           activebackground='#2ecc71', pady=10).pack(side=RIGHT)

def decWin():
    root2 = Toplevel(parent)
    root2.grab_set()
    root2.geometry("600x400")
    root2.title("🔓 Decode Message")
    root2.configure(bg=COLORS['bg_primary'])
    
    # Header
    header_frame = Frame(root2, bg=COLORS['bg_secondary'], height=80)
    header_frame.pack(fill=X, padx=10, pady=10)
    header_frame.pack_propagate(False)
    
    title_label = Label(header_frame, text="🔓 DECODE HIDDEN MESSAGE", 
                       font=("Arial", 18, "bold"), 
                       fg=COLORS['text_primary'], bg=COLORS['bg_secondary'])
    title_label.pack(pady=20)
    
    # Main content
    main_frame = Frame(root2, bg=COLORS['bg_primary'])
    main_frame.pack(fill=BOTH, expand=True, padx=20, pady=10)
    
    global ds
    
    # File selection
    file_frame = LabelFrame(main_frame, text="🖼️ Steganographic Image", 
                           font=("Arial", 12, "bold"),
                           fg=COLORS['text_primary'], bg=COLORS['bg_primary'],
                           bd=2, relief="groove")
    file_frame.pack(fill=X, pady=20)
    
    ds = StringVar()
    file_entry_frame = Frame(file_frame, bg=COLORS['bg_primary'])
    file_entry_frame.pack(fill=X, padx=10, pady=15)
    
    Entry(file_entry_frame, textvariable=ds, font=("Arial", 11),
          bg=COLORS['entry_bg'], fg=COLORS['entry_fg'],
          insertbackground=COLORS['text_primary']).pack(side=LEFT, fill=X, expand=True)
    
    Button(file_entry_frame, text="📁 Browse", command=browse_decode,
           bg=COLORS['button_secondary'], fg=COLORS['text_primary'],
           font=("Arial", 10, "bold"), relief="flat", bd=0,
           activebackground=COLORS['bg_accent']).pack(side=RIGHT, padx=(10,0))
    
    # Info label
    info_frame = Frame(main_frame, bg=COLORS['bg_primary'])
    info_frame.pack(fill=X, pady=20)
    
    info_label = Label(info_frame, 
                      text="ℹ️ The decoded message will be displayed in a new window\nand automatically saved as 'DecMessage.txt'",
                      font=("Arial", 10), fg=COLORS['text_secondary'], 
                      bg=COLORS['bg_primary'], justify=CENTER)
    info_label.pack()
    
    # Action button
    button_frame = Frame(root2, bg=COLORS['bg_primary'])
    button_frame.pack(fill=X, padx=20, pady=20)
    
    Button(button_frame, text="🔍 DECODE MESSAGE", command=p2,
           bg=COLORS['button_primary'], fg=COLORS['text_primary'],
           font=("Arial", 14, "bold"), relief="flat", bd=0,
           activebackground='#c0392b', pady=10).pack(side=RIGHT)

Decoded_message = ""

def decMessage():
    root3 = Toplevel(parent)
    root3.grab_set()
    root3.geometry("600x500")
    root3.title("📄 Decoded Message")
    root3.configure(bg=COLORS['bg_primary'])
    
    # Header
    header_frame = Frame(root3, bg=COLORS['bg_secondary'], height=80)
    header_frame.pack(fill=X, padx=10, pady=10)
    header_frame.pack_propagate(False)
    
    title_label = Label(header_frame, text="📄 DECODED MESSAGE", 
                       font=("Arial", 18, "bold"), 
                       fg=COLORS['text_primary'], bg=COLORS['bg_secondary'])
    title_label.pack(pady=20)
    
    # Message display
    main_frame = Frame(root3, bg=COLORS['bg_primary'])
    main_frame.pack(fill=BOTH, expand=True, padx=20, pady=10)
    
    message_frame = LabelFrame(main_frame, text="💬 Hidden Message Content", 
                              font=("Arial", 12, "bold"),
                              fg=COLORS['text_primary'], bg=COLORS['bg_primary'],
                              bd=2, relief="groove")
    message_frame.pack(fill=BOTH, expand=True, pady=10)
    
    # Text widget with scrollbar
    text_frame = Frame(message_frame, bg=COLORS['bg_primary'])
    text_frame.pack(fill=BOTH, expand=True, padx=10, pady=10)
    
    text_widget = Text(text_frame, font=("Arial", 11), wrap=WORD,
                      bg=COLORS['entry_bg'], fg=COLORS['entry_fg'],
                      selectbackground=COLORS['bg_accent'])
    scrollbar = Scrollbar(text_frame, orient=VERTICAL, command=text_widget.yview)
    text_widget.configure(yscrollcommand=scrollbar.set)
    
    text_widget.pack(side=LEFT, fill=BOTH, expand=True)
    scrollbar.pack(side=RIGHT, fill=Y)
    
    text_widget.insert(END, Decoded_message)
    text_widget.config(state=DISABLED)
    
    # Copy button
    button_frame = Frame(root3, bg=COLORS['bg_primary'])
    button_frame.pack(fill=X, padx=20, pady=10)
    
    def copy_to_clipboard():
        root3.clipboard_clear()
        root3.clipboard_append(Decoded_message)
        messagebox.showinfo("Success", "Message copied to clipboard!")
    
    Button(button_frame, text="📋 Copy to Clipboard", command=copy_to_clipboard,
           bg=COLORS['button_warning'], fg=COLORS['text_primary'],
           font=("Arial", 12, "bold"), relief="flat", bd=0,
           activebackground='#e67e22').pack(side=RIGHT)

# Main window
parent = Tk()
parent.geometry("400x500")
parent.title("🔐 STEGANOGRAPHY TOOL")
parent.configure(bg=COLORS['bg_primary'])

# Header
header_frame = Frame(parent, bg=COLORS['bg_secondary'], height=120)
header_frame.pack(fill=X, padx=15, pady=15)
header_frame.pack_propagate(False)

title_label = Label(header_frame, text="🔐 STEGANOGRAPHY", 
                   font=("Arial", 24, "bold"), 
                   fg=COLORS['text_primary'], bg=COLORS['bg_secondary'])
title_label.pack(pady=15)

subtitle_label = Label(header_frame, text="Hide & Reveal Secret Messages", 
                      font=("Arial", 12), 
                      fg=COLORS['text_secondary'], bg=COLORS['bg_secondary'])
subtitle_label.pack()

# Main buttons frame
buttons_frame = Frame(parent, bg=COLORS['bg_primary'])
buttons_frame.pack(expand=True, fill=BOTH, padx=30, pady=30)

# Encode button
enc_button = Button(buttons_frame, text="🔒 ENCODE MESSAGE", 
                   command=encWin, font=("Arial", 14, "bold"),
                   bg=COLORS['button_success'], fg=COLORS['text_primary'],
                   relief="flat", bd=0, pady=15,
                   activebackground='#2ecc71')
enc_button.pack(fill=X, pady=15)

# Decode button
dec_button = Button(buttons_frame, text="🔓 DECODE MESSAGE", 
                   command=decWin, font=("Arial", 14, "bold"),
                   bg=COLORS['button_primary'], fg=COLORS['text_primary'],
                   relief="flat", bd=0, pady=15,
                   activebackground='#c0392b')
dec_button.pack(fill=X, pady=15)

# Footer
footer_frame = Frame(parent, bg=COLORS['bg_primary'], height=60)
footer_frame.pack(fill=X, side=BOTTOM)
footer_frame.pack_propagate(False)

footer_label = Label(footer_frame, text="🛡️ Secure • 🔒 Private • 🚀 Fast", 
                    font=("Arial", 10), 
                    fg=COLORS['text_secondary'], bg=COLORS['bg_primary'])
footer_label.pack(pady=20)

parent.mainloop()