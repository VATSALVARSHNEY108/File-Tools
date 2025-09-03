import streamlit as st
import tempfile
import os
from pathlib import Path
import pandas as pd
import hashlib
import io
import json
from datetime import datetime
import mimetypes
import magic


def inspection_tools():
    """File format inspection and metadata tools interface"""

    st.subheader("🔍 Format Inspection & Metadata")

    # Tool selection
    tool_type = st.selectbox(
        "Select inspection tool:",
        [
            "File Type Analyzer",
            "File Signature Checker",
            "Image EXIF Viewer",
            "Document Properties Inspector",
            "Video Metadata Extractor",
            "Audio Metadata Viewer",
            "Archive Content Inspector"
        ]
    )

    if tool_type == "File Type Analyzer":
        file_type_analyzer()
    elif tool_type == "File Signature Checker":
        signature_checker()
    elif tool_type == "Image EXIF Viewer":
        image_exif_viewer()
    elif tool_type == "Document Properties Inspector":
        document_inspector()
    elif tool_type == "Video Metadata Extractor":
        video_metadata()
    elif tool_type == "Audio Metadata Viewer":
        audio_metadata()
    elif tool_type == "Archive Content Inspector":
        archive_inspector()


def file_type_analyzer():
    """Analyze file types and formats"""
    st.write("### File Type Analyzer")

    uploaded_files = st.file_uploader(
        "Upload files to analyze",
        accept_multiple_files=True,
        key="file_type_analyzer"
    )

    if uploaded_files:
        st.write(f"**Analyzing {len(uploaded_files)} files...**")

        analysis_results = []

        for file in uploaded_files:
            try:
                file_data = file.getvalue()

                # Basic file information
                file_info = {
                    'filename': file.name,
                    'size': len(file_data),
                    'size_formatted': format_file_size(len(file_data))
                }

                # File extension analysis
                file_path = Path(file.name)
                file_info['extension'] = file_path.suffix.lower()
                file_info['stem'] = file_path.stem

                # MIME type detection
                file_info['mime_type'] = file.type or "Unknown"

                # Try to detect MIME type from content
                try:
                    detected_mime = magic.from_buffer(file_data, mime=True)
                    file_info['detected_mime'] = detected_mime
                except:
                    file_info['detected_mime'] = "Could not detect"

                # File signature analysis
                file_info['signature'] = get_file_signature(file_data)
                file_info['signature_match'] = analyze_signature(file_data, file_info['extension'])

                # Content analysis
                file_info['is_text'] = is_text_file(file_data)
                file_info['is_binary'] = not file_info['is_text']

                # Security analysis
                file_info['potentially_executable'] = is_potentially_executable(file.name, file_data)
                file_info['compression_ratio'] = estimate_compression_ratio(file_data)

                # File hash for integrity
                file_info['md5'] = hashlib.md5(file_data).hexdigest()
                file_info['sha256'] = hashlib.sha256(file_data).hexdigest()

                analysis_results.append(file_info)

            except Exception as e:
                st.error(f"Error analyzing {file.name}: {str(e)}")

        if analysis_results:
            # Display results in expandable sections
            for result in analysis_results:
                with st.expander(f"📄 {result['filename']} ({result['size_formatted']})"):

                    col1, col2 = st.columns(2)

                    with col1:
                        st.write("**Basic Information:**")
                        st.write(f"• Extension: `{result['extension'] or 'None'}`")
                        st.write(f"• MIME Type: `{result['mime_type']}`")
                        st.write(f"• Detected MIME: `{result['detected_mime']}`")
                        st.write(f"• File Signature: `{result['signature']}`")

                        # Signature validation
                        if result['signature_match']:
                            st.success("✅ Signature matches extension")
                        else:
                            st.warning("⚠️ Signature doesn't match extension")

                    with col2:
                        st.write("**Content Analysis:**")
                        st.write(f"• Content Type: {'Text' if result['is_text'] else 'Binary'}")
                        st.write(f"• Compression Ratio: {result['compression_ratio']:.1f}%")

                        if result['potentially_executable']:
                            st.error("⚠️ Potentially executable file")
                        else:
                            st.success("✅ Safe file type")

                    # Hash information
                    st.write("**File Hashes:**")
                    st.code(f"MD5: {result['md5']}")
                    st.code(f"SHA256: {result['sha256']}")

                    # Recommendations
                    recommendations = generate_file_recommendations(result)
                    if recommendations:
                        st.write("**Recommendations:**")
                        for rec in recommendations:
                            st.info(rec)

            # Summary table
            st.write("**Analysis Summary:**")

            summary_data = []
            for result in analysis_results:
                summary_data.append({
                    'Filename': result['filename'],
                    'Extension': result['extension'] or 'None',
                    'Size': result['size_formatted'],
                    'MIME Type': result['mime_type'],
                    'Content': 'Text' if result['is_text'] else 'Binary',
                    'Signature Match': '✅' if result['signature_match'] else '⚠️',
                    'Safe': '✅' if not result['potentially_executable'] else '⚠️'
                })

            df = pd.DataFrame(summary_data)
            st.dataframe(df, use_container_width=True)

            # Export analysis results
            export_data = json.dumps(analysis_results, indent=2, default=str)

            st.download_button(
                label="Download Analysis Report (JSON)",
                data=export_data,
                file_name="file_analysis_report.json",
                mime="application/json"
            )


def get_file_signature(file_data):
    """Get file signature (magic numbers)"""
    if len(file_data) < 16:
        return "Too small"

    # Get first 16 bytes as hex
    signature = file_data[:16].hex().upper()
    return ' '.join(signature[i:i + 2] for i in range(0, min(32, len(signature)), 2))


def analyze_signature(file_data, extension):
    """Check if file signature matches extension"""
    if len(file_data) < 4:
        return False

    signatures = {
        '.pdf': [b'%PDF'],
        '.jpg': [b'\xFF\xD8\xFF'],
        '.jpeg': [b'\xFF\xD8\xFF'],
        '.png': [b'\x89PNG'],
        '.gif': [b'GIF87a', b'GIF89a'],
        '.zip': [b'PK\x03\x04', b'PK\x05\x06', b'PK\x07\x08'],
        '.rar': [b'Rar!\x1A\x07'],
        '.7z': [b'7z\xBC\xAF\x27\x1C'],
        '.mp3': [b'ID3', b'\xFF\xFB', b'\xFF\xF3', b'\xFF\xF2'],
        '.mp4': [b'ftyp'],
        '.avi': [b'RIFF'],
        '.exe': [b'MZ'],
        '.docx': [b'PK\x03\x04'],
        '.xlsx': [b'PK\x03\x04'],
        '.bmp': [b'BM'],
        '.ico': [b'\x00\x00\x01\x00'],
        '.tar': [b'ustar'],
        '.gz': [b'\x1F\x8B'],
        '.bz2': [b'BZ']
    }

    if extension not in signatures:
        return True  # Unknown extension, assume match

    for sig in signatures[extension]:
        if file_data.startswith(sig):
            return True
        # Special case for MP4 - check at offset 4
        if extension == '.mp4' and len(file_data) > 8 and file_data[4:8] == sig:
            return True

    return False


def is_text_file(file_data):
    """Check if file appears to be text"""
    if not file_data:
        return False

    # Check for null bytes (strong indicator of binary)
    if b'\x00' in file_data[:1024]:
        return False

    # Try to decode as UTF-8
    try:
        file_data[:1024].decode('utf-8')
        return True
    except UnicodeDecodeError:
        pass

    # Check for common text file patterns
    sample = file_data[:1024].lower()
    text_indicators = [b'<?xml', b'<!doctype', b'<html', b'#!/', b'# -*-']

    for indicator in text_indicators:
        if indicator in sample:
            return True

    return False


def is_potentially_executable(filename, file_data):
    """Check if file is potentially executable"""
    dangerous_extensions = {
        '.exe', '.bat', '.cmd', '.com', '.scr', '.pif', '.msi', '.dll',
        '.sh', '.bash', '.ps1', '.vbs', '.js', '.jar', '.app', '.dmg'
    }

    ext = Path(filename).suffix.lower()
    if ext in dangerous_extensions:
        return True

    # Check for executable signatures
    if file_data.startswith(b'MZ'):  # Windows PE
        return True
    if file_data.startswith(b'\x7fELF'):  # Linux ELF
        return True
    if file_data.startswith(b'#!/'):  # Shell script
        return True

    return False


def estimate_compression_ratio(file_data):
    """Estimate how well the file would compress"""
    import zlib

    if not file_data:
        return 0

    try:
        compressed = zlib.compress(file_data[:10240])  # Test first 10KB
        ratio = (1 - len(compressed) / min(len(file_data), 10240)) * 100
        return max(0, ratio)
    except:
        return 0


def generate_file_recommendations(file_info):
    """Generate recommendations based on file analysis"""
    recommendations = []

    # Size recommendations
    if file_info['size'] > 100 * 1024 * 1024:  # 100MB
        recommendations.append("📦 Large file - consider compression")

    # Security recommendations
    if file_info['potentially_executable']:
        recommendations.append("🚨 Potentially executable - scan for malware before running")

    # Signature mismatch
    if not file_info['signature_match']:
        recommendations.append("⚠️ File signature doesn't match extension - verify file integrity")

    # Compression recommendations
    if file_info['compression_ratio'] > 70:
        recommendations.append("📦 File has high compression potential")

    # Format recommendations
    if file_info['extension'] in ['.bmp', '.tiff']:
        recommendations.append("🖼️ Consider converting to PNG or JPEG for smaller size")

    return recommendations


def signature_checker():
    """File signature verification tool"""
    st.write("### File Signature Checker")

    uploaded_file = st.file_uploader("Upload file to check signature", key="signature_check")

    if uploaded_file is not None:
        file_data = uploaded_file.getvalue()

        # Display file info
        st.write(f"**File:** {uploaded_file.name}")
        st.write(f"**Size:** {format_file_size(len(file_data))}")

        # Get file signature
        signature = get_file_signature(file_data)

        col1, col2 = st.columns(2)

        with col1:
            st.write("**File Signature:**")
            st.code(signature)

            # Raw hex dump of first 64 bytes
            st.write("**Hex Dump (first 64 bytes):**")
            hex_dump = create_hex_dump(file_data[:64])
            st.code(hex_dump)

        with col2:
            st.write("**Signature Analysis:**")

            # Known signatures lookup
            known_signatures = get_known_signatures()
            matches = find_signature_matches(file_data, known_signatures)

            if matches:
                st.write("**Detected file types:**")
                for match in matches:
                    st.success(f"✅ {match['type']} - {match['description']}")
            else:
                st.warning("⚠️ No known signature matches found")

            # Extension consistency check
            file_ext = Path(uploaded_file.name).suffix.lower()
            signature_match = analyze_signature(file_data, file_ext)

            if file_ext:
                if signature_match:
                    st.success(f"✅ Signature matches extension {file_ext}")
                else:
                    st.error(f"❌ Signature doesn't match extension {file_ext}")
            else:
                st.info("ℹ️ No file extension to verify against")


def create_hex_dump(data):
    """Create a hex dump display"""
    lines = []
    for i in range(0, len(data), 16):
        chunk = data[i:i + 16]
        hex_part = ' '.join(f'{b:02X}' for b in chunk)
        ascii_part = ''.join(chr(b) if 32 <= b <= 126 else '.' for b in chunk)
        lines.append(f"{i:08X}: {hex_part:<48} |{ascii_part}|")
    return '\n'.join(lines)


def get_known_signatures():
    """Database of known file signatures"""
    return [
        {'signature': b'%PDF', 'type': 'PDF', 'description': 'Adobe PDF Document'},
        {'signature': b'\xFF\xD8\xFF', 'type': 'JPEG', 'description': 'JPEG Image'},
        {'signature': b'\x89PNG', 'type': 'PNG', 'description': 'PNG Image'},
        {'signature': b'GIF87a', 'type': 'GIF', 'description': 'GIF Image (87a)'},
        {'signature': b'GIF89a', 'type': 'GIF', 'description': 'GIF Image (89a)'},
        {'signature': b'PK\x03\x04', 'type': 'ZIP', 'description': 'ZIP Archive'},
        {'signature': b'Rar!\x1A\x07', 'type': 'RAR', 'description': 'WinRAR Archive'},
        {'signature': b'7z\xBC\xAF\x27\x1C', 'type': '7Z', 'description': '7-Zip Archive'},
        {'signature': b'MZ', 'type': 'EXE', 'description': 'Windows Executable'},
        {'signature': b'\x7fELF', 'type': 'ELF', 'description': 'Linux Executable'},
        {'signature': b'BM', 'type': 'BMP', 'description': 'Bitmap Image'},
        {'signature': b'RIFF', 'type': 'RIFF', 'description': 'RIFF Container (AVI/WAV)'},
        {'signature': b'ID3', 'type': 'MP3', 'description': 'MP3 Audio'},
        {'signature': b'\x00\x00\x01\x00', 'type': 'ICO', 'description': 'Windows Icon'},
        {'signature': b'<?xml', 'type': 'XML', 'description': 'XML Document'},
        {'signature': b'<!DOCTYPE', 'type': 'HTML', 'description': 'HTML Document'},
        {'signature': b'<html', 'type': 'HTML', 'description': 'HTML Document'},
    ]


def find_signature_matches(file_data, signatures):
    """Find matching signatures in file data"""
    matches = []

    for sig_info in signatures:
        if file_data.startswith(sig_info['signature']):
            matches.append(sig_info)

        # Special cases for signatures at different offsets
        if sig_info['type'] == 'MP4' and len(file_data) > 8:
            if file_data[4:8] == b'ftyp':
                matches.append({'type': 'MP4', 'description': 'MP4 Video'})

    return matches


def image_exif_viewer():
    """View and analyze image EXIF data"""
    st.write("### Image EXIF Viewer")

    uploaded_image = st.file_uploader(
        "Upload image file to view EXIF data",
        type=['jpg', 'jpeg', 'tiff', 'tif'],
        key="exif_viewer"
    )

    if uploaded_image is not None:
        try:
            from PIL import Image
            from PIL.ExifTags import TAGS, GPSTAGS

            image = Image.open(uploaded_image)

            # Display image info
            col1, col2 = st.columns([1, 1])

            with col1:
                st.write("**Image Preview:**")
                st.image(image, caption=uploaded_image.name, use_column_width=True)

            with col2:
                st.write("**Basic Information:**")
                st.write(f"• Format: {image.format}")
                st.write(f"• Size: {image.size[0]} × {image.size[1]} pixels")
                st.write(f"• Mode: {image.mode}")
                st.write(f"• File Size: {format_file_size(uploaded_image.size)}")

            # Extract EXIF data
            exif_data = image._getexif()

            if exif_data:
                st.write("**EXIF Data:**")

                # Process EXIF data
                processed_exif = {}
                gps_data = {}

                for tag_id, value in exif_data.items():
                    tag = TAGS.get(tag_id, tag_id)

                    # Handle GPS data separately
                    if tag == 'GPSInfo':
                        for gps_tag_id, gps_value in value.items():
                            gps_tag = GPSTAGS.get(gps_tag_id, gps_tag_id)
                            gps_data[gps_tag] = gps_value
                    else:
                        processed_exif[tag] = value

                # Display EXIF in categories
                tabs = st.tabs(["Camera Info", "Image Settings", "Date & Time", "GPS Data", "All EXIF"])

                with tabs[0]:  # Camera Info
                    camera_tags = ['Make', 'Model', 'LensModel', 'LensMake', 'Software']
                    display_exif_category(processed_exif, camera_tags, "Camera Information")

                with tabs[1]:  # Image Settings
                    settings_tags = ['ExposureTime', 'FNumber', 'ISO', 'FocalLength', 'Flash', 'WhiteBalance',
                                     'ColorSpace']
                    display_exif_category(processed_exif, settings_tags, "Image Settings")

                with tabs[2]:  # Date & Time
                    date_tags = ['DateTime', 'DateTimeOriginal', 'DateTimeDigitized']
                    display_exif_category(processed_exif, date_tags, "Date & Time Information")

                with tabs[3]:  # GPS Data
                    if gps_data:
                        st.write("**GPS Information:**")

                        # Extract coordinates if available
                        coords = extract_gps_coordinates(gps_data)
                        if coords:
                            st.success(f"📍 Location: {coords['lat']:.6f}, {coords['lon']:.6f}")
                            st.write(f"**Latitude:** {coords['lat']:.6f}°")
                            st.write(f"**Longitude:** {coords['lon']:.6f}°")

                            # Generate map link
                            map_url = f"https://www.google.com/maps?q={coords['lat']},{coords['lon']}"
                            st.markdown(f"[📍 View on Google Maps]({map_url})")

                        # All GPS data
                        for tag, value in gps_data.items():
                            st.write(f"• **{tag}:** {value}")
                    else:
                        st.info("No GPS data found in this image")

                with tabs[4]:  # All EXIF
                    st.write("**All EXIF Tags:**")

                    exif_df_data = []
                    for tag, value in processed_exif.items():
                        exif_df_data.append({
                            'Tag': tag,
                            'Value': str(value)[:100] + ('...' if len(str(value)) > 100 else '')
                        })

                    if exif_df_data:
                        df = pd.DataFrame(exif_df_data)
                        st.dataframe(df, use_container_width=True)

                # Export EXIF data
                col1, col2 = st.columns(2)

                with col1:
                    # JSON export
                    exif_export = {
                        'filename': uploaded_image.name,
                        'basic_info': {
                            'format': image.format,
                            'size': image.size,
                            'mode': image.mode
                        },
                        'exif_data': processed_exif,
                        'gps_data': gps_data
                    }

                    json_data = json.dumps(exif_export, indent=2, default=str)

                    st.download_button(
                        label="Download EXIF as JSON",
                        data=json_data,
                        file_name=f"exif_{Path(uploaded_image.name).stem}.json",
                        mime="application/json"
                    )

                with col2:
                    # CSV export
                    csv_data = []
                    for tag, value in processed_exif.items():
                        csv_data.append({'Tag': tag, 'Value': str(value)})

                    if csv_data:
                        df_csv = pd.DataFrame(csv_data)
                        csv_buffer = io.StringIO()
                        df_csv.to_csv(csv_buffer, index=False)

                        st.download_button(
                            label="Download EXIF as CSV",
                            data=csv_buffer.getvalue(),
                            file_name=f"exif_{Path(uploaded_image.name).stem}.csv",
                            mime="text/csv"
                        )

            else:
                st.info("No EXIF data found in this image")

        except Exception as e:
            st.error(f"Error processing image: {str(e)}")


def display_exif_category(exif_data, tags, category_name):
    """Display EXIF data for a specific category"""
    found_tags = {}

    for tag in tags:
        if tag in exif_data:
            found_tags[tag] = exif_data[tag]

    if found_tags:
        st.write(f"**{category_name}:**")
        for tag, value in found_tags.items():
            st.write(f"• **{tag}:** {value}")
    else:
        st.info(f"No {category_name.lower()} found")


def extract_gps_coordinates(gps_data):
    """Extract GPS coordinates from EXIF GPS data"""
    try:
        lat_ref = gps_data.get('GPSLatitudeRef')
        lat_coords = gps_data.get('GPSLatitude')
        lon_ref = gps_data.get('GPSLongitudeRef')
        lon_coords = gps_data.get('GPSLongitude')

        if lat_coords and lon_coords and lat_ref and lon_ref:
            # Convert DMS to decimal degrees
            lat = convert_dms_to_decimal(lat_coords)
            lon = convert_dms_to_decimal(lon_coords)

            # Apply hemisphere
            if lat_ref == 'S':
                lat = -lat
            if lon_ref == 'W':
                lon = -lon

            return {'lat': lat, 'lon': lon}

    except Exception:
        pass

    return None


def convert_dms_to_decimal(dms):
    """Convert degrees, minutes, seconds to decimal degrees"""
    degrees, minutes, seconds = dms
    return float(degrees) + float(minutes) / 60 + float(seconds) / 3600


def document_inspector():
    """Inspect document properties and metadata"""
    st.write("### Document Properties Inspector")

    uploaded_doc = st.file_uploader(
        "Upload document to inspect",
        type=['pdf', 'docx', 'xlsx', 'pptx'],
        key="doc_inspector"
    )

    if uploaded_doc is not None:
        file_ext = Path(uploaded_doc.name).suffix.lower()

        st.write(f"**Document:** {uploaded_doc.name}")
        st.write(f"**Size:** {format_file_size(uploaded_doc.size)}")
        st.write(f"**Type:** {file_ext.upper()}")

        try:
            if file_ext == '.pdf':
                inspect_pdf_properties(uploaded_doc)
            elif file_ext in ['.docx', '.xlsx', '.pptx']:
                inspect_office_properties(uploaded_doc)
            else:
                st.warning("Document type not supported for detailed inspection")

        except Exception as e:
            st.error(f"Error inspecting document: {str(e)}")


def inspect_pdf_properties(pdf_file):
    """Inspect PDF document properties"""
    st.write("**PDF Properties:**")

    st.warning("PDF inspection requires PyPDF2 or PyMuPDF library")
    st.info("Basic PDF analysis would include:")

    # Mock PDF properties for demonstration
    basic_info = {
        "File Size": format_file_size(pdf_file.size),
        "PDF Version": "Unknown (requires PDF library)",
        "Pages": "Unknown (requires PDF library)",
        "Creator": "Unknown (requires PDF library)",
        "Producer": "Unknown (requires PDF library)",
        "Creation Date": "Unknown (requires PDF library)",
        "Modification Date": "Unknown (requires PDF library)",
        "Security": "Unknown (requires PDF library)"
    }

    for key, value in basic_info.items():
        st.write(f"• **{key}:** {value}")


def inspect_office_properties(office_file):
    """Inspect Office document properties"""
    st.write("**Office Document Properties:**")

    # Basic file analysis
    try:
        import zipfile

        # Office documents are ZIP files
        with zipfile.ZipFile(office_file, 'r') as zf:
            file_list = zf.namelist()

            st.write("**Document Structure:**")
            st.write(f"• Total files: {len(file_list)}")

            # Look for properties files
            props_files = [f for f in file_list if 'props' in f.lower() or 'core' in f.lower()]
            if props_files:
                st.write("**Property files found:**")
                for prop_file in props_files:
                    st.write(f"• {prop_file}")

            # Document type specific analysis
            if 'word/' in str(file_list):
                st.info("📄 Word Document detected")
            elif 'xl/' in str(file_list):
                st.info("📊 Excel Workbook detected")
            elif 'ppt/' in str(file_list):
                st.info("📽️ PowerPoint Presentation detected")

            # Media files
            media_files = [f for f in file_list if
                           any(ext in f.lower() for ext in ['.jpg', '.png', '.gif', '.wmv', '.mp4'])]
            if media_files:
                st.write(f"**Embedded media:** {len(media_files)} files")
                for media in media_files[:10]:  # Show first 10
                    st.write(f"• {media}")

    except Exception as e:
        st.error(f"Error analyzing Office document structure: {str(e)}")


def video_metadata():
    """Extract video file metadata"""
    st.write("### Video Metadata Extractor")

    uploaded_video = st.file_uploader(
        "Upload video file",
        type=['mp4', 'avi', 'mkv', 'mov', 'wmv', 'flv'],
        key="video_metadata"
    )

    if uploaded_video is not None:
        st.write(f"**Video:** {uploaded_video.name}")
        st.write(f"**Size:** {format_file_size(uploaded_video.size)}")

        # Basic video information
        st.warning("Video metadata extraction requires ffmpeg/ffprobe or similar tools")

        # Mock video metadata
        mock_metadata = {
            "Container Format": Path(uploaded_video.name).suffix.upper(),
            "Duration": "Unknown (requires video library)",
            "Resolution": "Unknown (requires video library)",
            "Frame Rate": "Unknown (requires video library)",
            "Video Codec": "Unknown (requires video library)",
            "Audio Codec": "Unknown (requires video library)",
            "Bitrate": "Unknown (requires video library)",
            "Creation Date": "Unknown (requires video library)"
        }

        st.write("**Video Properties:**")
        for key, value in mock_metadata.items():
            st.write(f"• **{key}:** {value}")

        st.info("To extract detailed video metadata, install moviepy or ffmpeg-python libraries")


def audio_metadata():
    """Extract audio file metadata"""
    st.write("### Audio Metadata Viewer")

    uploaded_audio = st.file_uploader(
        "Upload audio file",
        type=['mp3', 'wav', 'flac', 'ogg', 'm4a'],
        key="audio_metadata"
    )

    if uploaded_audio is not None:
        st.write(f"**Audio:** {uploaded_audio.name}")
        st.write(f"**Size:** {format_file_size(uploaded_audio.size)}")

        try:
            # Try to extract basic audio metadata
            st.warning("Audio metadata extraction requires mutagen or similar library")

            # Mock audio metadata
            mock_metadata = {
                "Format": Path(uploaded_audio.name).suffix.upper(),
                "Duration": "Unknown (requires audio library)",
                "Bitrate": "Unknown (requires audio library)",
                "Sample Rate": "Unknown (requires audio library)",
                "Channels": "Unknown (requires audio library)",
                "Title": "Unknown (requires audio library)",
                "Artist": "Unknown (requires audio library)",
                "Album": "Unknown (requires audio library)",
                "Year": "Unknown (requires audio library)"
            }

            st.write("**Audio Properties:**")
            for key, value in mock_metadata.items():
                st.write(f"• **{key}:** {value}")

            st.info("To extract detailed audio metadata, install mutagen library")

        except Exception as e:
            st.error(f"Error processing audio file: {str(e)}")


def archive_inspector():
    """Inspect archive contents and structure"""
    st.write("### Archive Content Inspector")

    uploaded_archive = st.file_uploader(
        "Upload archive file",
        type=['zip', 'rar', '7z', 'tar', 'gz'],
        key="archive_inspector"
    )

    if uploaded_archive is not None:
        file_ext = Path(uploaded_archive.name).suffix.lower()

        st.write(f"**Archive:** {uploaded_archive.name}")
        st.write(f"**Size:** {format_file_size(uploaded_archive.size)}")
        st.write(f"**Type:** {file_ext.upper()}")

        try:
            if file_ext == '.zip':
                inspect_zip_archive(uploaded_archive)
            else:
                st.warning(f"{file_ext.upper()} inspection requires additional libraries")
                st.info("Currently only ZIP files are fully supported")

        except Exception as e:
            st.error(f"Error inspecting archive: {str(e)}")


def inspect_zip_archive(zip_file):
    """Detailed ZIP archive inspection"""
    import zipfile

    try:
        with zipfile.ZipFile(zip_file, 'r') as zf:
            file_infos = zf.infolist()

            # Archive statistics
            total_files = len([f for f in file_infos if not f.filename.endswith('/')])
            total_dirs = len([f for f in file_infos if f.filename.endswith('/')])
            total_uncompressed = sum(f.file_size for f in file_infos)
            total_compressed = sum(f.compress_size for f in file_infos)

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Files", total_files)
            with col2:
                st.metric("Directories", total_dirs)
            with col3:
                st.metric("Uncompressed", format_file_size(total_uncompressed))
            with col4:
                compression_ratio = (1 - total_compressed / total_uncompressed) * 100 if total_uncompressed > 0 else 0
                st.metric("Compression", f"{compression_ratio:.1f}%")

            # File listing
            st.write("**Archive Contents:**")

            # Create detailed file list
            file_data = []
            for info in file_infos:
                if not info.filename.endswith('/'):  # Skip directories
                    file_data.append({
                        'Path': info.filename,
                        'Size': format_file_size(info.file_size),
                        'Compressed': format_file_size(info.compress_size),
                        'Ratio': f"{(1 - info.compress_size / info.file_size) * 100:.1f}%" if info.file_size > 0 else "0%",
                        'Modified': f"{info.date_time[0]}-{info.date_time[1]:02d}-{info.date_time[2]:02d}",
                        'CRC32': f"{info.CRC:08X}"
                    })

            if file_data:
                df = pd.DataFrame(file_data)
                st.dataframe(df, use_container_width=True)

                # Export file listing
                csv_buffer = io.StringIO()
                df.to_csv(csv_buffer, index=False)

                st.download_button(
                    label="Download File Listing",
                    data=csv_buffer.getvalue(),
                    file_name=f"archive_contents_{Path(zip_file.name).stem}.csv",
                    mime="text/csv"
                )

            # Directory structure
            with st.expander("📁 Directory Structure"):
                directories = set()
                for info in file_infos:
                    path_parts = info.filename.split('/')
                    for i in range(len(path_parts)):
                        if i > 0:
                            dir_path = '/'.join(path_parts[:i])
                            if dir_path:
                                directories.add(dir_path)

                st.write("**Directory tree:**")
                for directory in sorted(directories):
                    level = directory.count('/')
                    indent = "  " * level
                    folder_name = directory.split('/')[-1]
                    st.write(f"{indent}📁 {folder_name}")

    except zipfile.BadZipFile:
        st.error("Invalid or corrupted ZIP file")
    except Exception as e:
        st.error(f"Error reading ZIP file: {str(e)}")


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
