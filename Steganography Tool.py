from tkinter import *
from tkinter import filedialog, messagebox, END
import tkinter as tk
from PIL import Image, ImageTk
import os
from cryptography.fernet import Fernet
from Crypto.Cipher import AES, DES
from Crypto.Util.Padding import pad, unpad
import cv2
import numpy as np
import os
import hashlib
import base64


def generate_key(quote, key_size=32):
    # Create a hash from the quote
    hashed_quote = hashlib.sha256(quote.encode('utf-8')).digest()
   
    # For a different key length, use the first key_size bytes
    key = hashed_quote[:key_size]
   
    # Encode the key in base64 for easy use/storage
    key_b64 = base64.b64encode(key).decode('utf-8')
   
    return key_b64


def generate_and_save_key():
    """Generate a key based on the entered text and save it."""
    quote = key_entry.get().strip()
    if not quote:
        messagebox.showerror("Error", "Key field is empty!")
        return
       
    try:
        key = generate_key(quote)
        messagebox.showinfo("Success", "Key generated successfully!")
    except Exception as e:
        messagebox.showerror("Error", f"Failed to generate key: {str(e)}")


selected_image_path = None  # Global variable to store the opened image path


def verify_key():
    """Extract and verify the key stored inside the selected image."""
    global selected_image_path
    if not selected_image_path:
        messagebox.showerror("Error", "No image selected!")
        return
   
    # Get the entered key from the key_entry field
    entered_key = key_entry.get().strip()
    if not entered_key:
        messagebox.showwarning("Warning", "Key field is empty!")
        return
   
    try:
        # Generate key from the entered text
        generated_key = generate_key(entered_key)
       
        # Extract stored key from the image
        extracted_key = decode_image(selected_image_path)
        if not extracted_key:
            return
       
        # Debug output - remove in production
        print(f"Verification - Extracted key: {extracted_key}")
        print(f"Verification - Generated key: {generated_key}")
       
        # Compare the extracted key with the generated key
        if extracted_key.strip() == generated_key.strip():
            messagebox.showinfo("Success", "Key verified successfully!")
            return True
        else:
            messagebox.showerror("Error", "Incorrect Key! Text does not match the stored key.")
            return False
           
    except Exception as e:
        messagebox.showerror("Error", f"Verification error: {str(e)}")
        return False


#Data Encyption      
def text_to_binary(text):
    """Convert text to binary string."""
    try:
        return ''.join(format(ord(char), '08b') for char in text)
    except Exception as e:
        print(f"Error in text_to_binary: {str(e)}")
        raise e




def encrypt_data(message, quote, algorithm='AES'):


    # Generate a key from the provided quote
    full_key = generate_key(quote)


    # Truncate the key based on the encryption algorithm
    if algorithm == 'AES':
        key = base64.b64decode(full_key)[:32]  # AES requires a 32-byte key
        iv = os.urandom(16)  # AES IV size
    elif algorithm == 'DES':
        key = base64.b64decode(full_key)[:8]  # DES requires an 8-byte key
        iv = os.urandom(8)  # DES IV size
    else:
        raise ValueError("Unsupported encryption algorithm. Use 'AES' or 'DES'.")


    # Initialize Cipher
    if algorithm == 'AES':
        cipher = AES.new(key, AES.MODE_CBC, iv=iv)
    elif algorithm == 'DES':
        cipher = DES.new(key, DES.MODE_CBC, iv=iv)


    # Encrypt message after padding
    encrypted_data = cipher.encrypt(pad(message.encode(), AES.block_size if algorithm == 'AES' else DES.block_size))


    # Convert encrypted data to binary
    encrypted_binary = text_to_binary(base64.b64encode(encrypted_data).decode('utf-8'))


    # Convert IV to base64 for easy storage
    iv_b64 = base64.b64encode(iv).decode('utf-8')


    return encrypted_binary, iv_b64


def binary_to_text(binary):
    """Convert binary string to text safely."""
    try:
        # Make sure the binary string length is a multiple of 8
        if len(binary) % 8 != 0:
            # Pad with zeros to make it a multiple of 8
            binary = binary + '0' * (8 - (len(binary) % 8))
           
        # Convert each 8-bit binary chunk to a character
        text = ''
        for i in range(0, len(binary), 8):
            byte = binary[i:i+8]
            if len(byte) == 8:  # Ensure we have a full byte
                text += chr(int(byte, 2))
        return text
    except Exception as e:
        print(f"Error in binary_to_text: {str(e)}")
        # Return a safe default in case of error
        return ""
   
   
def decrypt_data(encrypted_binary, iv_b64, quote, algorithm='AES'):
    """Decrypt the binary data using the provided key and IV."""
    # Generate the decryption key from the quote
    full_key = generate_key(quote)


    # Truncate the key based on the encryption algorithm
    if algorithm == 'AES':
        key = base64.b64decode(full_key)[:32]  # AES requires a 32-byte key
    elif algorithm == 'DES':
        key = base64.b64decode(full_key)[:8]  # DES requires an 8-byte key
    else:
        raise ValueError("Unsupported decryption algorithm. Use 'AES' or 'DES'.")


    try:
        # Decode IV from base64, ensure it's the correct length
        iv = base64.b64decode(iv_b64)
        if len(iv) != 16 and algorithm == 'AES':  # AES requires 16 bytes
            iv = iv[:16] if len(iv) > 16 else iv + b'\x00' * (16 - len(iv))
        elif len(iv) != 8 and algorithm == 'DES':  # DES requires 8 bytes
            iv = iv[:8] if len(iv) > 8 else iv + b'\x00' * (8 - len(iv))
    except:
        # If IV is invalid, create a new one of the correct size
        iv = b'\x00' * (16 if algorithm == 'AES' else 8)


    # Convert binary back to encrypted text
    encrypted_text_b64 = binary_to_text(encrypted_binary)


    # Decode base64 to get the encrypted bytes
    try:
        encrypted_bytes = base64.b64decode(encrypted_text_b64)
    except:
        # If base64 decoding fails, try to fix padding
        padding_needed = 4 - (len(encrypted_text_b64) % 4)
        if padding_needed < 4:
            encrypted_text_b64 += '=' * padding_needed
        encrypted_bytes = base64.b64decode(encrypted_text_b64)


    # Initialize Cipher for decryption
    if algorithm == 'AES':
        cipher = AES.new(key, AES.MODE_CBC, iv=iv)
    elif algorithm == 'DES':
        cipher = DES.new(key, DES.MODE_CBC, iv=iv)


    # Decrypt and unpad message
    decrypted_data = unpad(cipher.decrypt(encrypted_bytes), AES.block_size if algorithm == 'AES' else DES.block_size)


    return decrypted_data.decode('utf-8')




def hide_data_in_image(image_path, secret_message, output_path):
    """Embed both the key and message inside the image."""
    if not image_path:
        messagebox.showerror("Error", "No image selected!")
        return
       
    if not secret_message:
        messagebox.showerror("Error", "No message to hide!")
        return
       
    quote = key_entry.get().strip()
    if not quote:
        messagebox.showerror("Error", "Key is required!")
        return
       
    try:
        image = Image.open(image_path)
        pixels = list(image.getdata())
       
        # Generate Key from Quote - store this exact key
        encryption_key = generate_key(quote)
        # Print for debugging - remove in production
        print(f"Hiding data - Generated key: {encryption_key}")
       
        binary_key = text_to_binary(encryption_key)
       
        # Encrypt the message
        encrypted_binary, iv_b64 = encrypt_data(secret_message, quote)
       
        # For robust IV handling, include IV in the binary message with a separator
        binary_iv = text_to_binary(iv_b64)
       
        # Calculate total binary message length
        delimiter = "0000000000000000"
        end_marker = "1111111111111110"
        total_length = len(binary_key) + len(delimiter) + len(encrypted_binary) + len(delimiter) + len(binary_iv) + len(end_marker)
       
        # Check if image has enough capacity
        max_capacity = len(pixels) * 3  # 3 bits per pixel (RGB)
        if total_length > max_capacity:
            messagebox.showerror("Error", f"Message too large for this image. Max capacity: {max_capacity//8} bytes")
            return
       
        # Combine components with delimiters
        binary_message = binary_key + delimiter + encrypted_binary + delimiter + binary_iv + end_marker
       
        # Embed the binary message into the image
        binary_index = 0
        new_pixels = []
       
        for pixel in pixels:
            if binary_index < len(binary_message):
                new_pixel = list(pixel)
                for i in range(3):  # RGB channels
                    if binary_index < len(binary_message):
                        # Replace least significant bit
                        new_pixel[i] = (new_pixel[i] & ~1) | int(binary_message[binary_index])
                        binary_index += 1
                new_pixels.append(tuple(new_pixel))
            else:
                new_pixels.append(pixel)
       
        # Create and save the new image
        new_image = Image.new(image.mode, image.size)
        new_image.putdata(new_pixels)
        new_image.save(output_path)
        messagebox.showinfo("Success", f"Data hidden successfully in: {output_path}\nKey: {quote}")
       
    except Exception as e:
        messagebox.showerror("Error", f"Failed to hide data: {str(e)}")


def decode_image(image_path, show_message=False):
    """Extract key and hidden text from the image."""
    if not image_path:
        messagebox.showerror("Error", "No image selected!")
        return ""


    try:
        image = Image.open(image_path)
        pixels = list(image.getdata())


        # Extract binary data from image
        binary_message = ""
        for pixel in pixels:
            for i in range(3):  # RGB channels
                binary_message += str(pixel[i] & 1)
            # Break early if we've found our end marker to improve performance
            if len(binary_message) > 100 and "1111111111111110" in binary_message[-20:]:
                break


        # Find separator positions
        key_end = binary_message.find("0000000000000000")
        if key_end == -1:
            if show_message:
                messagebox.showerror("Error", "No hidden data found in the image!")
            return ""
           
        text_start = key_end + 16
        text_end = binary_message.find("1111111111111110", text_start)
        if text_end == -1:
            # Try to find a second delimiter that might separate the IV
            second_delimiter = binary_message.find("0000000000000000", text_start)
            if second_delimiter != -1:
                text_end = second_delimiter
            else:
                if show_message:
                    messagebox.showerror("Error", "Corrupted data in the image!")
                return ""


        # Extract binary key and encrypted text
        binary_key = binary_message[:key_end]
        binary_text = binary_message[text_start:text_end]
       
        # Check if there's an IV after the text
        iv_start = text_end + 16
        end_marker_pos = binary_message.find("1111111111111110", iv_start)
        binary_iv = ""
        if end_marker_pos != -1:
            binary_iv = binary_message[iv_start:end_marker_pos]
       
        # Convert binary key to text
        extracted_key = binary_to_text(binary_key)
       
        # If show_message is True, try to decrypt the message
        if show_message:
            entered_key = key_entry.get().strip()
            if not entered_key:
                messagebox.showerror("Error", "Key is required to decrypt the message!")
                return extracted_key
               
            # Generate key from entered text
            generated_key = generate_key(entered_key)
           
            # Compare keys
            if extracted_key != generated_key:
                messagebox.showerror("Error", "Incorrect Key! Text does not match the stored key.")
                return extracted_key
               
            try:
                # Process the IV - ensure it's properly formatted
                if binary_iv:
                    iv_b64 = binary_to_text(binary_iv)
                else:
                    # If no IV found, use a default IV (16 bytes of zeros for AES)
                    iv = b'\x00' * 16
                    iv_b64 = base64.b64encode(iv).decode('utf-8')
               
                # Ensure the IV is valid base64 and has correct length when decoded
                try:
                    decoded_iv = base64.b64decode(iv_b64)
                    if len(decoded_iv) != 16:  # AES requires 16 bytes
                        # Fix the IV length
                        decoded_iv = decoded_iv[:16] if len(decoded_iv) > 16 else decoded_iv + b'\x00' * (16 - len(decoded_iv))
                        iv_b64 = base64.b64encode(decoded_iv).decode('utf-8')
                except:
                    # If IV is invalid, create a new one
                    iv = b'\x00' * 16
                    iv_b64 = base64.b64encode(iv).decode('utf-8')
               
                # Decrypt the message with the correct IV
                decrypted_text = decrypt_data(binary_text, iv_b64, entered_key)
                text1.delete("1.0", END)
                text1.insert("1.0", decrypted_text)
                messagebox.showinfo("Success", "Hidden data extracted successfully!")
            except Exception as e:
                messagebox.showerror("Error", f"Failed to decrypt: {str(e)}")
       
        return extracted_key
       
    except Exception as e:
        if show_message:
            messagebox.showerror("Error", f"Error processing image: {str(e)}")
        return ""
       
root = Tk()
root.title("Image Steganography Tool")
root.geometry("700x500+250+180")
root.resizable(False, False)
root.configure(bg="#00204d")


# Global Variables
selected_image_path = None


def open_image():
    """Open an image file and display it in the GUI."""
    global selected_image_path
    file_path = filedialog.askopenfilename(filetypes=[("Image Files", "*.png;*.jpg;*.jpeg")])
    if file_path:
        selected_image_path = file_path
        img = Image.open(file_path)
        img = img.resize((320, 250), Image.LANCZOS)
        img = ImageTk.PhotoImage(img)
        lb1.config(image=img)
        lb1.image = img


def save_image():
    """Save the processed (stego) image."""
    if selected_image_path:
        output_path = filedialog.asksaveasfilename(defaultextension=".png", filetypes=[("PNG files", "*.png")])
        if output_path:
            img = Image.open(selected_image_path)
            img.save(output_path)
            messagebox.showinfo("Success", "Image saved successfully!")
    else:
        messagebox.showwarning("Warning", "No image selected!")


# Icon
image_icon = PhotoImage(file="Tree.png")
root.iconphoto(False, image_icon)


# Logo
Label(root, text="A Steganography Tool", bg="#00204d", fg="#ffa58c", font="GreatVibes 20 bold").place(x=20, y=20)


# First Frame - Image Preview
f = Frame(root, bd=3, bg="Black", width=340, height=280, relief=GROOVE)
f.place(x=10, y=80)


lb1 = Label(f, bg="Black")
lb1.place(x=10, y=10)


# Second Frame - Text and Key Input
f2 = Frame(root, bd=3, bg="#cddcdf", width=340, height=280)
f2.place(x=350, y=80)


# Text Input
Label(f2, text="Text:", font="Robote 10 bold", bg="#cddcdf", fg="black").place(x=5, y=10)
text1 = Text(f2, font="Robote 12", bg="#eeefea", fg="Black")
text1.place(x=10, y=35, width=320, height=120)


scrollbar1 = Scrollbar(f2)
scrollbar1.place(x=320, y=30, height=120)
scrollbar1.configure(command=text1.yview)
text1.configure(yscrollcommand=scrollbar1.set)


# Key Input
Label(f2, text="Key:", font="Robote 10 bold", bg="#cddcdf", fg="black").place(x=5, y=160)
key_entry = Entry(f2, font="Robote 12", bg="#eeefea", fg="black", width=34, show="*")
key_entry.place(x=10, y=185)


Button(f2, text="Generate & Save Key", command=generate_and_save_key, bg="white", fg="black", font="Robote 10 bold").place(x=25, y=225)
Button(f2, text="Verify Key", command=verify_key, bg="white", fg="black", font="Robote 10 bold").place(x=210, y=225)


# Third Frame - Image Controls
f3 = Frame(root, bd=3, bg="#00204d", width=330, height=100, relief=GROOVE)
f3.place(x=10, y=370)


Button(f3, text="Open Image", command=open_image, width=10, height=2, font="Arial 14 bold", bg="#cddcdf").place(x=20, y=30)
Button(f3, text="Save Image", command=save_image, width=10, height=2, font="Arial 14 bold", bg="#cddcdf").place(x=180, y=30)
Label(f3, text="Picture, Image, Photo File", bg="#00204d", fg="#ffa58c").place(x=20, y=5)


# Fourth Frame - Encryption & Decryption
f4 = Frame(root, bd=3, bg="#00204d", width=330, height=100, relief=GROOVE)
f4.place(x=360, y=370)


Button(f4, text="Hide Data", command=lambda: hide_data_in_image(selected_image_path, text1.get("1.0", END).strip(), "stego_image.png"), width=10, height=2, font="Arial 14 bold", bg="#cddcdf").place(x=20, y=30)
Button(f4, text="Show Data", command=lambda: decode_image(selected_image_path, True), width=10, height=2, font="Arial 14 bold", bg="#cddcdf").place(x=180, y=30)
Label(f4, text="Picture, Image, Photo File", bg="#00204d", fg="#ffa58c").place(x=20, y=5)


root.mainloop()



