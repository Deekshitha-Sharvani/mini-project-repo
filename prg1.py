#!/usr/bin/env python3
"""
Enhanced Steganography Desktop Application
A comprehensive tool for hiding and extracting messages from images and videos with password protection.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox, scrolledtext
import numpy as np
from PIL import Image, ImageTk
import cv2
import os
import base64
import tempfile
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC
from typing import Optional, Tuple
import threading
import io


class CryptoUtils:
    """Handles encryption and decryption operations"""
    
    @staticmethod
    def derive_key(password: str, salt: bytes) -> bytes:
        """Derive encryption key from password using PBKDF2"""
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100000,
        )
        key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
        return key
    
    @staticmethod
    def encrypt_message(message: str, password: str) -> str:
        """Encrypt a message using password-based encryption"""
        try:
            # Generate a random salt
            salt = os.urandom(16)
            
            # Derive key from password (create new KDF instance each time)
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000,
            )
            key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
            
            # Create Fernet cipher
            f = Fernet(key)
            
            # Encrypt the message
            encrypted_data = f.encrypt(message.encode())
            
            # Combine salt and encrypted data
            combined = salt + encrypted_data
            
            # Return base64 encoded string
            return base64.b64encode(combined).decode()
        
        except Exception as e:
            raise ValueError(f"Encryption failed: {str(e)}")
    
    @staticmethod
    def decrypt_message(encrypted_message: str, password: str) -> str:
        """Decrypt a message using password-based decryption"""
        try:
            # Decode base64
            combined = base64.b64decode(encrypted_message.encode())
            
            # Extract salt and encrypted data
            salt = combined[:16]
            encrypted_data = combined[16:]
            
            # Derive key from password (create new KDF instance each time)
            kdf = PBKDF2HMAC(
                algorithm=hashes.SHA256(),
                length=32,
                salt=salt,
                iterations=100000,
            )
            key = base64.urlsafe_b64encode(kdf.derive(password.encode()))
            
            # Create Fernet cipher
            f = Fernet(key)
            
            # Decrypt the message
            decrypted_data = f.decrypt(encrypted_data)
            
            return decrypted_data.decode()
        
        except Exception as e:
            raise ValueError(f"Decryption failed: Invalid password or corrupted data")


class ImageProcessor:
    """Handles image steganography operations"""
    
    def __init__(self):
        self.max_message_length = 1000000
    
    def encode(self, image_path: str, message: str, output_path: str) -> bool:
        """Encode a message into an image file"""
        try:
            # Open and convert image to RGB
            image = Image.open(image_path)
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            # Convert to numpy array
            img_array = np.array(image)
            
            # Prepare message for encoding
            binary_message = self._prepare_message(message)
            
            # Check capacity
            height, width, channels = img_array.shape
            max_capacity = height * width * channels
            
            if len(binary_message) > max_capacity:
                raise ValueError("Message too long for image capacity")
            
            # Flatten and encode
            flat_array = img_array.flatten()
            
            for i, bit in enumerate(binary_message):
                if i >= len(flat_array):
                    break
                
                pixel_value = flat_array[i]
                bit_value = int(bit)
                
                if pixel_value % 2 != bit_value:
                    if bit_value == 1:
                        flat_array[i] = min(255, pixel_value + 1) if pixel_value % 2 == 0 else pixel_value
                    else:
                        flat_array[i] = max(0, pixel_value - 1) if pixel_value % 2 == 1 else pixel_value
            
            # Reshape and save
            encoded_array = flat_array.reshape((height, width, channels))
            encoded_image = Image.fromarray(encoded_array.astype('uint8'))
            encoded_image.save(output_path, 'PNG')
            
            return True
            
        except Exception as e:
            raise Exception(f"Image encoding failed: {str(e)}")
    
    def decode(self, image_path: str) -> Optional[str]:
        """Decode a message from an image file"""
        try:
            # Open and convert image
            image = Image.open(image_path)
            if image.mode != 'RGB':
                image = image.convert('RGB')
            
            img_array = np.array(image)
            flat_array = img_array.flatten()
            
            # Extract binary data
            binary_data = ""
            for pixel_value in flat_array:
                binary_data += str(pixel_value % 2)
            
            # Extract message length
            if len(binary_data) < 32:
                return None
            
            length_bits = binary_data[:32]
            try:
                message_length = int(length_bits, 2)
            except ValueError:
                return None
            
            if message_length > self.max_message_length or message_length <= 0:
                return None
            
            if len(binary_data) < 32 + message_length:
                return None
            
            # Extract and convert message
            message_bits = binary_data[32:32 + message_length]
            return self._binary_to_string(message_bits)
            
        except Exception:
            return None
    
    def _prepare_message(self, message: str) -> str:
        """Convert message to binary with length prefix"""
        binary_message = ''.join(format(ord(char), '08b') for char in message)
        message_length = len(binary_message)
        length_binary = format(message_length, '032b')
        return length_binary + binary_message
    
    def _binary_to_string(self, binary_data: str) -> str:
        """Convert binary data back to string"""
        if len(binary_data) % 8 != 0:
            binary_data = binary_data[:-(len(binary_data) % 8)]
        
        message = ""
        for i in range(0, len(binary_data), 8):
            byte = binary_data[i:i+8]
            if len(byte) == 8:
                char_code = int(byte, 2)
                if 0 <= char_code <= 127:
                    message += chr(char_code)
        
        return message


class VideoProcessor:
    """Handles video steganography operations"""
    
    def __init__(self):
        self.max_message_length = 1000000
    
    def encode(self, video_path: str, message: str, output_path: str, progress_callback=None) -> bool:
        """Encode a message into a video file"""
        try:
            cap = cv2.VideoCapture(video_path)
            
            # Get video properties
            fps = int(cap.get(cv2.CAP_PROP_FPS))
            width = int(cap.get(cv2.CAP_PROP_FRAME_WIDTH))
            height = int(cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            # Prepare message
            binary_message = self._prepare_message(message)
            
            # Check capacity
            max_capacity = total_frames * width * height * 3
            if len(binary_message) > max_capacity:
                raise ValueError("Message too long for video capacity")
            
            # Setup video writer
            fourcc = cv2.VideoWriter_fourcc(*'mp4v')
            out = cv2.VideoWriter(output_path, fourcc, fps, (width, height))
            
            message_index = 0
            frame_count = 0
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Update progress
                if progress_callback:
                    progress = (frame_count / total_frames) * 100
                    progress_callback(progress)
                
                # Encode message in frame
                if message_index < len(binary_message):
                    frame, message_index = self._encode_frame(frame, binary_message, message_index)
                
                out.write(frame)
                frame_count += 1
            
            cap.release()
            out.release()
            
            return True
            
        except Exception as e:
            raise Exception(f"Video encoding failed: {str(e)}")
    
    def decode(self, video_path: str, progress_callback=None) -> Optional[str]:
        """Decode a message from a video file"""
        try:
            cap = cv2.VideoCapture(video_path)
            total_frames = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
            
            binary_data = ""
            message_length = None
            frame_count = 0
            
            while True:
                ret, frame = cap.read()
                if not ret:
                    break
                
                # Update progress
                if progress_callback:
                    progress = (frame_count / total_frames) * 100
                    progress_callback(progress)
                
                # Extract bits from frame
                frame_bits = self._decode_frame(frame)
                binary_data += frame_bits
                
                # Get message length from first 32 bits
                if message_length is None and len(binary_data) >= 32:
                    length_bits = binary_data[:32]
                    message_length = int(length_bits, 2)
                    
                    if message_length > self.max_message_length or message_length <= 0:
                        return None
                
                # Check if we have complete message
                if message_length and len(binary_data) >= 32 + message_length:
                    message_bits = binary_data[32:32 + message_length]
                    return self._binary_to_string(message_bits)
                
                frame_count += 1
            
            cap.release()
            return None
            
        except Exception:
            return None
    
    def _prepare_message(self, message: str) -> str:
        """Convert message to binary with length prefix"""
        binary_message = ''.join(format(ord(char), '08b') for char in message)
        message_length = len(binary_message)
        length_binary = format(message_length, '032b')
        return length_binary + binary_message
    
    def _encode_frame(self, frame: np.ndarray, binary_message: str, start_index: int) -> Tuple[np.ndarray, int]:
        """Encode part of the message in a single frame"""
        height, width, channels = frame.shape
        flat_frame = frame.flatten()
        
        message_index = start_index
        
        for i in range(len(flat_frame)):
            if message_index >= len(binary_message):
                break
            
            pixel_value = flat_frame[i]
            bit_value = int(binary_message[message_index])
            
            if pixel_value % 2 != bit_value:
                if bit_value == 1:
                    flat_frame[i] = min(255, pixel_value + 1) if pixel_value % 2 == 0 else pixel_value
                else:
                    flat_frame[i] = max(0, pixel_value - 1) if pixel_value % 2 == 1 else pixel_value
            
            message_index += 1
        
        encoded_frame = flat_frame.reshape((height, width, channels))
        return encoded_frame, message_index
    
    def _decode_frame(self, frame: np.ndarray) -> str:
        """Extract binary data from a single frame"""
        flat_frame = frame.flatten()
        binary_data = ""
        
        for pixel_value in flat_frame:
            binary_data += str(pixel_value % 2)
        
        return binary_data
    
    def _binary_to_string(self, binary_data: str) -> str:
        """Convert binary data back to string"""
        if len(binary_data) % 8 != 0:
            binary_data = binary_data[:-(len(binary_data) % 8)]
        
        message = ""
        for i in range(0, len(binary_data), 8):
            byte = binary_data[i:i+8]
            if len(byte) == 8:
                char_code = int(byte, 2)
                if 0 <= char_code <= 127:
                    message += chr(char_code)
        
        return message


class SteganographyApp:
    """Main application class"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Enhanced Steganography Tool")
        self.root.geometry("800x600")
        self.root.configure(bg="#f0f0f0")
        
        # Initialize processors
        self.image_processor = ImageProcessor()
        self.video_processor = VideoProcessor()
        self.crypto_utils = CryptoUtils()
        
        # Variables
        self.selected_file = tk.StringVar()
        self.output_file = tk.StringVar()
        self.password = tk.StringVar()
        self.message = tk.StringVar()
        self.operation_mode = tk.StringVar(value="encode")
        self.file_type = tk.StringVar(value="image")
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the user interface"""
        # Main title
        title_frame = ttk.Frame(self.root)
        title_frame.pack(pady=20)
        
        title_label = ttk.Label(title_frame, text="🔒 Enhanced Steganography Tool", 
                               font=("Arial", 20, "bold"))
        title_label.pack()
        
        subtitle_label = ttk.Label(title_frame, text="Hide and reveal secret messages in images and videos", 
                                  font=("Arial", 10))
        subtitle_label.pack()
        
        # Main notebook for tabs
        self.notebook = ttk.Notebook(self.root)
        self.notebook.pack(fill="both", expand=True, padx=20, pady=10)
        
        # Encode tab
        self.encode_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.encode_frame, text="🔒 Encode Message")
        self.setup_encode_tab()
        
        # Decode tab
        self.decode_frame = ttk.Frame(self.notebook)
        self.notebook.add(self.decode_frame, text="🔓 Decode Message")
        self.setup_decode_tab()
        
        # Progress bar
        self.progress_frame = ttk.Frame(self.root)
        self.progress_frame.pack(fill="x", padx=20, pady=5)
        
        self.progress_bar = ttk.Progressbar(self.progress_frame, mode='determinate')
        self.progress_bar.pack(fill="x")
        
        self.progress_label = ttk.Label(self.progress_frame, text="Ready")
        self.progress_label.pack()
    
    def setup_encode_tab(self):
        """Setup the encode tab"""
        # File type selection
        type_frame = ttk.LabelFrame(self.encode_frame, text="File Type", padding=10)
        type_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Radiobutton(type_frame, text="📷 Image", variable=self.file_type, 
                       value="image").pack(side="left", padx=10)
        ttk.Radiobutton(type_frame, text="🎬 Video", variable=self.file_type, 
                       value="video").pack(side="left", padx=10)
        
        # File selection
        file_frame = ttk.LabelFrame(self.encode_frame, text="Select Source File", padding=10)
        file_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Entry(file_frame, textvariable=self.selected_file, width=60).pack(side="left", padx=5)
        ttk.Button(file_frame, text="Browse", command=self.browse_input_file).pack(side="left", padx=5)
        
        # Output file selection
        output_frame = ttk.LabelFrame(self.encode_frame, text="Output File", padding=10)
        output_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Entry(output_frame, textvariable=self.output_file, width=60).pack(side="left", padx=5)
        ttk.Button(output_frame, text="Browse", command=self.browse_output_file).pack(side="left", padx=5)
        
        # Message input
        message_frame = ttk.LabelFrame(self.encode_frame, text="Secret Message", padding=10)
        message_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        self.message_text = scrolledtext.ScrolledText(message_frame, height=8)
        self.message_text.pack(fill="both", expand=True)
        
        # Password input
        pass_frame = ttk.LabelFrame(self.encode_frame, text="Password Protection", padding=10)
        pass_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(pass_frame, text="Password:").pack(side="left", padx=5)
        self.password_entry = ttk.Entry(pass_frame, textvariable=self.password, show="*", width=30)
        self.password_entry.pack(side="left", padx=5)
        
        self.show_pass_var = tk.BooleanVar()
        ttk.Checkbutton(pass_frame, text="Show", variable=self.show_pass_var, 
                       command=self.toggle_password).pack(side="left", padx=5)
        
        # Encode button
        ttk.Button(self.encode_frame, text="🔒 Encode Message", 
                  command=self.encode_message_thread, style="Accent.TButton").pack(pady=10)
    
    def setup_decode_tab(self):
        """Setup the decode tab"""
        # File type selection
        type_frame = ttk.LabelFrame(self.decode_frame, text="File Type", padding=10)
        type_frame.pack(fill="x", padx=10, pady=5)
        
        self.decode_file_type = tk.StringVar(value="image")
        ttk.Radiobutton(type_frame, text="📷 Image", variable=self.decode_file_type, 
                       value="image").pack(side="left", padx=10)
        ttk.Radiobutton(type_frame, text="🎬 Video", variable=self.decode_file_type, 
                       value="video").pack(side="left", padx=10)
        
        # File selection
        decode_file_frame = ttk.LabelFrame(self.decode_frame, text="Select Encoded File", padding=10)
        decode_file_frame.pack(fill="x", padx=10, pady=5)
        
        self.decode_selected_file = tk.StringVar()
        ttk.Entry(decode_file_frame, textvariable=self.decode_selected_file, width=60).pack(side="left", padx=5)
        ttk.Button(decode_file_frame, text="Browse", command=self.browse_decode_file).pack(side="left", padx=5)
        
        # Password input
        decode_pass_frame = ttk.LabelFrame(self.decode_frame, text="Password", padding=10)
        decode_pass_frame.pack(fill="x", padx=10, pady=5)
        
        ttk.Label(decode_pass_frame, text="Password:").pack(side="left", padx=5)
        self.decode_password = tk.StringVar()
        self.decode_password_entry = ttk.Entry(decode_pass_frame, textvariable=self.decode_password, 
                                             show="*", width=30)
        self.decode_password_entry.pack(side="left", padx=5)
        
        self.decode_show_pass_var = tk.BooleanVar()
        ttk.Checkbutton(decode_pass_frame, text="Show", variable=self.decode_show_pass_var, 
                       command=self.toggle_decode_password).pack(side="left", padx=5)
        
        # Decode button
        ttk.Button(self.decode_frame, text="🔓 Decode Message", 
                  command=self.decode_message_thread, style="Accent.TButton").pack(pady=10)
        
        # Result display
        result_frame = ttk.LabelFrame(self.decode_frame, text="Decoded Message", padding=10)
        result_frame.pack(fill="both", expand=True, padx=10, pady=5)
        
        self.result_text = scrolledtext.ScrolledText(result_frame, height=8, state="disabled")
        self.result_text.pack(fill="both", expand=True)
    
    def browse_input_file(self):
        """Browse for input file"""
        if self.file_type.get() == "image":
            filetypes = [("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff"), ("All files", "*.*")]
        else:
            filetypes = [("Video files", "*.mp4 *.avi *.mov *.mkv"), ("All files", "*.*")]
        
        filename = filedialog.askopenfilename(filetypes=filetypes)
        if filename:
            self.selected_file.set(filename)
    
    def browse_output_file(self):
        """Browse for output file"""
        if self.file_type.get() == "image":
            filetypes = [("PNG files", "*.png"), ("All files", "*.*")]
            defaultextension = ".png"
        else:
            filetypes = [("MP4 files", "*.mp4"), ("All files", "*.*")]
            defaultextension = ".mp4"
        
        filename = filedialog.asksaveasfilename(filetypes=filetypes, defaultextension=defaultextension)
        if filename:
            self.output_file.set(filename)
    
    def browse_decode_file(self):
        """Browse for file to decode"""
        if self.decode_file_type.get() == "image":
            filetypes = [("Image files", "*.jpg *.jpeg *.png *.bmp *.tiff"), ("All files", "*.*")]
        else:
            filetypes = [("Video files", "*.mp4 *.avi *.mov *.mkv"), ("All files", "*.*")]
        
        filename = filedialog.askopenfilename(filetypes=filetypes)
        if filename:
            self.decode_selected_file.set(filename)
    
    def toggle_password(self):
        """Toggle password visibility"""
        if self.show_pass_var.get():
            self.password_entry.config(show="")
        else:
            self.password_entry.config(show="*")
    
    def toggle_decode_password(self):
        """Toggle decode password visibility"""
        if self.decode_show_pass_var.get():
            self.decode_password_entry.config(show="")
        else:
            self.decode_password_entry.config(show="*")
    
    def update_progress(self, value):
        """Update progress bar"""
        self.progress_bar["value"] = value
        self.root.update_idletasks()
    
    def encode_message_thread(self):
        """Run encoding in separate thread"""
        threading.Thread(target=self.encode_message, daemon=True).start()
    
    def decode_message_thread(self):
        """Run decoding in separate thread"""
        threading.Thread(target=self.decode_message, daemon=True).start()
    
    def encode_message(self):
        """Encode message into file"""
        try:
            # Validate inputs
            if not self.selected_file.get():
                messagebox.showerror("Error", "Please select a source file")
                return
            
            if not self.output_file.get():
                messagebox.showerror("Error", "Please specify an output file")
                return
            
            message = self.message_text.get("1.0", tk.END).strip()
            if not message:
                messagebox.showerror("Error", "Please enter a message to encode")
                return
            
            password = self.password.get().strip()
            if not password:
                messagebox.showerror("Error", "Please enter a password")
                return
            
            # Update UI
            self.progress_label.config(text="Encrypting message...")
            self.progress_bar["value"] = 10
            
            # Encrypt message
            encrypted_message = self.crypto_utils.encrypt_message(message, password)
            
            self.progress_bar["value"] = 20
            
            # Encode based on file type
            if self.file_type.get() == "image":
                self.progress_label.config(text="Encoding image...")
                self.image_processor.encode(self.selected_file.get(), encrypted_message, self.output_file.get())
            else:
                self.progress_label.config(text="Encoding video...")
                self.video_processor.encode(self.selected_file.get(), encrypted_message, 
                                          self.output_file.get(), self.update_progress)
            
            self.progress_bar["value"] = 100
            self.progress_label.config(text="Encoding completed successfully!")
            
            messagebox.showinfo("Success", f"Message encoded successfully!\nOutput saved to: {self.output_file.get()}")
            
        except ValueError as e:
            messagebox.showerror("Password Error", str(e))
        except Exception as e:
            messagebox.showerror("Error", f"Encoding failed: {str(e)}")
        
        finally:
            self.progress_bar["value"] = 0
            self.progress_label.config(text="Ready")
    
    def decode_message(self):
        """Decode message from file"""
        try:
            # Validate inputs
            if not self.decode_selected_file.get():
                messagebox.showerror("Error", "Please select a file to decode")
                return
            
            password = self.decode_password.get().strip()
            if not password:
                messagebox.showerror("Error", "Please enter the password")
                return
            
            # Update UI
            self.progress_label.config(text="Extracting hidden data...")
            self.progress_bar["value"] = 20
            
            # Decode based on file type
            encrypted_message = None
            if self.decode_file_type.get() == "image":
                self.progress_label.config(text="Decoding image...")
                encrypted_message = self.image_processor.decode(self.decode_selected_file.get())
            else:
                self.progress_label.config(text="Decoding video...")
                encrypted_message = self.video_processor.decode(self.decode_selected_file.get(), self.update_progress)
            
            if not encrypted_message:
                messagebox.showerror("Error", "No hidden message found or invalid file")
                return
            
            self.progress_bar["value"] = 80
            self.progress_label.config(text="Decrypting message...")
            
            # Decrypt message
            try:
                decrypted_message = self.crypto_utils.decrypt_message(encrypted_message, password)
                
                # Display result
                self.result_text.config(state="normal")
                self.result_text.delete("1.0", tk.END)
                self.result_text.insert("1.0", decrypted_message)
                self.result_text.config(state="disabled")
                
                self.progress_bar["value"] = 100
                self.progress_label.config(text="Message decoded successfully!")
                
                messagebox.showinfo("Success", "Hidden message decoded successfully!")
                
            except ValueError as e:
                messagebox.showerror("Password Error", str(e))
            
        except Exception as e:
            messagebox.showerror("Error", f"Decoding failed: {str(e)}")
        
        finally:
            self.progress_bar["value"] = 0
            self.progress_label.config(text="Ready")


def main():
    """Main function to run the application"""
    root = tk.Tk()
    
    # Set theme
    style = ttk.Style()
    try:
        style.theme_use('clam')
    except tk.TclError:
        pass  # Use default theme if clam is not available
    
    app = SteganographyApp(root)
    
    # Center window
    root.update_idletasks()
    x = (root.winfo_screenwidth() // 2) - (root.winfo_width() // 2)
    y = (root.winfo_screenheight() // 2) - (root.winfo_height() // 2)
    root.geometry(f"+{x}+{y}")
    
    root.mainloop()


if __name__ == "__main__":
    main()