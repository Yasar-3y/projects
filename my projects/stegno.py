import streamlit as st
from PIL import Image
import io
import base64
from cryptography.fernet import Fernet
from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

# ==========================================
# 1. ENCRYPTION ENGINE (AES-256 via Fernet)
# ==========================================
class EncryptionEngine:
    @staticmethod
    def derive_key(password: str, salt: bytes) -> bytes:
        kdf = PBKDF2HMAC(
            algorithm=hashes.SHA256(),
            length=32,
            salt=salt,
            iterations=100_000,
        )
        return base64.urlsafe_b64encode(kdf.derive(password.encode()))

    @classmethod
    def encrypt_message(cls, message: str, password: str) -> str:
        salt = b'stego_static_salt'  # Standardized salt for demo simplicity
        key = cls.derive_key(password, salt)
        fernet = Fernet(key)
        encrypted = fernet.encrypt(message.encode())
        return encrypted.decode('utf-8')

    @classmethod
    def decrypt_message(cls, encrypted_message: str, password: str) -> str:
        try:
            salt = b'stego_static_salt'
            key = cls.derive_key(password, salt)
            fernet = Fernet(key)
            decrypted = fernet.decrypt(encrypted_message.encode())
            return decrypted.decode('utf-8')
        except Exception:
            return "[DECRYPTION_FAILED] Invalid password or corrupted payload."

# ==========================================
# 2. STEGANOGRAPHY CORE ENGINE (LSB Manipulation)
# ==========================================
class StegoEngine:
    DELIMITER = "#####END#####"

    @staticmethod
    def text_to_bin(text: str) -> str:
        return ''.join(format(ord(c), '08b') for c in text)

    @staticmethod
    def bin_to_text(binary_str: str) -> str:
        bytes_list = [binary_str[i:i+8] for i in range(0, len(binary_str), 8)]
        chars = []
        for b in bytes_list:
            if len(b) == 8:
                chars.append(chr(int(b, 2)))
        return ''.join(chars)

    @classmethod
    def calculate_capacity(cls, img: Image.Image) -> dict:
        width, height = img.size
        total_pixels = width * height
        # 3 color channels (RGB) per pixel = 3 bits capacity per pixel
        total_bits = total_pixels * 3
        max_bytes = total_bits // 8
        return {
            "dimensions": f"{width}x{height}",
            "total_pixels": total_pixels,
            "max_characters": max_bytes - len(cls.DELIMITER)
        }

    @classmethod
    def encode_image(cls, img: Image.Image, secret_text: str) -> Image.Image:
        # Append delimiter so we know where secret ends when reading
        payload = secret_text + cls.DELIMITER
        binary_payload = cls.text_to_bin(payload)
        
        encoded_img = img.convert('RGB').copy()
        pixels = encoded_img.load()
        width, height = encoded_img.size
        
        data_idx = 0
        payload_len = len(binary_payload)
        
        for y in range(height):
            for x in range(width):
                if data_idx >= payload_len:
                    break
                
                r, g, b = pixels[x, y]
                
                # Modify Least Significant Bit (LSB) of each channel
                if data_idx < payload_len:
                    r = (r & ~1) | int(binary_payload[data_idx])
                    data_idx += 1
                if data_idx < payload_len:
                    g = (g & ~1) | int(binary_payload[data_idx])
                    data_idx += 1
                if data_idx < payload_len:
                    b = (b & ~1) | int(binary_payload[data_idx])
                    data_idx += 1
                
                pixels[x, y] = (r, g, b)
                
            if data_idx >= payload_len:
                break
                
        return encoded_img

    @classmethod
    def decode_image(cls, img: Image.Image) -> str:
        img = img.convert('RGB')
        pixels = img.load()
        width, height = img.size
        
        binary_data = ""
        for y in range(height):
            for x in range(width):
                r, g, b = pixels[x, y]
                binary_data += str(r & 1)
                binary_data += str(g & 1)
                binary_data += str(b & 1)

        # Convert binary sequence to text in 8-bit chunks
        extracted_text = ""
        for i in range(0, len(binary_data), 8):
            byte = binary_data[i:i+8]
            if len(byte) < 8:
                break
            char = chr(int(byte, 2))
            extracted_text += char
            
            # Check if delimiter reached
            if extracted_text.endswith(cls.DELIMITER):
                return extracted_text[:-len(cls.DELIMITER)]
                
        return "[ERROR] No hidden payload detected in image."

# ==========================================
# 3. STREAMLIT AGENT DASHBOARD
# ==========================================
st.set_page_config(page_title="Steganography & Cipher Agent", page_icon="🕵️", layout="wide")

st.title("🕵️ Cybersecurity Steganography Agent")
st.caption("Hide & Extract Encrypted Passwords and Messages inside PNG Pixel Matrices using AES-256 + LSB Manipulation")

tab1, tab2, tab3 = st.tabs(["🔒 Hide Secret Message", "🔓 Extract Secret Message", "📊 Image Capacity Audit"])

with tab1:
    st.subheader("Hide Message inside Image")
    col1, col2 = st.columns(2)
    
    with col1:
        cover_file = st.file_uploader("Choose Cover Image (PNG recommended):", type=["png", "jpg", "jpeg"], key="hide_img")
        secret_msg = st.text_area("Enter Secret Message / Credentials:", "Database Password: SuperSecret1234!")
        passkey = st.text_input("Encryption Passphrase (Optional):", value="SecretPass123", type="password")
        
    with col2:
        if cover_file:
            img = Image.open(cover_file)
            st.image(img, caption="Original Cover Image", use_container_width=True)
            
            if st.button("🚀 Encode & Encrypt into Image", type="primary"):
                # Step A: Encrypt text if password supplied
                payload = secret_msg
                if passkey:
                    payload = EncryptionEngine.encrypt_message(secret_msg, passkey)
                    st.info(f"Encrypted Payload (AES-256): `{payload[:30]}...`")
                
                # Step B: Hide payload in image pixels
                stego_img = StegoEngine.encode_image(img, payload)
                
                # Step C: Offer download buffer
                buf = io.BytesIO()
                stego_img.save(buf, format="PNG")
                byte_im = buf.getvalue()
                
                st.success("Message successfully hidden inside image pixels!")
                st.download_button(
                    label="📥 Download Stego Image (PNG)",
                    data=byte_im,
                    file_name="encoded_secret.png",
                    mime="image/png"
                )

with tab2:
    st.subheader("Extract & Decrypt Message from Image")
    col1, col2 = st.columns(2)
    
    with col1:
        stego_file = st.file_uploader("Upload Stego Image (PNG):", type=["png"], key="reveal_img")
        decrypt_passkey = st.text_input("Decryption Passphrase:", type="password", key="reveal_pass")
        
        if stego_file and st.button("🔓 Extract Secret Message", type="primary"):
            stego_image = Image.open(stego_file)
            extracted_raw = StegoEngine.decode_image(stego_image)
            
            if extracted_raw.startswith("[ERROR]"):
                st.error(extracted_raw)
            else:
                st.success("Payload extracted from pixel LSB matrix!")
                if decrypt_passkey:
                    decrypted_final = EncryptionEngine.decrypt_message(extracted_raw, decrypt_passkey)
                    st.markdown("### Decrypted Message:")
                    st.code(decrypted_final)
                else:
                    st.markdown("### Raw Extracted Payload:")
                    st.code(extracted_raw)

    with col2:
        if stego_file:
            st.image(Image.open(stego_file), caption="Target Stego Image", use_container_width=True)

with tab3:
    st.subheader("Pixel Capacity Analyzer")
    audit_file = st.file_uploader("Upload Image to Audit Capacity:", type=["png", "jpg"], key="audit_img")
    
    if audit_file:
        audit_img = Image.open(audit_file)
        stats = StegoEngine.calculate_capacity(audit_img)
        
        c1, c2, c3 = st.columns(3)
        c1.metric("Image Dimensions", stats["dimensions"])
        c2.metric("Total RGB Pixels", f"{stats['total_pixels']:,}")
        c3.metric("Max Safe Secret Length", f"{stats['max_characters']:,} chars")