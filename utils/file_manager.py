import streamlit as st
import tempfile
import os
from pathlib import Path
import pandas as pd
import hashlib
import io
from collections import defaultdict
import shutil


def management_tools():
    """File management tools interface"""

    st.subheader("📂 File Management Tools")

    # Tool selection
    tool_type = st.selectbox(
        "Select management tool:",
        [
            "Duplicate File Finder",
            "File Organizer",
            "Large File Finder",
            "File Tree Visualization",
            "Batch File Operations",
            "Disk Space Analyzer"
        ]
    )

    if tool_type == "Duplicate File Finder":
        duplicate_finder()
    elif tool_type == "File Organizer":
        file_organizer()
    elif tool_type == "Large File Finder":
        large_file_finder()
    elif tool_type == "File Tree Visualization":
        file_tree_visualizer()
    elif tool_type == "Batch File Operations":
        batch_operations()
    elif tool_type == "Disk Space Analyzer":
        disk_space_analyzer()


def duplicate_finder():
    """Find duplicate files based on content hash"""
    st.write("### Duplicate File Finder")

    uploaded_files = st.file_uploader(
        "Upload files to check for duplicates",
        accept_multiple_files=True,
        key="duplicate_finder"
    )

    if uploaded_files and len(uploaded_files) > 1:
        st.write(f"**Analyzing {len(uploaded_files)} files for duplicates...**")

        # Analysis options
        col1, col2 = st.columns(2)

        with col1:
            comparison_method = st.selectbox(
                "Comparison method:",
                ["Content hash (MD5)", "File size only", "Filename similarity"]
            )

        with col2:
            show_progress = st.checkbox("Show progress", value=True)

        if st.button("Find Duplicates"):
            try:
                duplicates = find_duplicates(uploaded_files, comparison_method, show_progress)

                if duplicates:
                    st.write(f"**Found {len(duplicates)} sets of duplicate files:**")

                    total_wasted_space = 0

                    for i, (key, file_group) in enumerate(duplicates.items()):
                        if len(file_group) > 1:
                            st.write(f"**Duplicate Set {i + 1}:**")

                            # Calculate wasted space (all but one file)
                            file_size = file_group[0]['size']
                            wasted_space = file_size * (len(file_group) - 1)
                            total_wasted_space += wasted_space

                            col1, col2 = st.columns([3, 1])

                            with col1:
                                for file_info in file_group:
                                    st.write(f"• {file_info['name']} ({format_file_size(file_info['size'])})")

                            with col2:
                                st.metric("Wasted Space", format_file_size(wasted_space))

                            # Action buttons for this duplicate set
                            col1, col2 = st.columns(2)

                            with col1:
                                if st.button(f"Download First File", key=f"download_first_{i}"):
                                    first_file = file_group[0]
                                    st.download_button(
                                        label=f"📄 {first_file['name']}",
                                        data=first_file['data'],
                                        file_name=first_file['name'],
                                        key=f"dl_first_{i}"
                                    )

                            with col2:
                                st.write(f"Keep one, save {format_file_size(wasted_space)}")

                            st.markdown("---")

                    # Summary
                    st.success(
                        f"**Summary:** Found {len(duplicates)} duplicate sets, potential space savings: {format_file_size(total_wasted_space)}")

                else:
                    st.success("✅ No duplicate files found!")

            except Exception as e:
                st.error(f"Error finding duplicates: {str(e)}")

    elif uploaded_files and len(uploaded_files) == 1:
        st.info("Upload at least 2 files to check for duplicates.")


def find_duplicates(files, method, show_progress=True):
    """Find duplicate files using specified method"""
    duplicates = defaultdict(list)

    if show_progress:
        progress_bar = st.progress(0)
        status_text = st.empty()

    for i, file in enumerate(files):
        if show_progress:
            progress = (i + 1) / len(files)
            progress_bar.progress(progress)
            status_text.text(f"Processing {file.name}...")

        file_data = file.getvalue()

        if method == "Content hash (MD5)":
            key = hashlib.md5(file_data).hexdigest()
        elif method == "File size only":
            key = len(file_data)
        elif method == "Filename similarity":
            # Simple filename-based grouping
            key = Path(file.name).stem.lower()

        file_info = {
            'name': file.name,
            'size': len(file_data),
            'data': file_data
        }

        duplicates[key].append(file_info)

    if show_progress:
        progress_bar.empty()
        status_text.empty()

    # Filter out single files (not duplicates)
    return {k: v for k, v in duplicates.items() if len(v) > 1}


def file_organizer():
    """Organize files by various criteria"""
    st.write("### File Organizer")

    uploaded_files = st.file_uploader(
        "Upload files to organize",
        accept_multiple_files=True,
        key="file_organizer"
    )

    if uploaded_files:
        st.write(f"**Organizing {len(uploaded_files)} files...**")

        # Organization criteria
        organize_by = st.selectbox(
            "Organize by:",
            ["File type/extension", "File size range", "Name pattern", "Date (creation simulation)"]
        )

        if organize_by == "File type/extension":
            organize_by_type(uploaded_files)
        elif organize_by == "File size range":
            organize_by_size(uploaded_files)
        elif organize_by == "Name pattern":
            organize_by_pattern(uploaded_files)
        elif organize_by == "Date (creation simulation)":
            organize_by_date(uploaded_files)


def organize_by_type(files):
    """Organize files by their extensions"""
    st.write("**Organization by File Type:**")

    # Group files by extension
    file_groups = defaultdict(list)

    for file in files:
        ext = Path(file.name).suffix.lower()
        if not ext:
            ext = "no_extension"
        file_groups[ext].append(file)

    # Display organization
    for ext, file_list in file_groups.items():
        st.write(f"**{ext.upper() if ext != 'no_extension' else 'NO EXTENSION'} Files ({len(file_list)}):**")

        col1, col2 = st.columns([3, 1])

        with col1:
            for file in file_list:
                st.write(f"• {file.name} ({format_file_size(file.size)})")

        with col2:
            total_size = sum(f.size for f in file_list)
            st.metric("Total Size", format_file_size(total_size))

        # Download as ZIP for this category
        if st.button(f"Download {ext.upper()} files as ZIP", key=f"zip_{ext}"):
            create_category_zip(file_list, f"{ext}_files.zip")

        st.markdown("---")


def organize_by_size(files):
    """Organize files by size ranges"""
    st.write("**Organization by File Size:**")

    # Define size ranges
    size_ranges = [
        ("Tiny", 0, 1024),  # < 1KB
        ("Small", 1024, 1024 * 100),  # 1KB - 100KB
        ("Medium", 1024 * 100, 1024 * 1024 * 10),  # 100KB - 10MB
        ("Large", 1024 * 1024 * 10, float('inf'))  # > 10MB
    ]

    size_groups = {name: [] for name, _, _ in size_ranges}

    for file in files:
        file_size = file.size

        for name, min_size, max_size in size_ranges:
            if min_size <= file_size < max_size:
                size_groups[name].append(file)
                break

    # Display organization
    for category, file_list in size_groups.items():
        if file_list:
            st.write(f"**{category} Files ({len(file_list)}):**")

            for file in file_list:
                st.write(f"• {file.name} ({format_file_size(file.size)})")

            if st.button(f"Download {category} files as ZIP", key=f"size_zip_{category}"):
                create_category_zip(file_list, f"{category.lower()}_files.zip")

            st.markdown("---")


def organize_by_pattern(files):
    """Organize files by name patterns"""
    st.write("**Organization by Name Pattern:**")

    pattern_type = st.selectbox(
        "Pattern type:",
        ["Starts with", "Contains", "Ends with", "Custom regex"]
    )

    pattern = st.text_input("Enter pattern:")

    if pattern:
        matching_files = []
        non_matching_files = []

        for file in files:
            filename = file.name.lower()
            pattern_lower = pattern.lower()

            match = False
            if pattern_type == "Starts with":
                match = filename.startswith(pattern_lower)
            elif pattern_type == "Contains":
                match = pattern_lower in filename
            elif pattern_type == "Ends with":
                match = filename.endswith(pattern_lower)
            elif pattern_type == "Custom regex":
                import re
                try:
                    match = bool(re.search(pattern, filename))
                except re.error:
                    st.error("Invalid regex pattern")
                    return

            if match:
                matching_files.append(file)
            else:
                non_matching_files.append(file)

        # Display results
        col1, col2 = st.columns(2)

        with col1:
            st.write(f"**Matching Files ({len(matching_files)}):**")
            for file in matching_files:
                st.write(f"• {file.name}")

            if matching_files and st.button("Download Matching Files", key="matching_zip"):
                create_category_zip(matching_files, f"matching_{pattern}.zip")

        with col2:
            st.write(f"**Non-Matching Files ({len(non_matching_files)}):**")
            for file in non_matching_files:
                st.write(f"• {file.name}")

            if non_matching_files and st.button("Download Non-Matching Files", key="non_matching_zip"):
                create_category_zip(non_matching_files, f"non_matching_{pattern}.zip")


def organize_by_date(files):
    """Organize files by simulated creation date (based on filename or upload order)"""
    st.write("**Organization by Date (Simulated):**")

    st.info("Since uploaded files don't have creation dates, this organizes by upload order or filename patterns.")

    # Group by upload order (simulate dates)
    import datetime

    date_groups = defaultdict(list)
    base_date = datetime.datetime.now()

    for i, file in enumerate(files):
        # Simulate different dates based on upload order
        simulated_date = base_date - datetime.timedelta(days=i % 30)
        date_key = simulated_date.strftime("%Y-%m")

        date_groups[date_key].append(file)

    # Display organization
    for date_key, file_list in sorted(date_groups.items()):
        st.write(f"**{date_key} ({len(file_list)} files):**")

        for file in file_list:
            st.write(f"• {file.name}")

        if st.button(f"Download {date_key} files", key=f"date_zip_{date_key}"):
            create_category_zip(file_list, f"files_{date_key}.zip")

        st.markdown("---")


def create_category_zip(files, zip_name):
    """Create a ZIP file for a category of files"""
    import zipfile

    try:
        zip_buffer = io.BytesIO()

        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for file in files:
                zipf.writestr(file.name, file.getvalue())

        zip_buffer.seek(0)

        st.download_button(
            label=f"📦 Download {zip_name}",
            data=zip_buffer.getvalue(),
            file_name=zip_name,
            mime="application/zip"
        )

        st.success(f"Created ZIP with {len(files)} files!")

    except Exception as e:
        st.error(f"Error creating ZIP: {str(e)}")


def large_file_finder():
    """Find and analyze large files"""
    st.write("### Large File Finder")

    uploaded_files = st.file_uploader(
        "Upload files to analyze size",
        accept_multiple_files=True,
        key="large_file_finder"
    )

    if uploaded_files:
        # Size threshold
        size_threshold_mb = st.slider(
            "Size threshold (MB):",
            min_value=0.1,
            max_value=100.0,
            value=10.0,
            step=0.1
        )

        size_threshold_bytes = int(size_threshold_mb * 1024 * 1024)

        # Analyze files
        large_files = []
        total_size = 0

        for file in uploaded_files:
            total_size += file.size
            if file.size >= size_threshold_bytes:
                large_files.append({
                    'name': file.name,
                    'size': file.size,
                    'data': file.getvalue()
                })

        # Sort by size (largest first)
        large_files.sort(key=lambda x: x['size'], reverse=True)

        # Display results
        col1, col2, col3 = st.columns(3)

        with col1:
            st.metric("Total Files", len(uploaded_files))
        with col2:
            st.metric("Large Files", len(large_files))
        with col3:
            st.metric("Total Size", format_file_size(total_size))

        if large_files:
            st.write(f"**Files larger than {size_threshold_mb} MB:**")

            # Create DataFrame for better display
            df_data = []
            for file in large_files:
                df_data.append({
                    'Filename': file['name'],
                    'Size': format_file_size(file['size']),
                    'Size (MB)': round(file['size'] / (1024 * 1024), 2),
                    'Percentage': f"{(file['size'] / total_size * 100):.1f}%"
                })

            df = pd.DataFrame(df_data)
            st.dataframe(df, use_container_width=True)

            # Size distribution chart
            if len(large_files) > 1:
                st.write("**Size Distribution:**")
                chart_data = pd.DataFrame({
                    'File': [f['name'][:20] + '...' if len(f['name']) > 20 else f['name'] for f in large_files],
                    'Size (MB)': [f['size'] / (1024 * 1024) for f in large_files]
                })
                st.bar_chart(chart_data.set_index('File'))

            # Bulk actions
            st.write("**Actions:**")

            col1, col2 = st.columns(2)

            with col1:
                if st.button("Download All Large Files as ZIP"):
                    create_large_files_zip(large_files)

            with col2:
                compression_savings = estimate_compression_savings(large_files)
                st.metric("Est. Compression Savings", f"{compression_savings:.1f}%")

        else:
            st.info(f"No files found larger than {size_threshold_mb} MB")

            # Show all files for reference
            st.write("**All uploaded files:**")
            for file in sorted(uploaded_files, key=lambda x: x.size, reverse=True):
                st.write(f"• {file.name} ({format_file_size(file.size)})")


def create_large_files_zip(large_files):
    """Create ZIP file containing large files"""
    import zipfile

    try:
        zip_buffer = io.BytesIO()

        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as zipf:
            for file in large_files:
                zipf.writestr(file['name'], file['data'])

        zip_buffer.seek(0)

        st.download_button(
            label="📦 Download Large Files ZIP",
            data=zip_buffer.getvalue(),
            file_name="large_files.zip",
            mime="application/zip"
        )

        st.success(f"Created ZIP with {len(large_files)} large files!")

    except Exception as e:
        st.error(f"Error creating ZIP: {str(e)}")


def estimate_compression_savings(files):
    """Estimate potential compression savings"""
    import zipfile

    try:
        # Test compression on a sample
        test_buffer = io.BytesIO()

        with zipfile.ZipFile(test_buffer, 'w', zipfile.ZIP_DEFLATED, compresslevel=6) as zipf:
            for file in files[:5]:  # Test first 5 files only
                zipf.writestr(file['name'], file['data'])

        original_size = sum(f['size'] for f in files[:5])
        compressed_size = len(test_buffer.getvalue())

        if original_size > 0:
            savings = (1 - compressed_size / original_size) * 100
            return max(0, savings)

    except:
        pass

    return 0


def file_tree_visualizer():
    """Visualize file structure and relationships"""
    st.write("### File Tree Visualization")

    uploaded_files = st.file_uploader(
        "Upload files to visualize structure",
        accept_multiple_files=True,
        key="file_tree"
    )

    if uploaded_files:
        st.write(f"**File Structure Visualization ({len(uploaded_files)} files):**")

        # Group files by extension for tree view
        file_tree = defaultdict(list)

        for file in uploaded_files:
            ext = Path(file.name).suffix.lower() or "no_extension"
            file_tree[ext].append({
                'name': file.name,
                'size': file.size
            })

        # Display tree structure
        total_files = len(uploaded_files)
        total_size = sum(f.size for f in uploaded_files)

        st.write("```")
        st.write("📁 Uploaded Files")
        st.write(f"├── Total Files: {total_files}")
        st.write(f"├── Total Size: {format_file_size(total_size)}")
        st.write("└── By Extension:")

        for i, (ext, files) in enumerate(file_tree.items()):
            is_last_ext = (i == len(file_tree) - 1)
            ext_prefix = "└──" if is_last_ext else "├──"

            ext_size = sum(f['size'] for f in files)
            ext_display = ext.upper() if ext != "no_extension" else "NO EXTENSION"

            st.write(f"    {ext_prefix} 📂 {ext_display} ({len(files)} files, {format_file_size(ext_size)})")

            for j, file in enumerate(files):
                is_last_file = (j == len(files) - 1)
                file_prefix = "└──" if is_last_file else "├──"
                indent = "        " if is_last_ext else "    │   "

                st.write(f"{indent}{file_prefix} 📄 {file['name']} ({format_file_size(file['size'])})")

        st.write("```")

        # Statistics
        st.write("**File Statistics:**")

        col1, col2 = st.columns(2)

        with col1:
            st.write("**By Extension:**")
            ext_stats = []
            for ext, files in file_tree.items():
                ext_stats.append({
                    'Extension': ext.upper() if ext != "no_extension" else "NO EXT",
                    'Count': len(files),
                    'Size': format_file_size(sum(f['size'] for f in files)),
                    'Percentage': f"{(len(files) / total_files * 100):.1f}%"
                })

            df_ext = pd.DataFrame(ext_stats)
            st.dataframe(df_ext, use_container_width=True)

        with col2:
            st.write("**Size Distribution:**")
            if len(file_tree) > 1:
                chart_data = pd.DataFrame({
                    'Extension': [ext.upper() if ext != "no_extension" else "NO EXT" for ext in file_tree.keys()],
                    'Size (MB)': [sum(f['size'] for f in files) / (1024 * 1024) for files in file_tree.values()]
                })
                st.bar_chart(chart_data.set_index('Extension'))


def batch_operations():
    """Batch file operations"""
    st.write("### Batch File Operations")

    uploaded_files = st.file_uploader(
        "Upload files for batch operations",
        accept_multiple_files=True,
        key="batch_ops"
    )

    if uploaded_files:
        st.write(f"**Selected {len(uploaded_files)} files for batch operations:**")

        # Operation selection
        operation = st.selectbox(
            "Select batch operation:",
            [
                "Rename all files",
                "Change extensions",
                "Resize all images",
                "Convert all to ZIP",
                "Generate file list/catalog",
                "Calculate checksums"
            ]
        )

        if operation == "Rename all files":
            batch_rename(uploaded_files)
        elif operation == "Change extensions":
            batch_extension_change(uploaded_files)
        elif operation == "Resize all images":
            batch_image_resize(uploaded_files)
        elif operation == "Convert all to ZIP":
            batch_zip_convert(uploaded_files)
        elif operation == "Generate file list/catalog":
            generate_file_catalog(uploaded_files)
        elif operation == "Calculate checksums":
            calculate_batch_checksums(uploaded_files)


def batch_rename(files):
    """Batch rename files"""
    st.write("**Batch Rename Files:**")

    col1, col2 = st.columns(2)

    with col1:
        base_name = st.text_input("Base name:", value="file")
        start_number = st.number_input("Start number:", min_value=0, value=1)

    with col2:
        number_padding = st.number_input("Number padding:", min_value=1, max_value=6, value=3)
        preserve_extensions = st.checkbox("Preserve original extensions", value=True)

    # Preview
    preview_names = []
    for i, file in enumerate(files):
        number = str(start_number + i).zfill(number_padding)
        if preserve_extensions:
            ext = Path(file.name).suffix
            new_name = f"{base_name}_{number}{ext}"
        else:
            new_name = f"{base_name}_{number}"
        preview_names.append(new_name)

    st.write("**Preview:**")
    for original, new in zip([f.name for f in files], preview_names):
        st.write(f"• {original} → {new}")

    if st.button("Apply Batch Rename"):
        st.write("**Download renamed files:**")
        for file, new_name in zip(files, preview_names):
            st.download_button(
                label=f"📄 {new_name}",
                data=file.getvalue(),
                file_name=new_name,
                key=f"rename_{new_name}"
            )

        st.success(f"Generated {len(files)} renamed files!")


def batch_extension_change(files):
    """Change file extensions in batch"""
    st.write("**Batch Extension Change:**")

    new_extension = st.text_input("New extension (with dot):", value=".txt")

    if new_extension:
        st.write("**Preview:**")
        for file in files:
            original = file.name
            new_name = f"{Path(file.name).stem}{new_extension}"
            st.write(f"• {original} → {new_name}")

        if st.button("Apply Extension Change"):
            st.write("**Download files with new extensions:**")
            for file in files:
                new_name = f"{Path(file.name).stem}{new_extension}"
                st.download_button(
                    label=f"📄 {new_name}",
                    data=file.getvalue(),
                    file_name=new_name,
                    key=f"ext_change_{new_name}"
                )

            st.success(f"Generated {len(files)} files with new extensions!")


def batch_image_resize(files):
    """Resize all image files in batch"""
    st.write("**Batch Image Resize:**")

    # Filter image files
    image_files = []
    for file in files:
        if file.type and file.type.startswith('image/'):
            image_files.append(file)

    if not image_files:
        st.warning("No image files found in the uploaded files.")
        return

    st.write(f"Found {len(image_files)} image files:")
    for file in image_files:
        st.write(f"• {file.name}")

    # Resize options
    col1, col2 = st.columns(2)

    with col1:
        resize_method = st.selectbox("Resize method:", ["Fixed dimensions", "Scale percentage"])

    with col2:
        if resize_method == "Fixed dimensions":
            new_width = st.number_input("Width (px):", min_value=1, value=800)
            new_height = st.number_input("Height (px):", min_value=1, value=600)
        else:
            scale_percent = st.number_input("Scale percentage:", min_value=1, max_value=500, value=50)

    maintain_aspect = st.checkbox("Maintain aspect ratio", value=True)

    if st.button("Resize All Images"):
        try:
            from PIL import Image

            st.write("**Download resized images:**")

            for file in image_files:
                img = Image.open(file)

                if resize_method == "Fixed dimensions":
                    if maintain_aspect:
                        img.thumbnail((new_width, new_height), Image.Resampling.LANCZOS)
                    else:
                        img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)
                else:
                    new_width = int(img.width * scale_percent / 100)
                    new_height = int(img.height * scale_percent / 100)
                    img = img.resize((new_width, new_height), Image.Resampling.LANCZOS)

                # Save to buffer
                img_buffer = io.BytesIO()
                img.save(img_buffer, format=img.format or 'PNG')
                img_buffer.seek(0)

                new_name = f"resized_{file.name}"

                st.download_button(
                    label=f"🖼️ {new_name}",
                    data=img_buffer.getvalue(),
                    file_name=new_name,
                    mime=file.type,
                    key=f"resize_{new_name}"
                )

            st.success(f"Resized {len(image_files)} images!")

        except Exception as e:
            st.error(f"Error resizing images: {str(e)}")


def batch_zip_convert(files):
    """Convert all files to individual ZIP archives"""
    st.write("**Batch ZIP Conversion:**")

    compression_level = st.slider("Compression level:", 0, 9, 6)

    if st.button("Convert All to ZIP"):
        import zipfile

        st.write("**Download individual ZIP files:**")

        for file in files:
            zip_buffer = io.BytesIO()

            with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED, compresslevel=compression_level) as zipf:
                zipf.writestr(file.name, file.getvalue())

            zip_buffer.seek(0)
            zip_name = f"{Path(file.name).stem}.zip"

            st.download_button(
                label=f"📦 {zip_name}",
                data=zip_buffer.getvalue(),
                file_name=zip_name,
                mime="application/zip",
                key=f"zip_{zip_name}"
            )

        st.success(f"Created {len(files)} ZIP files!")


def generate_file_catalog(files):
    """Generate a catalog/list of all files"""
    st.write("**Generate File Catalog:**")

    catalog_format = st.selectbox("Catalog format:", ["CSV", "JSON", "TXT", "HTML"])

    if st.button("Generate Catalog"):
        catalog_data = []

        for i, file in enumerate(files, 1):
            file_info = {
                'Index': i,
                'Filename': file.name,
                'Size': file.size,
                'Size_Formatted': format_file_size(file.size),
                'Extension': Path(file.name).suffix,
                'Type': file.type or 'Unknown'
            }
            catalog_data.append(file_info)

        if catalog_format == "CSV":
            df = pd.DataFrame(catalog_data)
            csv_buffer = io.StringIO()
            df.to_csv(csv_buffer, index=False)

            st.download_button(
                label="Download CSV Catalog",
                data=csv_buffer.getvalue(),
                file_name="file_catalog.csv",
                mime="text/csv"
            )

        elif catalog_format == "JSON":
            import json
            json_data = json.dumps(catalog_data, indent=2)

            st.download_button(
                label="Download JSON Catalog",
                data=json_data,
                file_name="file_catalog.json",
                mime="application/json"
            )

        elif catalog_format == "TXT":
            txt_content = "FILE CATALOG\n" + "=" * 50 + "\n\n"

            for info in catalog_data:
                txt_content += f"{info['Index']}. {info['Filename']}\n"
                txt_content += f"   Size: {info['Size_Formatted']}\n"
                txt_content += f"   Type: {info['Type']}\n\n"

            st.download_button(
                label="Download TXT Catalog",
                data=txt_content,
                file_name="file_catalog.txt",
                mime="text/plain"
            )

        elif catalog_format == "HTML":
            html_content = """
            <!DOCTYPE html>
            <html>
            <head>
                <title>File Catalog</title>
                <style>
                    table { border-collapse: collapse; width: 100%; }
                    th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
                    th { background-color: #f2f2f2; }
                </style>
            </head>
            <body>
                <h1>File Catalog</h1>
                <table>
                    <tr>
                        <th>Index</th>
                        <th>Filename</th>
                        <th>Size</th>
                        <th>Type</th>
                    </tr>
            """

            for info in catalog_data:
                html_content += f"""
                    <tr>
                        <td>{info['Index']}</td>
                        <td>{info['Filename']}</td>
                        <td>{info['Size_Formatted']}</td>
                        <td>{info['Type']}</td>
                    </tr>
                """

            html_content += """
                </table>
            </body>
            </html>
            """

            st.download_button(
                label="Download HTML Catalog",
                data=html_content,
                file_name="file_catalog.html",
                mime="text/html"
            )

        st.success(f"Generated {catalog_format} catalog for {len(files)} files!")


def calculate_batch_checksums(files):
    """Calculate checksums for all files"""
    st.write("**Calculate Batch Checksums:**")

    hash_algorithm = st.selectbox("Hash algorithm:", ["MD5", "SHA1", "SHA256"])

    if st.button("Calculate Checksums"):
        checksums = []

        progress_bar = st.progress(0)
        status_text = st.empty()

        for i, file in enumerate(files):
            status_text.text(f"Processing {file.name}...")
            progress_bar.progress((i + 1) / len(files))

            file_data = file.getvalue()

            if hash_algorithm == "MD5":
                hash_value = hashlib.md5(file_data).hexdigest()
            elif hash_algorithm == "SHA1":
                hash_value = hashlib.sha1(file_data).hexdigest()
            elif hash_algorithm == "SHA256":
                hash_value = hashlib.sha256(file_data).hexdigest()

            checksums.append({
                'Filename': file.name,
                'Size': format_file_size(file.size),
                f'{hash_algorithm}': hash_value
            })

        progress_bar.empty()
        status_text.empty()

        # Display results
        df = pd.DataFrame(checksums)
        st.dataframe(df, use_container_width=True)

        # Download as CSV
        csv_buffer = io.StringIO()
        df.to_csv(csv_buffer, index=False)

        st.download_button(
            label=f"Download {hash_algorithm} Checksums",
            data=csv_buffer.getvalue(),
            file_name=f"checksums_{hash_algorithm.lower()}.csv",
            mime="text/csv"
        )

        st.success(f"Calculated {hash_algorithm} checksums for {len(files)} files!")


def disk_space_analyzer():
    """Analyze disk space usage of uploaded files"""
    st.write("### Disk Space Analyzer")

    uploaded_files = st.file_uploader(
        "Upload files to analyze disk usage",
        accept_multiple_files=True,
        key="disk_analyzer"
    )

    if uploaded_files:
        # Analyze space usage
        total_size = sum(f.size for f in uploaded_files)
        file_sizes = [(f.name, f.size) for f in uploaded_files]
        file_sizes.sort(key=lambda x: x[1], reverse=True)

        # Summary metrics
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Total Files", len(uploaded_files))
        with col2:
            st.metric("Total Size", format_file_size(total_size))
        with col3:
            avg_size = total_size / len(uploaded_files)
            st.metric("Average Size", format_file_size(avg_size))
        with col4:
            largest_file = max(uploaded_files, key=lambda x: x.size)
            st.metric("Largest File", format_file_size(largest_file.size))

        # Top 10 largest files
        st.write("**Top 10 Largest Files:**")

        top_files_data = []
        for name, size in file_sizes[:10]:
            percentage = (size / total_size) * 100
            top_files_data.append({
                'Filename': name,
                'Size': format_file_size(size),
                'Percentage': f"{percentage:.1f}%"
            })

        df_top = pd.DataFrame(top_files_data)
        st.dataframe(df_top, use_container_width=True)

        # Size distribution chart
        if len(uploaded_files) > 1:
            st.write("**Size Distribution (Top 10):**")
            chart_data = pd.DataFrame({
                'File': [name[:15] + '...' if len(name) > 15 else name for name, _ in file_sizes[:10]],
                'Size (MB)': [size / (1024 * 1024) for _, size in file_sizes[:10]]
            })
            st.bar_chart(chart_data.set_index('File'))

        # File type analysis
        st.write("**Space Usage by File Type:**")

        type_usage = defaultdict(int)
        type_count = defaultdict(int)

        for file in uploaded_files:
            ext = Path(file.name).suffix.lower() or "no_extension"
            type_usage[ext] += file.size
            type_count[ext] += 1

        type_data = []
        for ext in sorted(type_usage.keys(), key=lambda x: type_usage[x], reverse=True):
            percentage = (type_usage[ext] / total_size) * 100
            type_data.append({
                'Extension': ext.upper() if ext != "no_extension" else "NO EXT",
                'Files': type_count[ext],
                'Total Size': format_file_size(type_usage[ext]),
                'Percentage': f"{percentage:.1f}%"
            })

        df_types = pd.DataFrame(type_data)
        st.dataframe(df_types, use_container_width=True)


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
