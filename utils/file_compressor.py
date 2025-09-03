import streamlit as st
import zipfile
import tempfile
import os
import io
from pathlib import Path
import shutil


def compression_tools():
    """File compression and decompression tools"""

    st.subheader("📦 Compression & Decompression Tools")

    # Tool selection
    tool_type = st.selectbox(
        "Select compression tool:",
        [
            "ZIP Creator/Extractor",
            "File Compressor",
            "Batch Compression",
            "Archive Viewer",
            "Compression Analyzer"
        ]
    )

    if tool_type == "ZIP Creator/Extractor":
        zip_tools()
    elif tool_type == "File Compressor":
        file_compressor()
    elif tool_type == "Batch Compression":
        batch_compression()
    elif tool_type == "Archive Viewer":
        archive_viewer()
    elif tool_type == "Compression Analyzer":
        compression_analyzer()


def zip_tools():
    """ZIP file creation and extraction"""
    st.write("### ZIP Creator/Extractor")

    tab1, tab2 = st.tabs(["Create ZIP", "Extract ZIP"])

    with tab1:
        st.write("**Create ZIP Archive**")

        # Multiple file upload
        uploaded_files = st.file_uploader(
            "Select files to compress",
            accept_multiple_files=True,
            key="zip_creator"
        )

        if uploaded_files:
            st.write(f"Selected {len(uploaded_files)} files:")
            for file in uploaded_files:
                st.write(f"• {file.name} ({file.size} bytes)")

            # ZIP options
            col1, col2 = st.columns(2)
            with col1:
                zip_name = st.text_input("ZIP filename:", value="archive.zip")
            with col2:
                compression_level = st.slider("Compression level:", 0, 9, 6)

            if st.button("Create ZIP"):
                try:
                    # Create ZIP in memory
                    zip_buffer = io.BytesIO()

                    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED,
                                         compresslevel=compression_level) as zipf:
                        for uploaded_file in uploaded_files:
                            # Add file to zip
                            zipf.writestr(uploaded_file.name, uploaded_file.getvalue())

                    zip_buffer.seek(0)

                    st.download_button(
                        label="Download ZIP file",
                        data=zip_buffer.getvalue(),
                        file_name=zip_name,
                        mime="application/zip"
                    )

                    st.success(f"ZIP archive created successfully! ({len(uploaded_files)} files compressed)")

                except Exception as e:
                    st.error(f"Error creating ZIP: {str(e)}")

    with tab2:
        st.write("**Extract ZIP Archive**")

        zip_file = st.file_uploader("Upload ZIP file", type=['zip'], key="zip_extractor")

        if zip_file is not None:
            try:
                # Read ZIP contents
                with zipfile.ZipFile(zip_file, 'r') as zipf:
                    file_list = zipf.namelist()

                    st.write(f"**ZIP Contents ({len(file_list)} files):**")

                    # Display file list with sizes
                    for file_info in zipf.infolist():
                        st.write(
                            f"• {file_info.filename} ({file_info.file_size} bytes, compressed: {file_info.compress_size} bytes)")

                    if st.button("Extract All Files"):
                        # Extract all files and create download links
                        extracted_files = {}

                        for filename in file_list:
                            if not filename.endswith('/'):  # Skip directories
                                file_data = zipf.read(filename)
                                extracted_files[filename] = file_data

                        # Create individual download buttons
                        st.write("**Download extracted files:**")
                        for filename, file_data in extracted_files.items():
                            st.download_button(
                                label=f"📄 {filename}",
                                data=file_data,
                                file_name=filename,
                                key=f"extract_{filename}"
                            )

                        st.success(f"Extracted {len(extracted_files)} files from ZIP archive!")

            except zipfile.BadZipFile:
                st.error("Invalid or corrupted ZIP file.")
            except Exception as e:
                st.error(f"Error extracting ZIP: {str(e)}")


def file_compressor():
    """Individual file compression"""
    st.write("### File Compressor")

    uploaded_file = st.file_uploader("Upload file to compress", key="single_compressor")

    if uploaded_file is not None:
        original_size = uploaded_file.size
        st.write(f"**Original file:** {uploaded_file.name}")
        st.write(f"**Original size:** {format_file_size(original_size)}")

        # Compression options
        col1, col2 = st.columns(2)
        with col1:
            compression_level = st.slider("Compression level:", 0, 9, 6, key="single_comp_level")
        with col2:
            archive_name = st.text_input("Archive name:", value=f"{Path(uploaded_file.name).stem}.zip")

        if st.button("Compress File"):
            try:
                # Create compressed archive
                zip_buffer = io.BytesIO()

                with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED, compresslevel=compression_level) as zipf:
                    zipf.writestr(uploaded_file.name, uploaded_file.getvalue())

                zip_buffer.seek(0)
                compressed_size = len(zip_buffer.getvalue())
                compression_ratio = (1 - compressed_size / original_size) * 100

                # Display compression results
                st.success("File compressed successfully!")
                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Original Size", format_file_size(original_size))
                with col2:
                    st.metric("Compressed Size", format_file_size(compressed_size))
                with col3:
                    st.metric("Compression Ratio", f"{compression_ratio:.1f}%")

                st.download_button(
                    label="Download Compressed File",
                    data=zip_buffer.getvalue(),
                    file_name=archive_name,
                    mime="application/zip"
                )

            except Exception as e:
                st.error(f"Error compressing file: {str(e)}")


def batch_compression():
    """Batch file compression"""
    st.write("### Batch Compression")

    uploaded_files = st.file_uploader(
        "Upload multiple files for batch compression",
        accept_multiple_files=True,
        key="batch_compressor"
    )

    if uploaded_files:
        st.write(f"**Selected {len(uploaded_files)} files for compression:**")

        total_size = 0
        for file in uploaded_files:
            st.write(f"• {file.name} ({format_file_size(file.size)})")
            total_size += file.size

        st.write(f"**Total size:** {format_file_size(total_size)}")

        # Batch compression options
        col1, col2 = st.columns(2)
        with col1:
            compression_method = st.selectbox(
                "Compression method:",
                ["Single ZIP archive", "Individual ZIP files"]
            )
        with col2:
            compression_level = st.slider("Compression level:", 0, 9, 6, key="batch_comp_level")

        if st.button("Start Batch Compression"):
            try:
                if compression_method == "Single ZIP archive":
                    # Create single archive
                    zip_buffer = io.BytesIO()

                    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED,
                                         compresslevel=compression_level) as zipf:
                        for file in uploaded_files:
                            zipf.writestr(file.name, file.getvalue())

                    zip_buffer.seek(0)
                    compressed_size = len(zip_buffer.getvalue())
                    compression_ratio = (1 - compressed_size / total_size) * 100

                    st.success("Batch compression completed!")
                    st.write(f"**Compression ratio:** {compression_ratio:.1f}%")

                    st.download_button(
                        label="Download Batch Archive",
                        data=zip_buffer.getvalue(),
                        file_name="batch_archive.zip",
                        mime="application/zip"
                    )

                else:
                    # Create individual archives
                    st.write("**Individual compressed files:**")

                    for file in uploaded_files:
                        zip_buffer = io.BytesIO()

                        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED,
                                             compresslevel=compression_level) as zipf:
                            zipf.writestr(file.name, file.getvalue())

                        zip_buffer.seek(0)
                        archive_name = f"{Path(file.name).stem}.zip"

                        st.download_button(
                            label=f"📦 {archive_name}",
                            data=zip_buffer.getvalue(),
                            file_name=archive_name,
                            mime="application/zip",
                            key=f"batch_{file.name}"
                        )

                    st.success(f"Created {len(uploaded_files)} individual compressed files!")

            except Exception as e:
                st.error(f"Error in batch compression: {str(e)}")


def archive_viewer():
    """Archive content viewer"""
    st.write("### Archive Viewer")

    archive_file = st.file_uploader(
        "Upload archive file",
        type=['zip'],  # Can be extended to support rar, 7z, tar, etc.
        key="archive_viewer"
    )

    if archive_file is not None:
        try:
            with zipfile.ZipFile(archive_file, 'r') as zipf:
                file_infos = zipf.infolist()

                st.write(f"**Archive:** {archive_file.name}")
                st.write(f"**Total files:** {len(file_infos)}")

                # Calculate total sizes
                total_uncompressed = sum(info.file_size for info in file_infos)
                total_compressed = sum(info.compress_size for info in file_infos)

                col1, col2, col3 = st.columns(3)
                with col1:
                    st.metric("Uncompressed Size", format_file_size(total_uncompressed))
                with col2:
                    st.metric("Compressed Size", format_file_size(total_compressed))
                with col3:
                    compression_ratio = (
                                                    1 - total_compressed / total_uncompressed) * 100 if total_uncompressed > 0 else 0
                    st.metric("Compression Ratio", f"{compression_ratio:.1f}%")

                # File list table
                st.write("**Archive Contents:**")

                file_data = []
                for info in file_infos:
                    if not info.filename.endswith('/'):  # Skip directories
                        file_data.append({
                            "Filename": info.filename,
                            "Size": format_file_size(info.file_size),
                            "Compressed": format_file_size(info.compress_size),
                            "Ratio": f"{(1 - info.compress_size / info.file_size) * 100:.1f}%" if info.file_size > 0 else "0%",
                            "Modified": info.date_time
                        })

                if file_data:
                    import pandas as pd
                    df = pd.DataFrame(file_data)
                    st.dataframe(df, use_container_width=True)

        except zipfile.BadZipFile:
            st.error("Invalid or corrupted archive file.")
        except Exception as e:
            st.error(f"Error reading archive: {str(e)}")


def compression_analyzer():
    """Analyze compression efficiency"""
    st.write("### Compression Analyzer")

    st.info("Upload multiple files to analyze their compression potential")

    uploaded_files = st.file_uploader(
        "Upload files for compression analysis",
        accept_multiple_files=True,
        key="compression_analyzer"
    )

    if uploaded_files:
        analysis_results = []

        for file in uploaded_files:
            try:
                original_size = file.size

                # Test compression at different levels
                compression_results = {}

                for level in [1, 6, 9]:
                    zip_buffer = io.BytesIO()
                    with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED, compresslevel=level) as zipf:
                        zipf.writestr(file.name, file.getvalue())

                    compressed_size = len(zip_buffer.getvalue())
                    compression_ratio = (1 - compressed_size / original_size) * 100
                    compression_results[level] = {
                        'size': compressed_size,
                        'ratio': compression_ratio
                    }

                # File type analysis
                file_ext = Path(file.name).suffix.lower()
                compressibility = analyze_file_compressibility(file_ext)

                analysis_results.append({
                    'Filename': file.name,
                    'Original Size': format_file_size(original_size),
                    'Type': file_ext or 'Unknown',
                    'Compressibility': compressibility,
                    'Level 1': f"{compression_results[1]['ratio']:.1f}%",
                    'Level 6': f"{compression_results[6]['ratio']:.1f}%",
                    'Level 9': f"{compression_results[9]['ratio']:.1f}%",
                    'Best Ratio': f"{max(compression_results[1]['ratio'], compression_results[6]['ratio'], compression_results[9]['ratio']):.1f}%"
                })

            except Exception as e:
                st.error(f"Error analyzing {file.name}: {str(e)}")

        if analysis_results:
            st.write("**Compression Analysis Results:**")
            import pandas as pd
            df = pd.DataFrame(analysis_results)
            st.dataframe(df, use_container_width=True)

            # Summary statistics
            st.write("**Summary:**")
            col1, col2, col3 = st.columns(3)

            with col1:
                avg_ratio = sum(float(result['Best Ratio'].rstrip('%')) for result in analysis_results) / len(
                    analysis_results)
                st.metric("Average Compression", f"{avg_ratio:.1f}%")

            with col2:
                highly_compressible = sum(1 for result in analysis_results if result['Compressibility'] == 'High')
                st.metric("Highly Compressible Files", f"{highly_compressible}/{len(analysis_results)}")

            with col3:
                total_original = sum(file.size for file in uploaded_files)
                st.metric("Total Size to Compress", format_file_size(total_original))


def analyze_file_compressibility(file_extension):
    """Analyze how well a file type typically compresses"""

    high_compression = ['.txt', '.csv', '.xml', '.html', '.json', '.log', '.sql', '.js', '.css', '.md']
    medium_compression = ['.pdf', '.doc', '.docx', '.ppt', '.pptx', '.xls', '.xlsx']
    low_compression = ['.jpg', '.jpeg', '.png', '.gif', '.mp3', '.mp4', '.avi', '.zip', '.rar', '.7z']

    if file_extension in high_compression:
        return 'High'
    elif file_extension in medium_compression:
        return 'Medium'
    elif file_extension in low_compression:
        return 'Low'
    else:
        return 'Unknown'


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
