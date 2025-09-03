import streamlit as st
import tempfile
import os
from pathlib import Path
import pandas as pd
import io
import json
import base64
from PIL import Image


def viewer_tools():
    """File preview and viewing tools interface"""

    st.subheader("👀 File Preview & Viewing")

    # Tool selection
    tool_type = st.selectbox(
        "Select viewer tool:",
        [
            "Universal File Viewer",
            "Image Gallery",
            "Document Viewer",
            "Text File Viewer",
            "Data File Viewer",
            "Code Viewer",
            "3D Model Viewer",
            "Audio/Video Player"
        ]
    )

    if tool_type == "Universal File Viewer":
        universal_viewer()
    elif tool_type == "Image Gallery":
        image_gallery()
    elif tool_type == "Document Viewer":
        document_viewer()
    elif tool_type == "Text File Viewer":
        text_viewer()
    elif tool_type == "Data File Viewer":
        data_viewer()
    elif tool_type == "Code Viewer":
        code_viewer()
    elif tool_type == "3D Model Viewer":
        model_3d_viewer()
    elif tool_type == "Audio/Video Player":
        media_player()


def universal_viewer():
    """Universal file viewer that detects file type and shows appropriate preview"""
    st.write("### Universal File Viewer")

    uploaded_file = st.file_uploader(
        "Upload any file to preview",
        key="universal_viewer"
    )

    if uploaded_file is not None:
        # File information
        file_info_display(uploaded_file)

        # Determine file type and show appropriate viewer
        file_ext = Path(uploaded_file.name).suffix.lower()
        file_type = uploaded_file.type or ""

        st.markdown("---")

        # Route to appropriate viewer
        if file_type.startswith('image/') or file_ext in ['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp']:
            view_image_file(uploaded_file)

        elif file_type.startswith('text/') or file_ext in ['.txt', '.md', '.csv', '.json', '.xml', '.html', '.css',
                                                           '.js', '.py', '.java', '.cpp', '.c', '.h']:
            view_text_file(uploaded_file)

        elif file_ext in ['.pdf']:
            view_pdf_file(uploaded_file)

        elif file_ext in ['.xlsx', '.xls', '.csv']:
            view_data_file(uploaded_file)

        elif file_ext in ['.docx']:
            view_document_file(uploaded_file)

        elif file_ext in ['.zip', '.rar', '.7z']:
            view_archive_file(uploaded_file)

        elif file_type.startswith('audio/') or file_ext in ['.mp3', '.wav', '.ogg', '.m4a']:
            view_audio_file(uploaded_file)

        elif file_type.startswith('video/') or file_ext in ['.mp4', '.avi', '.mkv', '.mov']:
            view_video_file(uploaded_file)

        else:
            view_generic_file(uploaded_file)


def file_info_display(uploaded_file):
    """Display basic file information"""
    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric("Filename", uploaded_file.name)
    with col2:
        st.metric("Size", format_file_size(uploaded_file.size))
    with col3:
        st.metric("Type", uploaded_file.type or "Unknown")
    with col4:
        file_ext = Path(uploaded_file.name).suffix.lower()
        st.metric("Extension", file_ext or "None")


def view_image_file(uploaded_file):
    """View image files with details"""
    st.write("**🖼️ Image Viewer**")

    try:
        image = Image.open(uploaded_file)

        col1, col2 = st.columns([2, 1])

        with col1:
            st.image(image, caption=uploaded_file.name, use_column_width=True)

        with col2:
            st.write("**Image Information:**")
            st.write(f"• Format: {image.format}")
            st.write(f"• Dimensions: {image.size[0]} × {image.size[1]} px")
            st.write(f"• Mode: {image.mode}")

            # Color palette for palette images
            if hasattr(image, 'palette') and image.palette:
                st.write(f"• Colors: {len(image.palette.colors)} (palette)")

            # Animation info for GIFs
            if hasattr(image, 'is_animated') and image.is_animated:
                st.write(f"• Animated: Yes ({getattr(image, 'n_frames', 'unknown')} frames)")

        # Image operations
        with st.expander("🔧 Image Operations"):
            col1, col2 = st.columns(2)

            with col1:
                if st.button("Show Image Info"):
                    show_detailed_image_info(image, uploaded_file)

            with col2:
                if st.button("Show Color Analysis"):
                    analyze_image_colors(image)

    except Exception as e:
        st.error(f"Error displaying image: {str(e)}")


def show_detailed_image_info(image, uploaded_file):
    """Show detailed image information"""
    info_data = {
        "Property": ["Filename", "Format", "Mode", "Size", "Width", "Height", "File Size"],
        "Value": [
            uploaded_file.name,
            image.format or "Unknown",
            image.mode,
            f"{image.size[0]} × {image.size[1]}",
            f"{image.size[0]} px",
            f"{image.size[1]} px",
            format_file_size(uploaded_file.size)
        ]
    }

    df = pd.DataFrame(info_data)
    st.dataframe(df, use_container_width=True)


def analyze_image_colors(image):
    """Analyze image color composition"""
    try:
        # Convert to RGB if needed
        if image.mode != 'RGB':
            image = image.convert('RGB')

        # Get dominant colors
        colors = image.getcolors(maxcolors=256 * 256 * 256)
        if colors:
            # Sort by frequency
            colors.sort(reverse=True)

            st.write("**Top 10 Colors:**")

            for i, (count, color) in enumerate(colors[:10]):
                percentage = (count / (image.size[0] * image.size[1])) * 100
                rgb_str = f"RGB({color[0]}, {color[1]}, {color[2]})"
                hex_str = f"#{color[0]:02X}{color[1]:02X}{color[2]:02X}"

                col1, col2, col3 = st.columns([1, 2, 1])
                with col1:
                    # Create color swatch
                    st.markdown(
                        f'<div style="width:30px;height:30px;background-color:{hex_str};border:1px solid #ccc;display:inline-block;"></div>',
                        unsafe_allow_html=True)
                with col2:
                    st.write(f"{rgb_str} / {hex_str}")
                with col3:
                    st.write(f"{percentage:.1f}%")

    except Exception as e:
        st.error(f"Error analyzing colors: {str(e)}")


def view_text_file(uploaded_file):
    """View text files with syntax highlighting"""
    st.write("**📝 Text Viewer**")

    try:
        # Try different encodings
        encodings = ['utf-8', 'latin-1', 'cp1252', 'ascii']
        content = None
        used_encoding = None

        for encoding in encodings:
            try:
                content = uploaded_file.getvalue().decode(encoding)
                used_encoding = encoding
                break
            except UnicodeDecodeError:
                continue

        if content is None:
            st.error("Could not decode file with common text encodings")
            return

        # File statistics
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Lines", len(content.split('\n')))
        with col2:
            st.metric("Words", len(content.split()))
        with col3:
            st.metric("Characters", len(content))
        with col4:
            st.metric("Encoding", used_encoding)

        # Detect file type for syntax highlighting
        file_ext = Path(uploaded_file.name).suffix.lower()
        language_map = {
            '.py': 'python',
            '.js': 'javascript',
            '.html': 'html',
            '.css': 'css',
            '.json': 'json',
            '.xml': 'xml',
            '.md': 'markdown',
            '.sql': 'sql',
            '.java': 'java',
            '.cpp': 'cpp',
            '.c': 'c',
            '.h': 'c',
            '.csv': 'csv'
        }

        language = language_map.get(file_ext, 'text')

        # Display options
        col1, col2 = st.columns(2)

        with col1:
            show_line_numbers = st.checkbox("Show line numbers", value=True)
        with col2:
            wrap_lines = st.checkbox("Wrap long lines", value=True)

        # Display content
        if show_line_numbers:
            lines = content.split('\n')
            numbered_content = '\n'.join(f"{i + 1:4d}: {line}" for i, line in enumerate(lines))
            st.code(numbered_content, language=language)
        else:
            st.code(content, language=language)

        # Text analysis
        with st.expander("📊 Text Analysis"):
            analyze_text_content(content)

        # Search functionality
        with st.expander("🔍 Search Text"):
            search_term = st.text_input("Search for:")
            if search_term:
                search_text(content, search_term)

    except Exception as e:
        st.error(f"Error displaying text file: {str(e)}")


def analyze_text_content(content):
    """Analyze text content"""
    import re

    lines = content.split('\n')
    words = content.split()

    analysis = {
        "Total Lines": len(lines),
        "Non-empty Lines": len([line for line in lines if line.strip()]),
        "Total Words": len(words),
        "Unique Words": len(set(word.lower() for word in words)),
        "Characters": len(content),
        "Characters (no spaces)": len(content.replace(' ', '')),
        "Paragraphs": len([p for p in content.split('\n\n') if p.strip()]),
        "Sentences": len(re.findall(r'[.!?]+', content))
    }

    for key, value in analysis.items():
        st.write(f"• **{key}:** {value}")


def search_text(content, search_term):
    """Search for text in content"""
    import re

    lines = content.split('\n')
    matches = []

    for i, line in enumerate(lines):
        if search_term.lower() in line.lower():
            matches.append((i + 1, line.strip()))

    if matches:
        st.write(f"**Found {len(matches)} matches:**")

        for line_num, line in matches[:20]:  # Show first 20 matches
            # Highlight search term
            highlighted = re.sub(
                f'({re.escape(search_term)})',
                r'**\1**',
                line,
                flags=re.IGNORECASE
            )
            st.write(f"Line {line_num}: {highlighted}")

        if len(matches) > 20:
            st.info(f"... and {len(matches) - 20} more matches")
    else:
        st.info("No matches found")


def view_pdf_file(uploaded_file):
    """View PDF files"""
    st.write("**📄 PDF Viewer**")

    st.info("PDF viewing requires additional libraries (PyPDF2, pdfplumber, or pdf2image)")

    # Basic PDF information
    st.write("**PDF Information:**")
    st.write(f"• Filename: {uploaded_file.name}")
    st.write(f"• Size: {format_file_size(uploaded_file.size)}")

    # PDF viewer placeholder
    st.warning("Install PyPDF2 or pdfplumber for PDF text extraction")
    st.warning("Install pdf2image for PDF page rendering")

    # Basic PDF operations
    col1, col2 = st.columns(2)

    with col1:
        if st.button("Extract Text (requires PyPDF2)"):
            st.info("Would extract text from PDF pages")

    with col2:
        if st.button("Show Page Images (requires pdf2image)"):
            st.info("Would render PDF pages as images")


def view_data_file(uploaded_file):
    """View data files (CSV, Excel)"""
    st.write("**📊 Data Viewer**")

    try:
        file_ext = Path(uploaded_file.name).suffix.lower()

        if file_ext == '.csv':
            # CSV file
            df = pd.read_csv(uploaded_file)
        elif file_ext in ['.xlsx', '.xls']:
            # Excel file
            df = pd.read_excel(uploaded_file)
        else:
            st.error("Unsupported data file format")
            return

        # Data information
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Rows", len(df))
        with col2:
            st.metric("Columns", len(df.columns))
        with col3:
            st.metric("Memory Usage", f"{df.memory_usage().sum()} bytes")
        with col4:
            st.metric("Data Types", len(df.dtypes.unique()))

        # Display options
        col1, col2 = st.columns(2)

        with col1:
            show_rows = st.selectbox("Rows to display:", [10, 25, 50, 100, "All"])
        with col2:
            show_info = st.checkbox("Show column info", value=True)

        # Display data
        if show_rows == "All":
            display_df = df
        else:
            display_df = df.head(show_rows)

        st.dataframe(display_df, use_container_width=True)

        # Column information
        if show_info:
            with st.expander("📋 Column Information"):
                col_info = []
                for col in df.columns:
                    col_info.append({
                        'Column': col,
                        'Type': str(df[col].dtype),
                        'Non-Null': df[col].count(),
                        'Null': df[col].isnull().sum(),
                        'Unique': df[col].nunique()
                    })

                col_df = pd.DataFrame(col_info)
                st.dataframe(col_df, use_container_width=True)

        # Data analysis
        with st.expander("📈 Data Analysis"):
            st.write("**Data Description:**")
            st.dataframe(df.describe(include='all'))

            # Missing values heatmap
            if df.isnull().sum().sum() > 0:
                st.write("**Missing Values:**")
                missing_data = df.isnull().sum()
                missing_df = pd.DataFrame({
                    'Column': missing_data.index,
                    'Missing Count': missing_data.values,
                    'Missing %': (missing_data.values / len(df) * 100).round(2)
                })
                missing_df = missing_df[missing_df['Missing Count'] > 0]
                st.dataframe(missing_df)

    except Exception as e:
        st.error(f"Error viewing data file: {str(e)}")


def view_document_file(uploaded_file):
    """View document files (Word, etc.)"""
    st.write("**📄 Document Viewer**")

    file_ext = Path(uploaded_file.name).suffix.lower()

    if file_ext == '.docx':
        st.info("Word document viewing requires python-docx library")

        # Basic document information
        st.write("**Document Information:**")
        st.write(f"• Filename: {uploaded_file.name}")
        st.write(f"• Size: {format_file_size(uploaded_file.size)}")

        # Try to extract basic structure from ZIP
        try:
            import zipfile

            with zipfile.ZipFile(uploaded_file, 'r') as zf:
                files = zf.namelist()

                st.write("**Document Structure:**")
                for file in files[:10]:  # Show first 10 files
                    st.write(f"• {file}")

                if len(files) > 10:
                    st.write(f"... and {len(files) - 10} more files")

        except Exception as e:
            st.error(f"Error analyzing document structure: {str(e)}")

    else:
        st.warning(f"Document type {file_ext} not supported")


def view_archive_file(uploaded_file):
    """View archive files"""
    st.write("**📦 Archive Viewer**")

    file_ext = Path(uploaded_file.name).suffix.lower()

    if file_ext == '.zip':
        try:
            import zipfile

            with zipfile.ZipFile(uploaded_file, 'r') as zf:
                files = zf.infolist()

                # Archive statistics
                total_files = len([f for f in files if not f.filename.endswith('/')])
                total_size = sum(f.file_size for f in files)
                compressed_size = sum(f.compress_size for f in files)

                col1, col2, col3 = st.columns(3)

                with col1:
                    st.metric("Files", total_files)
                with col2:
                    st.metric("Uncompressed", format_file_size(total_size))
                with col3:
                    compression_ratio = (1 - compressed_size / total_size) * 100 if total_size > 0 else 0
                    st.metric("Compression", f"{compression_ratio:.1f}%")

                # File listing
                st.write("**Archive Contents:**")

                file_data = []
                for info in files:
                    if not info.filename.endswith('/'):
                        file_data.append({
                            'Name': info.filename,
                            'Size': format_file_size(info.file_size),
                            'Compressed': format_file_size(info.compress_size),
                            'Date': f"{info.date_time[0]}-{info.date_time[1]:02d}-{info.date_time[2]:02d}"
                        })

                if file_data:
                    df = pd.DataFrame(file_data)
                    st.dataframe(df, use_container_width=True)

        except zipfile.BadZipFile:
            st.error("Invalid or corrupted ZIP file")
        except Exception as e:
            st.error(f"Error reading ZIP file: {str(e)}")

    else:
        st.warning(f"Archive type {file_ext} requires additional libraries")


def view_audio_file(uploaded_file):
    """View audio files"""
    st.write("**🎵 Audio Player**")

    # Basic audio information
    st.write("**Audio Information:**")
    st.write(f"• Filename: {uploaded_file.name}")
    st.write(f"• Size: {format_file_size(uploaded_file.size)}")
    st.write(f"• Format: {Path(uploaded_file.name).suffix.upper()}")

    # Audio player
    try:
        if uploaded_file.type and uploaded_file.type.startswith('audio/'):
            st.audio(uploaded_file.getvalue(), format=uploaded_file.type)
        else:
            # Try to determine format from extension
            file_ext = Path(uploaded_file.name).suffix.lower()
            format_map = {
                '.mp3': 'audio/mpeg',
                '.wav': 'audio/wav',
                '.ogg': 'audio/ogg',
                '.m4a': 'audio/mp4'
            }

            audio_format = format_map.get(file_ext, 'audio/mpeg')
            st.audio(uploaded_file.getvalue(), format=audio_format)

    except Exception as e:
        st.error(f"Error playing audio: {str(e)}")

    # Audio metadata placeholder
    st.info("Install mutagen library for detailed audio metadata extraction")


def view_video_file(uploaded_file):
    """View video files"""
    st.write("**🎬 Video Player**")

    # Basic video information
    st.write("**Video Information:**")
    st.write(f"• Filename: {uploaded_file.name}")
    st.write(f"• Size: {format_file_size(uploaded_file.size)}")
    st.write(f"• Format: {Path(uploaded_file.name).suffix.upper()}")

    # Video player
    try:
        if uploaded_file.type and uploaded_file.type.startswith('video/'):
            st.video(uploaded_file.getvalue())
        else:
            # Try common video format
            st.video(uploaded_file.getvalue())

    except Exception as e:
        st.error(f"Error playing video: {str(e)}")

    # Video metadata placeholder
    st.info("Install moviepy or ffmpeg-python for detailed video metadata extraction")


def view_generic_file(uploaded_file):
    """View generic/unknown files"""
    st.write("**📄 Generic File Viewer**")

    # Basic file information
    st.write("**File Information:**")
    st.write(f"• Filename: {uploaded_file.name}")
    st.write(f"• Size: {format_file_size(uploaded_file.size)}")
    st.write(f"• MIME Type: {uploaded_file.type or 'Unknown'}")

    # Hex dump for binary files
    file_data = uploaded_file.getvalue()

    with st.expander("🔍 Hex Dump (first 256 bytes)"):
        hex_dump = create_hex_dump(file_data[:256])
        st.code(hex_dump)

    # Try to display as text if possible
    with st.expander("📝 Text Preview (if applicable)"):
        try:
            text_content = file_data[:1024].decode('utf-8', errors='replace')
            st.text(text_content)
        except Exception:
            st.error("File does not appear to contain readable text")


def create_hex_dump(data):
    """Create a hex dump display"""
    lines = []
    for i in range(0, len(data), 16):
        chunk = data[i:i + 16]
        hex_part = ' '.join(f'{b:02X}' for b in chunk)
        ascii_part = ''.join(chr(b) if 32 <= b <= 126 else '.' for b in chunk)
        lines.append(f"{i:08X}: {hex_part:<48} |{ascii_part}|")
    return '\n'.join(lines)


def image_gallery():
    """Image gallery viewer for multiple images"""
    st.write("### Image Gallery")

    uploaded_images = st.file_uploader(
        "Upload multiple images for gallery view",
        type=['jpg', 'jpeg', 'png', 'gif', 'bmp', 'webp'],
        accept_multiple_files=True,
        key="image_gallery"
    )

    if uploaded_images:
        st.write(f"**Gallery: {len(uploaded_images)} images**")

        # Gallery options
        col1, col2, col3 = st.columns(3)

        with col1:
            columns = st.selectbox("Columns:", [2, 3, 4, 5], index=1)
        with col2:
            show_info = st.checkbox("Show image info", value=True)
        with col3:
            sort_by = st.selectbox("Sort by:", ["Name", "Size", "Upload order"])

        # Sort images
        if sort_by == "Size":
            uploaded_images = sorted(uploaded_images, key=lambda x: x.size, reverse=True)
        elif sort_by == "Name":
            uploaded_images = sorted(uploaded_images, key=lambda x: x.name)

        # Display gallery
        for i in range(0, len(uploaded_images), columns):
            cols = st.columns(columns)

            for j, col in enumerate(cols):
                if i + j < len(uploaded_images):
                    image_file = uploaded_images[i + j]

                    with col:
                        try:
                            image = Image.open(image_file)
                            st.image(image, caption=image_file.name, use_column_width=True)

                            if show_info:
                                st.write(f"📏 {image.size[0]}×{image.size[1]}")
                                st.write(f"💾 {format_file_size(image_file.size)}")
                                st.write(f"🎨 {image.mode}")

                        except Exception as e:
                            st.error(f"Error loading {image_file.name}")

        # Gallery statistics
        with st.expander("📊 Gallery Statistics"):
            total_size = sum(img.size for img in uploaded_images)
            formats = {}
            dimensions = []

            for img_file in uploaded_images:
                try:
                    img = Image.open(img_file)
                    fmt = img.format or "Unknown"
                    formats[fmt] = formats.get(fmt, 0) + 1
                    dimensions.append(img.size)
                except:
                    pass

            col1, col2 = st.columns(2)

            with col1:
                st.write("**Formats:**")
                for fmt, count in formats.items():
                    st.write(f"• {fmt}: {count}")

                st.write(f"**Total Size:** {format_file_size(total_size)}")

            with col2:
                if dimensions:
                    widths = [d[0] for d in dimensions]
                    heights = [d[1] for d in dimensions]

                    st.write("**Dimensions:**")
                    st.write(f"• Avg Width: {sum(widths) // len(widths)}px")
                    st.write(f"• Avg Height: {sum(heights) // len(heights)}px")
                    st.write(f"• Max: {max(widths)}×{max(heights)}")
                    st.write(f"• Min: {min(widths)}×{min(heights)}")


def document_viewer():
    """Enhanced document viewer"""
    st.write("### Document Viewer")

    uploaded_doc = st.file_uploader(
        "Upload document to view",
        type=['pdf', 'docx', 'txt', 'md', 'html'],
        key="doc_viewer"
    )

    if uploaded_doc is not None:
        file_ext = Path(uploaded_doc.name).suffix.lower()

        if file_ext in ['.txt', '.md']:
            view_text_file(uploaded_doc)
        elif file_ext == '.html':
            view_html_file(uploaded_doc)
        elif file_ext == '.pdf':
            view_pdf_file(uploaded_doc)
        elif file_ext == '.docx':
            view_document_file(uploaded_doc)
        else:
            st.warning(f"Document type {file_ext} not fully supported")


def view_html_file(uploaded_file):
    """View HTML files"""
    st.write("**🌐 HTML Viewer**")

    try:
        html_content = uploaded_file.getvalue().decode('utf-8')

        # Display options
        col1, col2 = st.columns(2)

        with col1:
            view_mode = st.selectbox("View mode:", ["Rendered", "Source Code", "Both"])

        with col2:
            safe_render = st.checkbox("Safe rendering (no scripts)", value=True)

        if view_mode in ["Rendered", "Both"]:
            st.write("**Rendered HTML:**")
            if safe_render:
                # Remove script tags for safety
                import re
                safe_html = re.sub(r'<script[^>]*>.*?</script>', '', html_content, flags=re.DOTALL | re.IGNORECASE)
                st.components.v1.html(safe_html, height=400, scrolling=True)
            else:
                st.components.v1.html(html_content, height=400, scrolling=True)

        if view_mode in ["Source Code", "Both"]:
            st.write("**HTML Source:**")
            st.code(html_content, language='html')

    except Exception as e:
        st.error(f"Error viewing HTML file: {str(e)}")


def text_viewer():
    """Advanced text file viewer"""
    st.write("### Text File Viewer")

    uploaded_text = st.file_uploader(
        "Upload text file",
        type=['txt', 'md', 'log', 'csv', 'json', 'xml', 'yaml', 'ini'],
        key="text_viewer"
    )

    if uploaded_text is not None:
        view_text_file(uploaded_text)


def data_viewer():
    """Advanced data file viewer"""
    st.write("### Data File Viewer")

    uploaded_data = st.file_uploader(
        "Upload data file",
        type=['csv', 'xlsx', 'xls', 'json', 'parquet'],
        key="data_viewer"
    )

    if uploaded_data is not None:
        file_ext = Path(uploaded_data.name).suffix.lower()

        if file_ext in ['.csv', '.xlsx', '.xls']:
            view_data_file(uploaded_data)
        elif file_ext == '.json':
            view_json_file(uploaded_data)
        elif file_ext == '.parquet':
            view_parquet_file(uploaded_data)


def view_json_file(uploaded_file):
    """View JSON files with tree structure"""
    st.write("**📄 JSON Viewer**")

    try:
        json_content = json.load(uploaded_file)

        # JSON information
        json_str = json.dumps(json_content, indent=2)

        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Size", format_file_size(len(json_str)))
        with col2:
            st.metric("Type", type(json_content).__name__)
        with col3:
            if isinstance(json_content, list):
                st.metric("Items", len(json_content))
            elif isinstance(json_content, dict):
                st.metric("Keys", len(json_content))
            else:
                st.metric("Value", str(json_content)[:20])

        # Display options
        col1, col2 = st.columns(2)

        with col1:
            view_mode = st.selectbox("View mode:", ["Tree View", "Raw JSON", "Table (if applicable)"])

        with col2:
            expand_all = st.checkbox("Expand all", value=False)

        if view_mode == "Tree View":
            st.json(json_content)

        elif view_mode == "Raw JSON":
            st.code(json_str, language='json')

        elif view_mode == "Table (if applicable)":
            try:
                if isinstance(json_content, list) and all(isinstance(item, dict) for item in json_content):
                    df = pd.DataFrame(json_content)
                    st.dataframe(df, use_container_width=True)
                elif isinstance(json_content, dict):
                    # Try to create a table from dict
                    items = []
                    for key, value in json_content.items():
                        items.append({"Key": key, "Value": str(value)})
                    df = pd.DataFrame(items)
                    st.dataframe(df, use_container_width=True)
                else:
                    st.info("JSON structure not suitable for table view")
            except Exception as e:
                st.error(f"Error creating table view: {str(e)}")

    except json.JSONDecodeError as e:
        st.error(f"Invalid JSON file: {str(e)}")
    except Exception as e:
        st.error(f"Error viewing JSON file: {str(e)}")


def view_parquet_file(uploaded_file):
    """View Parquet files"""
    st.write("**📊 Parquet Viewer**")

    try:
        df = pd.read_parquet(uploaded_file)

        # Data information
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Rows", len(df))
        with col2:
            st.metric("Columns", len(df.columns))
        with col3:
            st.metric("Memory Usage", format_file_size(df.memory_usage(deep=True).sum()))
        with col4:
            st.metric("File Size", format_file_size(uploaded_file.size))

        # Display data
        st.dataframe(df, use_container_width=True)

        # Data analysis
        with st.expander("📈 Data Analysis"):
            st.write("**Data Types:**")
            st.write(df.dtypes.to_frame("Type"))

            st.write("**Data Description:**")
            st.dataframe(df.describe(include='all'))

    except Exception as e:
        st.error(f"Error viewing Parquet file: {str(e)}")


def code_viewer():
    """Code file viewer with syntax highlighting"""
    st.write("### Code Viewer")

    uploaded_code = st.file_uploader(
        "Upload code file",
        type=['py', 'js', 'html', 'css', 'java', 'cpp', 'c', 'h', 'sql', 'r', 'php', 'go', 'rs'],
        key="code_viewer"
    )

    if uploaded_code is not None:
        try:
            code_content = uploaded_code.getvalue().decode('utf-8')
            file_ext = Path(uploaded_code.name).suffix.lower()

            # Language mapping for syntax highlighting
            language_map = {
                '.py': 'python',
                '.js': 'javascript',
                '.html': 'html',
                '.css': 'css',
                '.java': 'java',
                '.cpp': 'cpp',
                '.c': 'c',
                '.h': 'c',
                '.sql': 'sql',
                '.r': 'r',
                '.php': 'php',
                '.go': 'go',
                '.rs': 'rust'
            }

            language = language_map.get(file_ext, 'text')

            # Code statistics
            lines = code_content.split('\n')

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Lines", len(lines))
            with col2:
                non_empty_lines = len([line for line in lines if line.strip()])
                st.metric("Non-empty Lines", non_empty_lines)
            with col3:
                st.metric("Characters", len(code_content))
            with col4:
                st.metric("Language", language.title())

            # Display options
            col1, col2, col3 = st.columns(3)

            with col1:
                show_line_numbers = st.checkbox("Line numbers", value=True)
            with col2:
                highlight_syntax = st.checkbox("Syntax highlighting", value=True)
            with col3:
                wrap_lines = st.checkbox("Wrap lines", value=False)

            # Display code
            if show_line_numbers:
                numbered_lines = [f"{i + 1:4d}: {line}" for i, line in enumerate(lines)]
                numbered_content = '\n'.join(numbered_lines)
                if highlight_syntax:
                    st.code(numbered_content, language=language)
                else:
                    st.text(numbered_content)
            else:
                if highlight_syntax:
                    st.code(code_content, language=language)
                else:
                    st.text(code_content)

            # Code analysis
            with st.expander("📊 Code Analysis"):
                analyze_code(code_content, language)

        except UnicodeDecodeError:
            st.error("File contains non-text data or unsupported encoding")
        except Exception as e:
            st.error(f"Error viewing code file: {str(e)}")


def analyze_code(code_content, language):
    """Analyze code content"""
    lines = code_content.split('\n')

    # Basic analysis
    empty_lines = len([line for line in lines if not line.strip()])
    comment_lines = 0

    # Language-specific comment detection
    comment_chars = {
        'python': ['#'],
        'javascript': ['//', '/*'],
        'java': ['//', '/*'],
        'c': ['//', '/*'],
        'cpp': ['//', '/*'],
        'sql': ['--', '/*'],
        'html': ['<!--'],
        'css': ['/*']
    }

    if language in comment_chars:
        for line in lines:
            stripped = line.strip()
            for comment_char in comment_chars[language]:
                if stripped.startswith(comment_char):
                    comment_lines += 1
                    break

    # Display analysis
    analysis_data = {
        "Metric": ["Total Lines", "Empty Lines", "Comment Lines", "Code Lines", "Characters", "Words"],
        "Value": [
            len(lines),
            empty_lines,
            comment_lines,
            len(lines) - empty_lines - comment_lines,
            len(code_content),
            len(code_content.split())
        ]
    }

    df = pd.DataFrame(analysis_data)
    st.dataframe(df, use_container_width=True)


def model_3d_viewer():
    """3D model viewer placeholder"""
    st.write("### 3D Model Viewer")

    st.info("3D model viewing requires additional libraries and WebGL support")

    uploaded_model = st.file_uploader(
        "Upload 3D model file",
        type=['obj', 'stl', 'ply', 'gltf', 'glb'],
        key="3d_viewer"
    )

    if uploaded_model is not None:
        st.write(f"**Model:** {uploaded_model.name}")
        st.write(f"**Size:** {format_file_size(uploaded_model.size)}")
        st.write(f"**Format:** {Path(uploaded_model.name).suffix.upper()}")

        st.warning("3D model rendering requires libraries like plotly, trimesh, or three.js integration")
        st.info("Model file uploaded successfully. Implement 3D viewer with appropriate libraries.")


def media_player():
    """Audio/Video media player"""
    st.write("### Audio/Video Player")

    uploaded_media = st.file_uploader(
        "Upload audio or video file",
        type=['mp3', 'wav', 'ogg', 'm4a', 'mp4', 'avi', 'mkv', 'mov', 'webm'],
        key="media_player"
    )

    if uploaded_media is not None:
        file_type = uploaded_media.type or ""
        file_ext = Path(uploaded_media.name).suffix.lower()

        st.write(f"**Media:** {uploaded_media.name}")
        st.write(f"**Size:** {format_file_size(uploaded_media.size)}")
        st.write(f"**Type:** {file_type or 'Unknown'}")

        try:
            if file_type.startswith('audio/') or file_ext in ['.mp3', '.wav', '.ogg', '.m4a']:
                st.write("**🎵 Audio Player:**")
                st.audio(uploaded_media.getvalue())

            elif file_type.startswith('video/') or file_ext in ['.mp4', '.avi', '.mkv', '.mov', '.webm']:
                st.write("**🎬 Video Player:**")
                st.video(uploaded_media.getvalue())

            else:
                st.warning("Media format may not be supported by browser")

                # Try as video first, then audio
                try:
                    st.video(uploaded_media.getvalue())
                except:
                    try:
                        st.audio(uploaded_media.getvalue())
                    except:
                        st.error("Unable to play media file")

        except Exception as e:
            st.error(f"Error playing media: {str(e)}")

        # Media information placeholder
        st.info("Install moviepy/mutagen for detailed media metadata extraction")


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
