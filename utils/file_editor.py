import streamlit as st
import tempfile
import os
from pathlib import Path
import pandas as pd
from PIL import Image
import io
import json


def editing_tools():
    """File editing tools interface"""

    st.subheader("✏️ File Editing Tools")

    # Editor selection
    editor_type = st.selectbox(
        "Select editing tool:",
        [
            "Text Editor",
            "CSV/Excel Editor",
            "JSON Editor",
            "Image Metadata Editor",
            "PDF Editor (Basic)",
            "Batch File Renamer"
        ]
    )

    if editor_type == "Text Editor":
        text_editor()
    elif editor_type == "CSV/Excel Editor":
        csv_excel_editor()
    elif editor_type == "JSON Editor":
        json_editor()
    elif editor_type == "Image Metadata Editor":
        image_metadata_editor()
    elif editor_type == "PDF Editor (Basic)":
        pdf_editor()
    elif editor_type == "Batch File Renamer":
        batch_renamer()


def text_editor():
    """Rich text editor for text files"""
    st.write("### Text Editor")

    # Input method selection
    input_method = st.radio(
        "Choose input method:",
        ["Upload text file", "Start with empty document"],
        horizontal=True
    )

    initial_content = ""
    filename = "document.txt"

    if input_method == "Upload text file":
        uploaded_file = st.file_uploader("Upload text file", type=['txt', 'md', 'py', 'js', 'html', 'css'],
                                         key="text_upload")

        if uploaded_file is not None:
            try:
                initial_content = uploaded_file.read().decode('utf-8')
                filename = uploaded_file.name
                st.success(f"Loaded file: {filename}")
            except Exception as e:
                st.error(f"Error reading file: {str(e)}")
                return

    # Text editing area
    st.write("**Edit your text:**")

    # Editor options
    col1, col2, col3 = st.columns(3)

    with col1:
        line_numbers = st.checkbox("Show line numbers", value=False)
    with col2:
        word_wrap = st.checkbox("Word wrap", value=True)
    with col3:
        font_size = st.selectbox("Font size:", ["Small", "Medium", "Large"], index=1)

    # Main text editor
    height_map = {"Small": 300, "Medium": 400, "Large": 500}
    editor_height = height_map[font_size]

    edited_content = st.text_area(
        "Content:",
        value=initial_content,
        height=editor_height,
        key="text_editor_content"
    )

    # Editor statistics
    if edited_content:
        col1, col2, col3, col4 = st.columns(4)

        with col1:
            st.metric("Characters", len(edited_content))
        with col2:
            st.metric("Words", len(edited_content.split()))
        with col3:
            st.metric("Lines", len(edited_content.split('\n')))
        with col4:
            st.metric("Paragraphs", len([p for p in edited_content.split('\n\n') if p.strip()]))

    # Text operations
    st.write("**Text Operations:**")

    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("Convert to Uppercase"):
            st.session_state.text_editor_content = edited_content.upper()
            st.rerun()

    with col2:
        if st.button("Convert to Lowercase"):
            st.session_state.text_editor_content = edited_content.lower()
            st.rerun()

    with col3:
        if st.button("Title Case"):
            st.session_state.text_editor_content = edited_content.title()
            st.rerun()

    # Find and replace
    with st.expander("Find & Replace"):
        col1, col2 = st.columns(2)
        with col1:
            find_text = st.text_input("Find:")
        with col2:
            replace_text = st.text_input("Replace with:")

        if find_text and st.button("Replace All"):
            new_content = edited_content.replace(find_text, replace_text)
            count = edited_content.count(find_text)
            st.session_state.text_editor_content = new_content
            st.success(f"Replaced {count} occurrences")
            st.rerun()

    # Save options
    st.write("**Save Document:**")

    col1, col2 = st.columns(2)

    with col1:
        save_filename = st.text_input("Filename:", value=filename)

    with col2:
        file_format = st.selectbox("Format:", [".txt", ".md", ".html", ".py", ".js", ".css"])

    if not save_filename.endswith(file_format):
        save_filename = f"{Path(save_filename).stem}{file_format}"

    # Determine MIME type
    mime_types = {
        ".txt": "text/plain",
        ".md": "text/markdown",
        ".html": "text/html",
        ".py": "text/x-python",
        ".js": "application/javascript",
        ".css": "text/css"
    }

    st.download_button(
        label=f"Download {file_format.upper()} File",
        data=edited_content,
        file_name=save_filename,
        mime=mime_types.get(file_format, "text/plain")
    )


def csv_excel_editor():
    """CSV and Excel data editor"""
    st.write("### CSV/Excel Editor")

    uploaded_file = st.file_uploader(
        "Upload CSV or Excel file",
        type=['csv', 'xlsx', 'xls'],
        key="data_editor_upload"
    )

    if uploaded_file is not None:
        try:
            # Read file based on type
            if uploaded_file.name.endswith('.csv'):
                df = pd.read_csv(uploaded_file)
            else:
                df = pd.read_excel(uploaded_file)

            st.success(f"Loaded file: {uploaded_file.name}")
            st.write(f"Shape: {df.shape[0]} rows × {df.shape[1]} columns")

            # Data editor
            st.write("**Edit your data:**")

            # Editor configuration
            col1, col2 = st.columns(2)

            with col1:
                num_rows = st.selectbox("Rows to display:", [10, 25, 50, 100, "All"], index=1)
            with col2:
                use_container_width = st.checkbox("Use full width", value=True)

            # Display editable dataframe
            if num_rows == "All":
                display_df = df
            else:
                display_df = df.head(num_rows)

            edited_df = st.data_editor(
                display_df,
                use_container_width=use_container_width,
                num_rows="dynamic",
                key="data_editor"
            )

            # Data operations
            st.write("**Data Operations:**")

            col1, col2, col3 = st.columns(3)

            with col1:
                if st.button("Add New Row"):
                    new_row = pd.DataFrame([{col: "" for col in df.columns}])
                    df = pd.concat([df, new_row], ignore_index=True)
                    st.rerun()

            with col2:
                if st.button("Sort Data"):
                    sort_column = st.selectbox("Sort by column:", df.columns)
                    if sort_column:
                        df = df.sort_values(by=sort_column)
                        st.rerun()

            with col3:
                if st.button("Remove Duplicates"):
                    original_count = len(df)
                    df = df.drop_duplicates()
                    removed_count = original_count - len(df)
                    st.success(f"Removed {removed_count} duplicate rows")
                    st.rerun()

            # Column operations
            with st.expander("Column Operations"):
                col1, col2 = st.columns(2)

                with col1:
                    st.write("**Add Column:**")
                    new_col_name = st.text_input("New column name:")
                    new_col_value = st.text_input("Default value:", value="")

                    if new_col_name and st.button("Add Column"):
                        df[new_col_name] = new_col_value
                        st.success(f"Added column: {new_col_name}")
                        st.rerun()

                with col2:
                    st.write("**Remove Column:**")
                    remove_col = st.selectbox("Select column to remove:", [""] + list(df.columns))

                    if remove_col and st.button("Remove Column"):
                        df = df.drop(columns=[remove_col])
                        st.success(f"Removed column: {remove_col}")
                        st.rerun()

            # Data summary
            with st.expander("Data Summary"):
                st.write("**Data Info:**")
                col1, col2 = st.columns(2)

                with col1:
                    st.write("**Basic Statistics:**")
                    st.write(df.describe())

                with col2:
                    st.write("**Data Types:**")
                    st.write(df.dtypes.to_frame("Type"))

                # Missing values
                missing_data = df.isnull().sum()
                if missing_data.sum() > 0:
                    st.write("**Missing Values:**")
                    st.write(missing_data[missing_data > 0])

            # Export options
            st.write("**Export Data:**")

            col1, col2, col3 = st.columns(3)

            with col1:
                if st.button("Export as CSV"):
                    csv_buffer = io.StringIO()
                    edited_df.to_csv(csv_buffer, index=False)

                    st.download_button(
                        label="Download CSV",
                        data=csv_buffer.getvalue(),
                        file_name=f"edited_{Path(uploaded_file.name).stem}.csv",
                        mime="text/csv"
                    )

            with col2:
                if st.button("Export as Excel"):
                    excel_buffer = io.BytesIO()
                    with pd.ExcelWriter(excel_buffer, engine='openpyxl') as writer:
                        edited_df.to_excel(writer, index=False, sheet_name='Sheet1')
                    excel_buffer.seek(0)

                    st.download_button(
                        label="Download Excel",
                        data=excel_buffer.getvalue(),
                        file_name=f"edited_{Path(uploaded_file.name).stem}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )

            with col3:
                if st.button("Export as JSON"):
                    json_data = edited_df.to_json(orient='records', indent=2)

                    st.download_button(
                        label="Download JSON",
                        data=json_data,
                        file_name=f"edited_{Path(uploaded_file.name).stem}.json",
                        mime="application/json"
                    )

        except Exception as e:
            st.error(f"Error processing file: {str(e)}")


def json_editor():
    """JSON file editor with validation"""
    st.write("### JSON Editor")

    # Input method
    input_method = st.radio(
        "Choose input method:",
        ["Upload JSON file", "Start with empty JSON"],
        horizontal=True
    )

    initial_json = "{}"
    filename = "data.json"

    if input_method == "Upload JSON file":
        uploaded_file = st.file_uploader("Upload JSON file", type=['json'], key="json_upload")

        if uploaded_file is not None:
            try:
                json_content = json.load(uploaded_file)
                initial_json = json.dumps(json_content, indent=2)
                filename = uploaded_file.name
                st.success(f"Loaded JSON file: {filename}")
            except json.JSONDecodeError as e:
                st.error(f"Invalid JSON file: {str(e)}")
                return
            except Exception as e:
                st.error(f"Error reading file: {str(e)}")
                return

    # JSON editor
    st.write("**Edit JSON:**")

    edited_json = st.text_area(
        "JSON Content:",
        value=initial_json,
        height=400,
        key="json_editor_content"
    )

    # JSON validation and formatting
    col1, col2, col3 = st.columns(3)

    with col1:
        if st.button("Validate JSON"):
            try:
                json.loads(edited_json)
                st.success("✅ Valid JSON")
            except json.JSONDecodeError as e:
                st.error(f"❌ Invalid JSON: {str(e)}")

    with col2:
        if st.button("Format JSON"):
            try:
                parsed = json.loads(edited_json)
                formatted = json.dumps(parsed, indent=2, sort_keys=True)
                st.session_state.json_editor_content = formatted
                st.success("JSON formatted!")
                st.rerun()
            except json.JSONDecodeError as e:
                st.error(f"Cannot format invalid JSON: {str(e)}")

    with col3:
        if st.button("Minify JSON"):
            try:
                parsed = json.loads(edited_json)
                minified = json.dumps(parsed, separators=(',', ':'))
                st.session_state.json_editor_content = minified
                st.success("JSON minified!")
                st.rerun()
            except json.JSONDecodeError as e:
                st.error(f"Cannot minify invalid JSON: {str(e)}")

    # JSON analysis
    try:
        parsed_json = json.loads(edited_json)

        with st.expander("JSON Analysis"):
            col1, col2 = st.columns(2)

            with col1:
                st.write("**Structure:**")
                st.json(parsed_json)

            with col2:
                st.write("**Statistics:**")

                def count_json_elements(obj, stats=None):
                    if stats is None:
                        stats = {"objects": 0, "arrays": 0, "strings": 0, "numbers": 0, "booleans": 0, "nulls": 0}

                    if isinstance(obj, dict):
                        stats["objects"] += 1
                        for value in obj.values():
                            count_json_elements(value, stats)
                    elif isinstance(obj, list):
                        stats["arrays"] += 1
                        for item in obj:
                            count_json_elements(item, stats)
                    elif isinstance(obj, str):
                        stats["strings"] += 1
                    elif isinstance(obj, (int, float)):
                        stats["numbers"] += 1
                    elif isinstance(obj, bool):
                        stats["booleans"] += 1
                    elif obj is None:
                        stats["nulls"] += 1

                    return stats

                stats = count_json_elements(parsed_json)

                for element_type, count in stats.items():
                    st.metric(element_type.title(), count)

    except json.JSONDecodeError:
        st.warning("Enter valid JSON to see analysis")

    # Export options
    st.write("**Export JSON:**")

    save_filename = st.text_input("Filename:", value=filename)
    if not save_filename.endswith('.json'):
        save_filename = f"{Path(save_filename).stem}.json"

    try:
        # Validate before export
        json.loads(edited_json)

        st.download_button(
            label="Download JSON File",
            data=edited_json,
            file_name=save_filename,
            mime="application/json"
        )

    except json.JSONDecodeError:
        st.warning("Fix JSON errors before downloading")


def image_metadata_editor():
    """Image metadata and EXIF editor"""
    st.write("### Image Metadata Editor")

    uploaded_image = st.file_uploader(
        "Upload image file",
        type=['jpg', 'jpeg', 'png', 'tiff'],
        key="image_meta_upload"
    )

    if uploaded_image is not None:
        try:
            image = Image.open(uploaded_image)

            # Display image
            col1, col2 = st.columns([1, 1])

            with col1:
                st.write("**Original Image:**")
                st.image(image, caption=uploaded_image.name, use_column_width=True)

            with col2:
                st.write("**Image Information:**")
                st.write(f"**Format:** {image.format}")
                st.write(f"**Size:** {image.size}")
                st.write(f"**Mode:** {image.mode}")

                # Basic EXIF data (if available)
                if hasattr(image, '_getexif') and image._getexif():
                    st.write("**EXIF Data Available:** Yes")

                    # Display some EXIF data
                    exif_data = image._getexif()
                    if exif_data:
                        st.write("**Key EXIF Tags:**")
                        for tag_id, value in list(exif_data.items())[:10]:  # Show first 10 tags
                            st.write(f"Tag {tag_id}: {value}")
                else:
                    st.write("**EXIF Data:** Not available or none")

            # Image editing options
            st.write("**Image Operations:**")

            tab1, tab2, tab3 = st.tabs(["Resize", "Rotate", "Convert"])

            with tab1:
                st.write("**Resize Image:**")

                col1, col2 = st.columns(2)
                with col1:
                    new_width = st.number_input("Width (px):", min_value=1, value=image.width)
                with col2:
                    new_height = st.number_input("Height (px):", min_value=1, value=image.height)

                maintain_aspect = st.checkbox("Maintain aspect ratio", value=True)

                if maintain_aspect:
                    aspect_ratio = image.width / image.height
                    if new_width != image.width:
                        new_height = int(new_width / aspect_ratio)
                    elif new_height != image.height:
                        new_width = int(new_height * aspect_ratio)

                if st.button("Resize Image"):
                    resized_image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)

                    # Convert to bytes for download
                    img_buffer = io.BytesIO()
                    resized_image.save(img_buffer, format=image.format)
                    img_buffer.seek(0)

                    st.download_button(
                        label="Download Resized Image",
                        data=img_buffer.getvalue(),
                        file_name=f"resized_{uploaded_image.name}",
                        mime=f"image/{image.format.lower()}"
                    )

                    st.success(f"Image resized to {new_width}×{new_height}")

            with tab2:
                st.write("**Rotate Image:**")

                rotation_angle = st.selectbox("Rotation angle:", [90, 180, 270])

                if st.button("Rotate Image"):
                    rotated_image = image.rotate(-rotation_angle, expand=True)

                    img_buffer = io.BytesIO()
                    rotated_image.save(img_buffer, format=image.format)
                    img_buffer.seek(0)

                    st.download_button(
                        label="Download Rotated Image",
                        data=img_buffer.getvalue(),
                        file_name=f"rotated_{uploaded_image.name}",
                        mime=f"image/{image.format.lower()}"
                    )

                    st.success(f"Image rotated {rotation_angle}°")

            with tab3:
                st.write("**Convert Format:**")

                target_format = st.selectbox("Target format:", ["PNG", "JPEG", "TIFF", "BMP", "WEBP"])

                if target_format == "JPEG" and image.mode in ("RGBA", "LA", "P"):
                    st.warning("Converting to JPEG will remove transparency")

                if st.button("Convert Format"):
                    if target_format == "JPEG" and image.mode in ("RGBA", "LA", "P"):
                        converted_image = image.convert("RGB")
                    else:
                        converted_image = image

                    img_buffer = io.BytesIO()
                    converted_image.save(img_buffer, format=target_format)
                    img_buffer.seek(0)

                    new_filename = f"{Path(uploaded_image.name).stem}.{target_format.lower()}"

                    st.download_button(
                        label=f"Download as {target_format}",
                        data=img_buffer.getvalue(),
                        file_name=new_filename,
                        mime=f"image/{target_format.lower()}"
                    )

                    st.success(f"Image converted to {target_format}")

        except Exception as e:
            st.error(f"Error processing image: {str(e)}")


def pdf_editor():
    """Basic PDF editor"""
    st.write("### PDF Editor (Basic)")

    st.info("PDF editing requires additional libraries like PyPDF2 or PyMuPDF")

    uploaded_pdf = st.file_uploader("Upload PDF file", type=['pdf'], key="pdf_edit")

    if uploaded_pdf is not None:
        st.write(f"**PDF File:** {uploaded_pdf.name}")
        st.write(f"**Size:** {uploaded_pdf.size} bytes")

        # PDF operations (mock interface)
        st.write("**Available Operations:**")

        col1, col2 = st.columns(2)

        with col1:
            st.write("**Page Operations:**")
            if st.button("Extract Pages"):
                st.info("Would extract specific page ranges")

            if st.button("Delete Pages"):
                st.info("Would remove specified pages")

            if st.button("Reorder Pages"):
                st.info("Would rearrange page order")

        with col2:
            st.write("**Content Operations:**")
            if st.button("Add Watermark"):
                st.info("Would add text/image watermark")

            if st.button("Merge with Another PDF"):
                st.info("Would combine with another PDF")

            if st.button("Extract Text"):
                st.info("Would extract all text content")

        st.warning("Full PDF editing functionality requires PyPDF2, PyMuPDF, or similar libraries.")


def batch_renamer():
    """Batch file renaming utility"""
    st.write("### Batch File Renamer")

    uploaded_files = st.file_uploader(
        "Upload files to rename",
        accept_multiple_files=True,
        key="batch_rename_upload"
    )

    if uploaded_files:
        st.write(f"**Selected {len(uploaded_files)} files:**")

        # Display current filenames
        original_names = [file.name for file in uploaded_files]
        for i, name in enumerate(original_names):
            st.write(f"{i + 1}. {name}")

        st.write("**Renaming Options:**")

        # Renaming method
        rename_method = st.selectbox(
            "Renaming method:",
            ["Add prefix/suffix", "Sequential numbering", "Find and replace", "Custom pattern"]
        )

        new_names = []

        if rename_method == "Add prefix/suffix":
            col1, col2 = st.columns(2)
            with col1:
                prefix = st.text_input("Prefix:", value="")
            with col2:
                suffix = st.text_input("Suffix (before extension):", value="")

            for name in original_names:
                stem = Path(name).stem
                ext = Path(name).suffix
                new_name = f"{prefix}{stem}{suffix}{ext}"
                new_names.append(new_name)

        elif rename_method == "Sequential numbering":
            col1, col2, col3 = st.columns(3)
            with col1:
                base_name = st.text_input("Base name:", value="file")
            with col2:
                start_number = st.number_input("Start number:", min_value=0, value=1)
            with col3:
                padding = st.number_input("Number padding:", min_value=1, max_value=6, value=3)

            for i, name in enumerate(original_names):
                ext = Path(name).suffix
                number = str(start_number + i).zfill(padding)
                new_name = f"{base_name}_{number}{ext}"
                new_names.append(new_name)

        elif rename_method == "Find and replace":
            col1, col2 = st.columns(2)
            with col1:
                find_text = st.text_input("Find text:")
            with col2:
                replace_text = st.text_input("Replace with:")

            for name in original_names:
                if find_text:
                    new_name = name.replace(find_text, replace_text)
                else:
                    new_name = name
                new_names.append(new_name)

        elif rename_method == "Custom pattern":
            st.write("**Pattern Variables:**")
            st.write("- `{n}` = sequential number")
            st.write("- `{name}` = original filename (without extension)")
            st.write("- `{ext}` = file extension")

            pattern = st.text_input("Pattern:", value="{name}_{n:03d}{ext}")

            for i, name in enumerate(original_names):
                stem = Path(name).stem
                ext = Path(name).suffix
                try:
                    new_name = pattern.format(n=i + 1, name=stem, ext=ext)
                except:
                    new_name = name  # Fallback to original name if pattern fails
                new_names.append(new_name)

        # Preview new names
        if new_names:
            st.write("**Rename Preview:**")

            preview_df = pd.DataFrame({
                "Original": original_names,
                "New Name": new_names
            })

            st.dataframe(preview_df, use_container_width=True)

            # Generate renamed files for download
            if st.button("Generate Renamed Files"):
                st.write("**Download Renamed Files:**")

                for i, (file, new_name) in enumerate(zip(uploaded_files, new_names)):
                    st.download_button(
                        label=f"📄 {new_name}",
                        data=file.getvalue(),
                        file_name=new_name,
                        key=f"renamed_{i}"
                    )

                st.success(f"Generated {len(uploaded_files)} renamed files!")
