import tkinter as tk
from tkinter import *
from tkinter import filedialog, messagebox, ttk
from PIL import Image 
import numpy as np
import cv2  
import os
import threading

class SteganographyApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Enhanced Steganography Application")
        self.root.geometry("400x300")
        self.root.configure(bg='#f0f0f0')
        
        # Global variables
        self.source_path = ""
        self.dest_path = ""
        self.decode_path = ""
        self.binary_message = []
        self.data_1d = None
        self.data_size = None
        self.decoded_message = ""
        self.file_type = IntVar(value=1)
        self.filename_var = StringVar()
        
        self.setup_main_window()
    
    def setup_main_window(self):
        """Setup the main window with encode/decode buttons"""
        title_label = Label(self.root, text="STEGANOGRAPHY TOOL", 
                           font=('Arial', 16, 'bold'), bg='#f0f0f0')
        title_label.pack(pady=20)
        
        subtitle_label = Label(self.root, text="Hide messages in images and videos", 
                              font=('Arial', 10), bg='#f0f0f0', fg='gray')
        subtitle_label.pack(pady=5)
        
        button_frame = Frame(self.root, bg='#f0f0f0')
        button_frame.pack(pady=40)
        
        encode_button = Button(button_frame, text="Encode Message", 
                              width=15, height=2, bg='#4CAF50', fg='white',
                              font=('Arial', 12, 'bold'), command=self.open_encode_window)
        encode_button.pack(pady=10)
        
        decode_button = Button(button_frame, text="Decode Message", 
                              width=15, height=2, bg='#2196F3', fg='white',
                              font=('Arial', 12, 'bold'), command=self.open_decode_window)
        decode_button.pack(pady=10)
    
    def open_encode_window(self):
        """Open the encoding window"""
        encode_win = Toplevel(self.root)
        encode_win.title("Encode Message")
        encode_win.geometry("700x650")
        encode_win.grab_set()
        encode_win.configure(bg='#f0f0f0')
        
        # File type selection
        type_frame = LabelFrame(encode_win, text="Select File Type", 
                               font=('Arial', 12, 'bold'), bg='#f0f0f0')
        type_frame.pack(pady=10, padx=20, fill='x')
        
        self.file_type = IntVar(value=1)
        Radiobutton(type_frame, text="Image", variable=self.file_type, value=1,
                   bg='#f0f0f0', font=('Arial', 10)).pack(side=LEFT, padx=20)
        Radiobutton(type_frame, text="Video", variable=self.file_type, value=2,
                   bg='#f0f0f0', font=('Arial', 10)).pack(side=LEFT, padx=20)
        
        # Source file selection
        source_frame = LabelFrame(encode_win, text="Source File", 
                                 font=('Arial', 12, 'bold'), bg='#f0f0f0')
        source_frame.pack(pady=10, padx=20, fill='x')
        
        self.source_label = Label(source_frame, text="No file selected", 
                                 bg='#f0f0f0', fg='gray')
        self.source_label.pack(pady=5)
        
        Button(source_frame, text="Browse Source File", command=self.browse_source_file,
               bg='#2196F3', fg='white', font=('Arial', 10)).pack(pady=5)
        
        # Destination folder selection
        dest_frame = LabelFrame(encode_win, text="Destination Folder", 
                               font=('Arial', 12, 'bold'), bg='#f0f0f0')
        dest_frame.pack(pady=10, padx=20, fill='x')
        
        self.dest_label = Label(dest_frame, text="No folder selected", 
                               bg='#f0f0f0', fg='gray')
        self.dest_label.pack(pady=5)
        
        Button(dest_frame, text="Browse Destination Folder", command=self.browse_dest_folder,
               bg='#2196F3', fg='white', font=('Arial', 10)).pack(pady=5)
        
        # Output filename
        name_frame = LabelFrame(encode_win, text="Output Filename (without extension)", 
                               font=('Arial', 12, 'bold'), bg='#f0f0f0')
        name_frame.pack(pady=10, padx=20, fill='x')
        
        self.filename_var = StringVar()
        Entry(name_frame, textvariable=self.filename_var, width=50, 
              font=('Arial', 10)).pack(pady=5)
        
        # Message input
        message_frame = LabelFrame(encode_win, text="Secret Message", 
                                  font=('Arial', 12, 'bold'), bg='#f0f0f0')
        message_frame.pack(pady=10, padx=20, fill='both', expand=True)
        
        self.message_text = Text(message_frame, height=8, width=50, 
                                font=('Arial', 10), wrap=WORD)
        self.message_text.pack(pady=5, fill='both', expand=True)
        
        # Progress bar
        self.encode_progress = ttk.Progressbar(encode_win, mode='indeterminate')
        self.encode_progress.pack(pady=10, padx=20, fill='x')
        
        # Encode button
        Button(encode_win, text="Encode Message", command=self.start_encoding,
               bg='#4CAF50', fg='white', font=('Arial', 12, 'bold'),
               width=20, height=2).pack(pady=20)
    
    def open_decode_window(self):
        """Open the decoding window"""
        decode_win = Toplevel(self.root)
        decode_win.title("Decode Message")
        decode_win.geometry("600x500")
        decode_win.grab_set()
        decode_win.configure(bg='#f0f0f0')
        
        # Source file selection
        source_frame = LabelFrame(decode_win, text="Select File to Decode", 
                                 font=('Arial', 12, 'bold'), bg='#f0f0f0')
        source_frame.pack(pady=20, padx=20, fill='x')
        
        self.decode_label = Label(source_frame, text="No file selected", 
                                 bg='#f0f0f0', fg='gray')
        self.decode_label.pack(pady=5)
        
        Button(source_frame, text="Browse File to Decode", command=self.browse_decode_file,
               bg='#2196F3', fg='white', font=('Arial', 10)).pack(pady=5)
        
        # Progress bar
        self.decode_progress = ttk.Progressbar(decode_win, mode='indeterminate')
        self.decode_progress.pack(pady=10, padx=20, fill='x')
        
        # Decode button
        Button(decode_win, text="Decode Message", command=self.start_decoding,
               bg='#FF9800', fg='white', font=('Arial', 12, 'bold'),
               width=20, height=2).pack(pady=20)
        
        # Result area
        result_frame = LabelFrame(decode_win, text="Decoded Message", 
                                 font=('Arial', 12, 'bold'), bg='#f0f0f0')
        result_frame.pack(pady=10, padx=20, fill='both', expand=True)
        
        self.result_text = Text(result_frame, height=10, width=50, 
                               font=('Arial', 10), wrap=WORD, state=DISABLED)
        scrollbar = Scrollbar(result_frame, orient="vertical", command=self.result_text.yview)
        self.result_text.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.result_text.pack(pady=5, fill='both', expand=True)
    
    def browse_source_file(self):
        """Browse for source file (image or video)"""
        if self.file_type.get() == 1:  # Image
            filetypes = [('Image files', '*.png *.jpg *.jpeg *.bmp *.tiff'),
                        ('All files', '*.*')]
        else:  # Video
            filetypes = [('Video files', '*.mp4 *.avi *.mov *.mkv *.wmv'),
                        ('All files', '*.*')]
        
        filename = filedialog.askopenfilename(title="Select source file", 
                                            filetypes=filetypes)
        if filename:
            self.source_path = filename
            self.source_label.config(text=os.path.basename(filename), fg='black')
    
    def browse_dest_folder(self):
        """Browse for destination folder"""
        folder = filedialog.askdirectory(title="Select destination folder")
        if folder:
            self.dest_path = folder
            self.dest_label.config(text=folder, fg='black')
    
    def browse_decode_file(self):
        """Browse for file to decode"""
        filetypes = [('Image files', '*.png *.jpg *.jpeg *.bmp *.tiff'),
                    ('Video files', '*.mp4 *.avi *.mov *.mkv *.wmv'),
                    ('All files', '*.*')]
        
        filename = filedialog.askopenfilename(title="Select file to decode", 
                                            filetypes=filetypes)
        if filename:
            self.decode_path = filename
            self.decode_label.config(text=os.path.basename(filename), fg='black')
    
    def text_to_binary(self, text):
        """Convert text message to binary with length header"""
        if not text.strip():
            messagebox.showerror("Error", "Please enter a message to encode")
            return None
        
        # Add length header (10 bits can represent up to 1024 characters)
        length = str(bin(len(text)))[2:].zfill(10)
        binary_text = str(bin(int.from_bytes(text.encode(), 'big')))[2:]
        full_binary = length + binary_text
        return [int(x) for x in full_binary]
    
    def validate_inputs(self):
        """Validate all required inputs"""
        if not self.source_path:
            messagebox.showerror("Error", "Please select a source file")
            return False
        
        if not self.dest_path:
            messagebox.showerror("Error", "Please select a destination folder")
            return False
        
        if not self.filename_var.get().strip():
            messagebox.showerror("Error", "Please enter an output filename")
            return False
        
        if not os.path.exists(self.source_path):
            messagebox.showerror("Error", "Source file does not exist")
            return False
        
        if not os.path.exists(self.dest_path):
            messagebox.showerror("Error", "Destination folder does not exist")
            return False
        
        return True
    
    def start_encoding(self):
        """Start the encoding process in a separate thread"""
        if not self.validate_inputs():
            return
        
        message = self.message_text.get("1.0", END).strip()
        if not message:
            messagebox.showerror("Error", "Please enter a message to encode")
            return
        
        self.encode_progress.start()
        
        # Run encoding in separate thread to prevent GUI freezing
        thread = threading.Thread(target=self.encode_message, args=(message,))
        thread.daemon = True
        thread.start()
    
    def encode_message(self, message):
        """Encode message into image or video"""
        try:
            self.binary_message = self.text_to_binary(message)
            if self.binary_message is None:
                return
            
            if self.file_type.get() == 1:  # Image
                self.encode_image()
            else:  # Video
                self.encode_video()
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", f"Encoding failed: {str(e)}"))
        finally:
            self.root.after(0, lambda: self.encode_progress.stop())
    
    def encode_image(self):
        """Encode message into image using LSB steganography"""
        # Convert image to RGB and load
        image = Image.open(self.source_path).convert('RGB')
        image_array = np.array(image)
        self.data_size = image_array.shape
        self.data_1d = image_array.ravel()
        
        # Check if image is large enough for the message
        if self.binary_message and len(self.binary_message) > len(self.data_1d):
            self.root.after(0, lambda: messagebox.showerror("Error", 
                "Image is too small for the message. Try a larger image or shorter message."))
            return
        
        # Encode message using LSB
        if self.binary_message:
            for i in range(len(self.binary_message)):
                val = self.data_1d[i] % 2
                if self.binary_message[i] == 1:
                    if val != 1:
                        self.data_1d[i] = self.make_odd(self.data_1d[i])
                else:
                    if val != 0:
                        self.data_1d[i] = self.make_even(self.data_1d[i])
        
        # Reshape back to original dimensions
        encoded_image = self.data_1d.reshape(self.data_size)
        
        # Save the encoded image
        output_path = os.path.join(self.dest_path, self.filename_var.get() + ".png")
        encoded_image_bgr = cv2.cvtColor(encoded_image, cv2.COLOR_RGB2BGR)
        cv2.imwrite(output_path, encoded_image_bgr)
        
        self.root.after(0, lambda: messagebox.showinfo("Success", 
            f"Message successfully encoded in image!\nSaved as: {output_path}"))
    
    def encode_video(self):
        """Encode message into video using LSB steganography"""
        cap = cv2.VideoCapture(self.source_path)
        
        # Get video properties
        fps = int(cap.get(cv2.CAP_PROP_FPS))
        width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
        
        # Calculate total pixels available
        pixels_per_frame = width * height * 3  # RGB channels
        total_pixels = pixels_per_frame * total_frames
        
        if self.binary_message and len(self.binary_message) > total_pixels:
            self.root.after(0, lambda: messagebox.showerror("Error", 
                "Video is too small for the message. Try a longer video or shorter message."))
            cap.release()
            return
        
        # Setup video writer
        fourcc = cv2.VideoWriter.fourcc(*'mp4v')
        output_path = os.path.join(self.dest_path, self.filename_var.get() + ".mp4")
        out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
        
        message_index = 0
        frame_count = 0
        
        while True:
            ret, frame = cap.read()
            if not ret:
                break
            
            # Encode message in current frame if there's still message to encode
            if self.binary_message and message_index < len(self.binary_message):
                frame_1d = frame.ravel()
                
                # Encode as much of the message as possible in this frame
                for i in range(len(frame_1d)):
                    if not self.binary_message or message_index >= len(self.binary_message):
                        break
                    
                    val = frame_1d[i] % 2
                    if self.binary_message[message_index] == 1:
                        if val != 1:
                            frame_1d[i] = self.make_odd(frame_1d[i])
                    else:
                        if val != 0:
                            frame_1d[i] = self.make_even(frame_1d[i])
                    
                    message_index += 1
                
                frame = frame_1d.reshape(height, width, 3)
            
            out.write(frame)
            frame_count += 1
        
        cap.release()
        out.release()
        
        self.root.after(0, lambda: messagebox.showinfo("Success", 
            f"Message successfully encoded in video!\nSaved as: {output_path}"))
    
    def make_even(self, value):
        """Convert value to even number within valid range"""
        if value % 2 == 1:
            if value == 255:
                return 254
            else:
                return value + 1
        return value
    
    def make_odd(self, value):
        """Convert value to odd number within valid range"""
        if value % 2 == 0:
            if value == 0:
                return 1
            else:
                return value - 1
        return value
    
    def start_decoding(self):
        """Start the decoding process in a separate thread"""
        if not self.decode_path:
            messagebox.showerror("Error", "Please select a file to decode")
            return
        
        if not os.path.exists(self.decode_path):
            messagebox.showerror("Error", "Selected file does not exist")
            return
        
        self.decode_progress.start()
        
        # Run decoding in separate thread
        thread = threading.Thread(target=self.decode_message)
        thread.daemon = True
        thread.start()
    
    def decode_message(self):
        """Decode message from image or video"""
        try:
            # Determine file type based on extension
            file_ext = os.path.splitext(self.decode_path)[1].lower()
            
            if file_ext in ['.png', '.jpg', '.jpeg', '.bmp', '.tiff']:
                self.decode_image()
            elif file_ext in ['.mp4', '.avi', '.mov', '.mkv', '.wmv']:
                self.decode_video()
            else:
                self.root.after(0, lambda: messagebox.showerror("Error", 
                    "Unsupported file format for decoding"))
                return
            
        except Exception as e:
            self.root.after(0, lambda: messagebox.showerror("Error", f"Decoding failed: {str(e)}"))
        finally:
            self.root.after(0, lambda: self.decode_progress.stop())
    
    def decode_image(self):
        """Decode message from image"""
        image = Image.open(self.decode_path).convert('RGB')
        image_array = np.array(image)
        data_1d = image_array.ravel()
        
        # Extract length (first 10 bits)
        length_bits = ""
        for i in range(10):
            length_bits += str(data_1d[i] % 2)
        
        message_length = int(length_bits, 2)
        
        # Validate message length
        if message_length <= 0 or message_length > 1024:
            self.root.after(0, lambda: messagebox.showerror("Error", 
                "Invalid message length detected. File may not contain encoded data."))
            return
        
        # Extract message bits
        message_bits = ""
        total_message_bits = message_length * 8
        
        for i in range(10, 10 + total_message_bits):
            if i < len(data_1d):
                message_bits += str(data_1d[i] % 2)
            else:
                break
        
        # Convert binary to text
        if len(message_bits) == total_message_bits:
            try:
                # Convert binary string to bytes, then to text
                message_bytes = bytearray()
                for i in range(0, len(message_bits), 8):
                    byte = message_bits[i:i+8]
                    if len(byte) == 8:
                        message_bytes.append(int(byte, 2))
                
                decoded_text = message_bytes.decode('utf-8')
                self.display_decoded_message(decoded_text)
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", 
                    f"Could not decode message. File may not contain encoded data.\nError: {str(e)}"))
        else:
            self.root.after(0, lambda: messagebox.showerror("Error", 
                "Incomplete message found in the image."))
    
    def decode_video(self):
        """Decode message from video"""
        cap = cv2.VideoCapture(self.decode_path)
        
        # Extract length from first 10 pixels
        ret, first_frame = cap.read()
        if not ret:
            self.root.after(0, lambda: messagebox.showerror("Error", "Could not read video file"))
            cap.release()
            return
        
        first_frame_1d = first_frame.ravel()
        
        length_bits = ""
        for i in range(10):
            length_bits += str(first_frame_1d[i] % 2)
        
        message_length = int(length_bits, 2)
        
        # Validate message length
        if message_length <= 0 or message_length > 1024:
            self.root.after(0, lambda: messagebox.showerror("Error", 
                "Invalid message length detected. File may not contain encoded data."))
            cap.release()
            return
        
        total_message_bits = message_length * 8
        total_bits_needed = total_message_bits + 10  # message + length header
        
        # Reset video capture to beginning
        cap.set(cv2.CAP_PROP_POS_FRAMES, 0)
        
        message_bits = ""
        bit_count = 0
        
        while bit_count < total_bits_needed:
            ret, frame = cap.read()
            if not ret:
                break
            
            frame_1d = frame.ravel()
            
            for i in range(len(frame_1d)):
                if bit_count >= total_bits_needed:
                    break
                
                if bit_count >= 10:  # Skip length bits, collect message bits
                    message_bits += str(frame_1d[i] % 2)
                
                bit_count += 1
        
        cap.release()
        
        # Convert binary to text
        if len(message_bits) == total_message_bits:
            try:
                # Convert binary string to bytes, then to text
                message_bytes = bytearray()
                for i in range(0, len(message_bits), 8):
                    byte = message_bits[i:i+8]
                    if len(byte) == 8:
                        message_bytes.append(int(byte, 2))
                
                decoded_text = message_bytes.decode('utf-8')
                self.display_decoded_message(decoded_text)
            except Exception as e:
                self.root.after(0, lambda: messagebox.showerror("Error", 
                    f"Could not decode message. File may not contain encoded data.\nError: {str(e)}"))
        else:
            self.root.after(0, lambda: messagebox.showerror("Error", 
                "Incomplete message found in the video."))
    
    def display_decoded_message(self, message):
        """Display the decoded message in the result text area"""
        def update_result():
            self.result_text.config(state=NORMAL)
            self.result_text.delete("1.0", END)
            self.result_text.insert("1.0", message)
            self.result_text.config(state=DISABLED)
            
            # Also save to file
            try:
                output_dir = os.path.dirname(self.decode_path)
                output_file = os.path.join(output_dir, "decoded_message.txt")
                with open(output_file, 'w', encoding='utf-8') as f:
                    f.write(message)
                messagebox.showinfo("Success", 
                    f"Message decoded successfully!\nAlso saved to: {output_file}")
            except:
                messagebox.showinfo("Success", "Message decoded successfully!")
        
        self.root.after(0, update_result)


def main():
    """Main function to run the application"""
    root = tk.Tk()
    app = SteganographyApp(root)
    
    # Center the window on screen
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (root.winfo_width() // 2)
    y = (root.winfo_screenheight() // 2) - (root.winfo_height() // 2)
    root.geometry(f"+{x}+{y}")
    
    root.mainloop()


if __name__ == "__main__":
    main()