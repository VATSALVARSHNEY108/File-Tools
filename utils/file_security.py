import streamlit as st
import tempfile
import os
from pathlib import Path
import hashlib
import io
import base64
import secrets
import string


def security_tools():
    """File security tools interface"""

    st.subheader("🔒 File Security Tools")

    # Tool selection
    tool_type = st.selectbox(
        "Select security tool:",
        [
            "File Encryption/Decryption",
            "Password Protection",
            "File Integrity Checker",
            "Secure File Deletion",
            "Digital Watermarking",
            "Hash Generator/Verifier"
        ]
    )

    if tool_type == "File Encryption/Decryption":
        file_encryption()
    elif tool_type == "Password Protection":
        password_protection()
    elif tool_type == "File Integrity Checker":
        integrity_checker()
    elif tool_type == "Secure File Deletion":
        secure_deletion()
    elif tool_type == "Digital Watermarking":
        digital_watermarking()
    elif tool_type == "Hash Generator/Verifier":
        hash_tools()


def file_encryption():
    """File encryption and decryption using simple algorithms"""
    st.write("### File Encryption/Decryption")

    tab1, tab2 = st.tabs(["Encrypt File", "Decrypt File"])

    with tab1:
        st.write("**Encrypt File:**")

        encrypt_file = st.file_uploader("Upload file to encrypt", key="encrypt_upload")

        if encrypt_file is not None:
            # Encryption options
            col1, col2 = st.columns(2)

            with col1:
                encryption_method = st.selectbox(
                    "Encryption method:",
                    ["Base64 Encoding", "XOR Cipher", "Caesar Cipher (Text only)"]
                )

            with col2:
                if encryption_method in ["XOR Cipher", "Caesar Cipher (Text only)"]:
                    if encryption_method == "XOR Cipher":
                        password = st.text_input("Password for XOR:", type="password")
                    else:
                        shift = st.number_input("Caesar shift:", min_value=1, max_value=25, value=3)

            if st.button("Encrypt File"):
                try:
                    file_data = encrypt_file.getvalue()

                    if encryption_method == "Base64 Encoding":
                        encrypted_data = base64.b64encode(file_data)
                        filename = f"{encrypt_file.name}.b64"

                    elif encryption_method == "XOR Cipher":
                        if not password:
                            st.error("Password required for XOR encryption")
                            return

                        encrypted_data = xor_encrypt(file_data, password)
                        filename = f"{encrypt_file.name}.xor"

                    elif encryption_method == "Caesar Cipher (Text only)":
                        try:
                            text_content = file_data.decode('utf-8')
                            encrypted_text = caesar_cipher(text_content, shift)
                            encrypted_data = encrypted_text.encode('utf-8')
                            filename = f"{encrypt_file.name}.caesar"
                        except UnicodeDecodeError:
                            st.error("Caesar cipher only works with text files")
                            return

                    st.download_button(
                        label=f"Download Encrypted File",
                        data=encrypted_data,
                        file_name=filename,
                        mime="application/octet-stream"
                    )

                    # Show encryption info
                    st.success("File encrypted successfully!")
                    st.info(f"Original size: {len(file_data)} bytes")
                    st.info(f"Encrypted size: {len(encrypted_data)} bytes")

                except Exception as e:
                    st.error(f"Encryption error: {str(e)}")

    with tab2:
        st.write("**Decrypt File:**")

        decrypt_file = st.file_uploader("Upload encrypted file", key="decrypt_upload")

        if decrypt_file is not None:
            # Auto-detect encryption method from filename
            filename = decrypt_file.name

            if filename.endswith('.b64'):
                detected_method = "Base64 Encoding"
            elif filename.endswith('.xor'):
                detected_method = "XOR Cipher"
            elif filename.endswith('.caesar'):
                detected_method = "Caesar Cipher (Text only)"
            else:
                detected_method = "Unknown"

            st.info(f"Detected encryption method: {detected_method}")

            decryption_method = st.selectbox(
                "Decryption method:",
                ["Base64 Encoding", "XOR Cipher", "Caesar Cipher (Text only)"],
                index=0 if detected_method == "Unknown" else
                ["Base64 Encoding", "XOR Cipher", "Caesar Cipher (Text only)"].index(detected_method)
            )

            # Decryption parameters
            if decryption_method == "XOR Cipher":
                password = st.text_input("Password for XOR:", type="password", key="decrypt_password")
            elif decryption_method == "Caesar Cipher (Text only)":
                shift = st.number_input("Caesar shift:", min_value=1, max_value=25, value=3, key="decrypt_shift")

            if st.button("Decrypt File"):
                try:
                    encrypted_data = decrypt_file.getvalue()

                    if decryption_method == "Base64 Encoding":
                        decrypted_data = base64.b64decode(encrypted_data)
                        original_filename = filename.replace('.b64', '') if filename.endswith(
                            '.b64') else f"decrypted_{filename}"

                    elif decryption_method == "XOR Cipher":
                        if not password:
                            st.error("Password required for XOR decryption")
                            return

                        decrypted_data = xor_decrypt(encrypted_data, password)
                        original_filename = filename.replace('.xor', '') if filename.endswith(
                            '.xor') else f"decrypted_{filename}"

                    elif decryption_method == "Caesar Cipher (Text only)":
                        try:
                            encrypted_text = encrypted_data.decode('utf-8')
                            decrypted_text = caesar_decipher(encrypted_text, shift)
                            decrypted_data = decrypted_text.encode('utf-8')
                            original_filename = filename.replace('.caesar', '') if filename.endswith(
                                '.caesar') else f"decrypted_{filename}"
                        except UnicodeDecodeError:
                            st.error("Invalid encrypted text file")
                            return

                    st.download_button(
                        label=f"Download Decrypted File",
                        data=decrypted_data,
                        file_name=original_filename,
                        mime="application/octet-stream"
                    )

                    st.success("File decrypted successfully!")
                    st.info(f"Decrypted size: {len(decrypted_data)} bytes")

                except Exception as e:
                    st.error(f"Decryption error: {str(e)}")


def xor_encrypt(data, password):
    """XOR encryption with password"""
    key = hashlib.sha256(password.encode()).digest()
    encrypted = bytearray()

    for i, byte in enumerate(data):
        encrypted.append(byte ^ key[i % len(key)])

    return bytes(encrypted)


def xor_decrypt(data, password):
    """XOR decryption with password (same as encryption)"""
    return xor_encrypt(data, password)


def caesar_cipher(text, shift):
    """Caesar cipher encryption"""
    result = ""

    for char in text:
        if char.isalpha():
            ascii_offset = 65 if char.isupper() else 97
            result += chr((ord(char) - ascii_offset + shift) % 26 + ascii_offset)
        else:
            result += char

    return result


def caesar_decipher(text, shift):
    """Caesar cipher decryption"""
    return caesar_cipher(text, -shift)


def password_protection():
    """Password protect files using ZIP encryption"""
    st.write("### Password Protection")

    uploaded_files = st.file_uploader(
        "Upload files to password protect",
        accept_multiple_files=True,
        key="password_protect"
    )

    if uploaded_files:
        st.write(f"**Selected {len(uploaded_files)} files for password protection:**")

        for file in uploaded_files:
            st.write(f"• {file.name} ({format_file_size(file.size)})")

        # Password protection options
        col1, col2 = st.columns(2)

        with col1:
            protection_method = st.selectbox(
                "Protection method:",
                ["ZIP with password", "Individual file encryption"]
            )

        with col2:
            password_option = st.selectbox(
                "Password option:",
                ["Enter custom password", "Generate random password"]
            )

        if password_option == "Enter custom password":
            password = st.text_input("Enter password:", type="password")
            confirm_password = st.text_input("Confirm password:", type="password")

            if password != confirm_password and confirm_password:
                st.error("Passwords do not match!")
                return

        else:
            password_length = st.slider("Password length:", 8, 32, 16)
            include_symbols = st.checkbox("Include symbols", value=True)

            if st.button("Generate Password"):
                password = generate_random_password(password_length, include_symbols)
                st.success(f"Generated password: `{password}`")
                st.warning("⚠️ Save this password! You'll need it to access your files.")
                st.session_state.generated_password = password

            password = st.session_state.get('generated_password', '')

        if password and st.button("Apply Password Protection"):
            try:
                if protection_method == "ZIP with password":
                    # Create password-protected ZIP
                    st.warning("Standard ZIP password protection requires additional libraries (pyminizip).")
                    st.info("Creating encrypted ZIP with basic protection...")

                    # Create a simple encrypted archive
                    protected_data = create_simple_protected_archive(uploaded_files, password)

                    st.download_button(
                        label="Download Protected Archive",
                        data=protected_data,
                        file_name="protected_files.enc",
                        mime="application/octet-stream"
                    )

                else:
                    # Individual file encryption
                    st.write("**Download individually encrypted files:**")

                    for file in uploaded_files:
                        encrypted_data = xor_encrypt(file.getvalue(), password)
                        encrypted_filename = f"{file.name}.encrypted"

                        st.download_button(
                            label=f"🔒 {encrypted_filename}",
                            data=encrypted_data,
                            file_name=encrypted_filename,
                            mime="application/octet-stream",
                            key=f"protected_{file.name}"
                        )

                st.success("Files protected successfully!")

            except Exception as e:
                st.error(f"Error protecting files: {str(e)}")


def generate_random_password(length, include_symbols):
    """Generate a random password"""
    characters = string.ascii_letters + string.digits
    if include_symbols:
        characters += "!@#$%^&*()_+-=[]{}|;:,.<>?"

    password = ''.join(secrets.choice(characters) for _ in range(length))
    return password


def create_simple_protected_archive(files, password):
    """Create a simple protected archive"""
    import json

    # Create archive structure
    archive = {
        'files': [],
        'metadata': {
            'created': str(pd.Timestamp.now()),
            'file_count': len(files)
        }
    }

    # Encrypt each file
    for file in files:
        encrypted_content = xor_encrypt(file.getvalue(), password)

        archive['files'].append({
            'name': file.name,
            'size': file.size,
            'content': base64.b64encode(encrypted_content).decode('utf-8')
        })

    # Convert to JSON and encrypt
    archive_json = json.dumps(archive)
    final_encrypted = xor_encrypt(archive_json.encode('utf-8'), password)

    return final_encrypted


def integrity_checker():
    """File integrity checking using checksums"""
    st.write("### File Integrity Checker")

    tab1, tab2 = st.tabs(["Generate Checksums", "Verify Integrity"])

    with tab1:
        st.write("**Generate File Checksums:**")

        uploaded_files = st.file_uploader(
            "Upload files to generate checksums",
            accept_multiple_files=True,
            key="checksum_generate"
        )

        if uploaded_files:
            hash_algorithms = st.multiselect(
                "Select hash algorithms:",
                ["MD5", "SHA1", "SHA256", "SHA512"],
                default=["MD5", "SHA256"]
            )

            if hash_algorithms and st.button("Generate Checksums"):
                checksums_data = []

                progress_bar = st.progress(0)
                status_text = st.empty()

                for i, file in enumerate(uploaded_files):
                    status_text.text(f"Processing {file.name}...")
                    progress_bar.progress((i + 1) / len(uploaded_files))

                    file_data = file.getvalue()
                    file_checksums = {'filename': file.name, 'size': len(file_data)}

                    for algorithm in hash_algorithms:
                        if algorithm == "MD5":
                            hash_value = hashlib.md5(file_data).hexdigest()
                        elif algorithm == "SHA1":
                            hash_value = hashlib.sha1(file_data).hexdigest()
                        elif algorithm == "SHA256":
                            hash_value = hashlib.sha256(file_data).hexdigest()
                        elif algorithm == "SHA512":
                            hash_value = hashlib.sha512(file_data).hexdigest()

                        file_checksums[algorithm.lower()] = hash_value

                    checksums_data.append(file_checksums)

                progress_bar.empty()
                status_text.empty()

                # Display results
                df = pd.DataFrame(checksums_data)
                st.dataframe(df, use_container_width=True)

                # Export checksums
                col1, col2 = st.columns(2)

                with col1:
                    # CSV export
                    csv_buffer = io.StringIO()
                    df.to_csv(csv_buffer, index=False)

                    st.download_button(
                        label="Download as CSV",
                        data=csv_buffer.getvalue(),
                        file_name="file_checksums.csv",
                        mime="text/csv"
                    )

                with col2:
                    # JSON export
                    import json
                    json_data = json.dumps(checksums_data, indent=2)

                    st.download_button(
                        label="Download as JSON",
                        data=json_data,
                        file_name="file_checksums.json",
                        mime="application/json"
                    )

                st.success(f"Generated checksums for {len(uploaded_files)} files!")

    with tab2:
        st.write("**Verify File Integrity:**")

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Upload files to verify:**")
            verify_files = st.file_uploader(
                "Files to verify",
                accept_multiple_files=True,
                key="verify_files"
            )

        with col2:
            st.write("**Upload checksum file:**")
            checksum_file = st.file_uploader(
                "Checksum file (CSV or JSON)",
                type=['csv', 'json'],
                key="checksum_file"
            )

        if verify_files and checksum_file:
            if st.button("Verify Integrity"):
                try:
                    # Load checksums
                    if checksum_file.name.endswith('.csv'):
                        import pandas as pd
                        checksums_df = pd.read_csv(checksum_file)
                        checksums_data = checksums_df.to_dict('records')
                    else:
                        import json
                        checksums_data = json.load(checksum_file)

                    # Create lookup dictionary
                    checksum_lookup = {item['filename']: item for item in checksums_data}

                    verification_results = []

                    for file in verify_files:
                        file_data = file.getvalue()
                        result = {
                            'filename': file.name,
                            'current_size': len(file_data),
                            'status': 'Unknown'
                        }

                        if file.name in checksum_lookup:
                            stored_info = checksum_lookup[file.name]

                            # Check size
                            if stored_info.get('size') != len(file_data):
                                result['status'] = 'Size Mismatch'
                                result['expected_size'] = stored_info.get('size')
                            else:
                                # Check hashes
                                integrity_ok = True

                                for hash_alg in ['md5', 'sha1', 'sha256', 'sha512']:
                                    if hash_alg in stored_info:
                                        if hash_alg == 'md5':
                                            current_hash = hashlib.md5(file_data).hexdigest()
                                        elif hash_alg == 'sha1':
                                            current_hash = hashlib.sha1(file_data).hexdigest()
                                        elif hash_alg == 'sha256':
                                            current_hash = hashlib.sha256(file_data).hexdigest()
                                        elif hash_alg == 'sha512':
                                            current_hash = hashlib.sha512(file_data).hexdigest()

                                        if current_hash != stored_info[hash_alg]:
                                            integrity_ok = False
                                            result['status'] = f'{hash_alg.upper()} Mismatch'
                                            break

                                if integrity_ok:
                                    result['status'] = 'Verified ✅'
                        else:
                            result['status'] = 'Not in checksum file'

                        verification_results.append(result)

                    # Display results
                    df_results = pd.DataFrame(verification_results)
                    st.dataframe(df_results, use_container_width=True)

                    # Summary
                    verified_count = sum(1 for r in verification_results if 'Verified' in r['status'])
                    failed_count = len(verification_results) - verified_count

                    col1, col2, col3 = st.columns(3)
                    with col1:
                        st.metric("Total Files", len(verification_results))
                    with col2:
                        st.metric("Verified", verified_count)
                    with col3:
                        st.metric("Failed", failed_count)

                    if failed_count == 0:
                        st.success("🎉 All files passed integrity verification!")
                    else:
                        st.warning(f"⚠️ {failed_count} files failed integrity verification!")

                except Exception as e:
                    st.error(f"Error verifying integrity: {str(e)}")


def secure_deletion():
    """Secure file deletion simulation"""
    st.write("### Secure File Deletion")

    st.warning("⚠️ This is a simulation of secure deletion for educational purposes.")
    st.info("In a real application, secure deletion would overwrite file data multiple times.")

    uploaded_files = st.file_uploader(
        "Upload files to securely delete",
        accept_multiple_files=True,
        key="secure_delete"
    )

    if uploaded_files:
        st.write(f"**Files selected for secure deletion ({len(uploaded_files)}):**")

        for file in uploaded_files:
            st.write(f"• {file.name} ({format_file_size(file.size)})")

        # Deletion options
        deletion_method = st.selectbox(
            "Deletion method:",
            [
                "Simple deletion (1 pass)",
                "DoD 5220.22-M (3 passes)",
                "Gutmann method (35 passes)",
                "Random overwrite (7 passes)"
            ]
        )

        # Security level explanation
        method_info = {
            "Simple deletion (1 pass)": "Single overwrite with zeros",
            "DoD 5220.22-M (3 passes)": "US Department of Defense standard",
            "Gutmann method (35 passes)": "Most thorough, 35 different patterns",
            "Random overwrite (7 passes)": "7 passes with random data"
        }

        st.info(f"**{deletion_method}:** {method_info[deletion_method]}")

        # Confirmation
        confirm_deletion = st.checkbox("I understand this will permanently delete the files")

        if confirm_deletion and st.button("🗑️ Perform Secure Deletion"):
            # Simulate secure deletion process
            progress_bar = st.progress(0)
            status_text = st.empty()

            passes_map = {
                "Simple deletion (1 pass)": 1,
                "DoD 5220.22-M (3 passes)": 3,
                "Gutmann method (35 passes)": 35,
                "Random overwrite (7 passes)": 7
            }

            total_passes = passes_map[deletion_method]
            total_operations = len(uploaded_files) * total_passes

            for file_idx, file in enumerate(uploaded_files):
                for pass_num in range(total_passes):
                    operation = file_idx * total_passes + pass_num + 1
                    progress = operation / total_operations

                    status_text.text(f"Pass {pass_num + 1}/{total_passes} - {file.name}")
                    progress_bar.progress(progress)

                    # Simulate processing time
                    import time
                    time.sleep(0.1)

            progress_bar.empty()
            status_text.empty()

            # Generate deletion report
            report_data = []

            for file in uploaded_files:
                report_data.append({
                    'Filename': file.name,
                    'Original Size': format_file_size(file.size),
                    'Method': deletion_method,
                    'Passes': total_passes,
                    'Status': 'Securely Deleted',
                    'Timestamp': pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')
                })

            # Display report
            st.success("🎉 Secure deletion completed!")

            df_report = pd.DataFrame(report_data)
            st.dataframe(df_report, use_container_width=True)

            # Download deletion report
            csv_buffer = io.StringIO()
            df_report.to_csv(csv_buffer, index=False)

            st.download_button(
                label="Download Deletion Report",
                data=csv_buffer.getvalue(),
                file_name="secure_deletion_report.csv",
                mime="text/csv"
            )


def digital_watermarking():
    """Add digital watermarks to images"""
    st.write("### Digital Watermarking")

    st.info("Add text or image watermarks to protect your images.")

    uploaded_image = st.file_uploader(
        "Upload image for watermarking",
        type=['png', 'jpg', 'jpeg'],
        key="watermark_image"
    )

    if uploaded_image is not None:
        try:
            from PIL import Image, ImageDraw, ImageFont

            image = Image.open(uploaded_image)

            # Display original image
            col1, col2 = st.columns(2)

            with col1:
                st.write("**Original Image:**")
                st.image(image, caption="Original", use_column_width=True)

            with col2:
                st.write("**Watermark Options:**")

                watermark_type = st.selectbox("Watermark type:", ["Text", "Image"])

                if watermark_type == "Text":
                    watermark_text = st.text_input("Watermark text:", value="© Confidential")

                    # Text options
                    font_size = st.slider("Font size:", 10, 100, 30)
                    opacity = st.slider("Opacity:", 0, 255, 128)

                    position = st.selectbox(
                        "Position:",
                        ["Bottom Right", "Bottom Left", "Top Right", "Top Left", "Center"]
                    )

                    text_color = st.selectbox("Text color:", ["White", "Black", "Red", "Blue"])

                    if st.button("Add Text Watermark"):
                        watermarked = add_text_watermark(
                            image, watermark_text, font_size, opacity, position, text_color
                        )

                        # Show result
                        st.write("**Watermarked Image:**")
                        st.image(watermarked, caption="With Watermark", use_column_width=True)

                        # Download option
                        img_buffer = io.BytesIO()
                        watermarked.save(img_buffer, format='PNG')
                        img_buffer.seek(0)

                        st.download_button(
                            label="Download Watermarked Image",
                            data=img_buffer.getvalue(),
                            file_name=f"watermarked_{uploaded_image.name}",
                            mime="image/png"
                        )

                else:
                    st.write("**Upload watermark image:**")
                    watermark_image = st.file_uploader(
                        "Watermark image (PNG recommended)",
                        type=['png', 'jpg', 'jpeg'],
                        key="watermark_overlay"
                    )

                    if watermark_image is not None:
                        overlay = Image.open(watermark_image)

                        # Overlay options
                        scale_percent = st.slider("Watermark size (%):", 5, 50, 20)
                        opacity = st.slider("Opacity:", 0, 255, 128)

                        position = st.selectbox(
                            "Position:",
                            ["Bottom Right", "Bottom Left", "Top Right", "Top Left", "Center"],
                            key="overlay_position"
                        )

                        if st.button("Add Image Watermark"):
                            watermarked = add_image_watermark(
                                image, overlay, scale_percent, opacity, position
                            )

                            # Show result
                            st.write("**Watermarked Image:**")
                            st.image(watermarked, caption="With Watermark", use_column_width=True)

                            # Download option
                            img_buffer = io.BytesIO()
                            watermarked.save(img_buffer, format='PNG')
                            img_buffer.seek(0)

                            st.download_button(
                                label="Download Watermarked Image",
                                data=img_buffer.getvalue(),
                                file_name=f"watermarked_{uploaded_image.name}",
                                mime="image/png"
                            )

        except Exception as e:
            st.error(f"Error processing image: {str(e)}")


def add_text_watermark(image, text, font_size, opacity, position, color):
    """Add text watermark to image"""
    from PIL import Image, ImageDraw, ImageFont

    # Create a copy of the image
    watermarked = image.copy().convert("RGBA")

    # Create overlay for text
    overlay = Image.new('RGBA', watermarked.size, (255, 255, 255, 0))
    draw = ImageDraw.Draw(overlay)

    # Try to use default font, fallback to built-in
    try:
        font = ImageFont.truetype("arial.ttf", font_size)
    except:
        font = ImageFont.load_default()

    # Color mapping
    color_map = {
        "White": (255, 255, 255, opacity),
        "Black": (0, 0, 0, opacity),
        "Red": (255, 0, 0, opacity),
        "Blue": (0, 0, 255, opacity)
    }

    text_color = color_map.get(color, (255, 255, 255, opacity))

    # Get text dimensions
    bbox = draw.textbbox((0, 0), text, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]

    # Calculate position
    width, height = watermarked.size

    if position == "Bottom Right":
        x = width - text_width - 20
        y = height - text_height - 20
    elif position == "Bottom Left":
        x = 20
        y = height - text_height - 20
    elif position == "Top Right":
        x = width - text_width - 20
        y = 20
    elif position == "Top Left":
        x = 20
        y = 20
    else:  # Center
        x = (width - text_width) // 2
        y = (height - text_height) // 2

    # Draw text
    draw.text((x, y), text, fill=text_color, font=font)

    # Composite the overlay onto the image
    watermarked = Image.alpha_composite(watermarked, overlay)

    return watermarked.convert("RGB")


def add_image_watermark(image, watermark, scale_percent, opacity, position):
    """Add image watermark to image"""
    from PIL import Image

    # Create a copy of the image
    watermarked = image.copy().convert("RGBA")

    # Resize watermark
    w_width, w_height = watermark.size
    new_width = int(w_width * scale_percent / 100)
    new_height = int(w_height * scale_percent / 100)

    watermark_resized = watermark.resize((new_width, new_height), Image.Resampling.LANCZOS)
    watermark_resized = watermark_resized.convert("RGBA")

    # Adjust opacity
    alpha = watermark_resized.split()[3] if watermark_resized.mode == "RGBA" else None
    if alpha:
        alpha = alpha.point(lambda p: p * opacity // 255)
        watermark_resized.putalpha(alpha)

    # Calculate position
    width, height = watermarked.size

    if position == "Bottom Right":
        x = width - new_width - 20
        y = height - new_height - 20
    elif position == "Bottom Left":
        x = 20
        y = height - new_height - 20
    elif position == "Top Right":
        x = width - new_width - 20
        y = 20
    elif position == "Top Left":
        x = 20
        y = 20
    else:  # Center
        x = (width - new_width) // 2
        y = (height - new_height) // 2

    # Paste watermark
    watermarked.paste(watermark_resized, (x, y), watermark_resized)

    return watermarked.convert("RGB")


def hash_tools():
    """Hash generator and verifier"""
    st.write("### Hash Generator/Verifier")

    tab1, tab2 = st.tabs(["Generate Hashes", "Verify Hash"])

    with tab1:
        st.write("**Generate File Hashes:**")

        uploaded_files = st.file_uploader(
            "Upload files to hash",
            accept_multiple_files=True,
            key="hash_generate"
        )

        if uploaded_files:
            # Hash algorithm selection
            algorithms = st.multiselect(
                "Select hash algorithms:",
                ["MD5", "SHA1", "SHA224", "SHA256", "SHA384", "SHA512"],
                default=["MD5", "SHA256"]
            )

            if algorithms and st.button("Generate Hashes"):
                hash_results = []

                progress_bar = st.progress(0)
                status_text = st.empty()

                for i, file in enumerate(uploaded_files):
                    status_text.text(f"Hashing {file.name}...")
                    progress_bar.progress((i + 1) / len(uploaded_files))

                    file_data = file.getvalue()
                    file_hashes = {
                        'filename': file.name,
                        'size': format_file_size(len(file_data))
                    }

                    for algorithm in algorithms:
                        hash_func = getattr(hashlib, algorithm.lower())
                        hash_value = hash_func(file_data).hexdigest()
                        file_hashes[algorithm] = hash_value

                    hash_results.append(file_hashes)

                progress_bar.empty()
                status_text.empty()

                # Display results
                df = pd.DataFrame(hash_results)
                st.dataframe(df, use_container_width=True)

                # Export options
                col1, col2 = st.columns(2)

                with col1:
                    csv_buffer = io.StringIO()
                    df.to_csv(csv_buffer, index=False)

                    st.download_button(
                        label="Download as CSV",
                        data=csv_buffer.getvalue(),
                        file_name="file_hashes.csv",
                        mime="text/csv"
                    )

                with col2:
                    import json
                    json_data = json.dumps(hash_results, indent=2)

                    st.download_button(
                        label="Download as JSON",
                        data=json_data,
                        file_name="file_hashes.json",
                        mime="application/json"
                    )

    with tab2:
        st.write("**Verify File Hash:**")

        verify_file = st.file_uploader("Upload file to verify", key="hash_verify")

        if verify_file is not None:
            col1, col2 = st.columns(2)

            with col1:
                algorithm = st.selectbox(
                    "Hash algorithm:",
                    ["MD5", "SHA1", "SHA224", "SHA256", "SHA384", "SHA512"]
                )

            with col2:
                expected_hash = st.text_input("Expected hash value:")

            if expected_hash and st.button("Verify Hash"):
                file_data = verify_file.getvalue()

                # Calculate hash
                hash_func = getattr(hashlib, algorithm.lower())
                calculated_hash = hash_func(file_data).hexdigest()

                # Display results
                st.write("**Verification Results:**")
                st.write(f"**File:** {verify_file.name}")
                st.write(f"**Algorithm:** {algorithm}")
                st.write(f"**Expected:** `{expected_hash.lower()}`")
                st.write(f"**Calculated:** `{calculated_hash}`")

                if calculated_hash == expected_hash.lower():
                    st.success("✅ Hash verification successful! File integrity confirmed.")
                else:
                    st.error("❌ Hash verification failed! File may be corrupted or modified.")

                # Additional info
                col1, col2 = st.columns(2)
                with col1:
                    st.metric("File Size", format_file_size(len(file_data)))
                with col2:
                    st.metric("Hash Length", f"{len(calculated_hash)} chars")


def format_file_size(size_bytes):
    """Format file size in human readable format"""
    if size_bytes == 0:
        return "0 B"

    size_names = ["B", "KB", "MB", "GB"]
    import math
    i = int(math.floor(math.log(size_bytes, 1024)))
    p = math.pow(1024, i)
    s = round(size_bytes / p, 2)

    return f"{s} {size_names[i]}"
