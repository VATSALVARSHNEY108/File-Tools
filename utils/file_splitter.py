import streamlit as st
import io
import tempfile
from pathlib import Path
import pandas as pd


def splitting_merging_tools():
    """File splitting and merging tools"""

    st.subheader("✂️ File Splitting & Merging Tools")

    # Tool selection
    tool_type = st.selectbox(
        "Select splitting/merging tool:",
        [
            "File Splitter",
            "File Merger",
            "PDF Split & Merge",
            "CSV/Excel Operations",
            "Text File Operations"
        ]
    )

    if tool_type == "File Splitter":
        file_splitter()
    elif tool_type == "File Merger":
        file_merger()
    elif tool_type == "PDF Split & Merge":
        pdf_split_merge()
    elif tool_type == "CSV/Excel Operations":
        csv_excel_operations()
    elif tool_type == "Text File Operations":
        text_operations()


def file_splitter():
    """Split large files into smaller chunks"""
    st.write("### File Splitter")

    uploaded_file = st.file_uploader("Upload file to split", key="file_splitter")

    if uploaded_file is not None:
        file_size = uploaded_file.size
        st.write(f"**File:** {uploaded_file.name}")
        st.write(f"**Size:** {format_file_size(file_size)}")

        # Split options
        col1, col2 = st.columns(2)

        with col1:
            split_method = st.radio(
                "Split method:",
                ["By file size", "By number of parts"]
            )

        with col2:
            if split_method == "By file size":
                chunk_size_mb = st.number_input("Chunk size (MB):", min_value=1, max_value=100, value=10)
                chunk_size = chunk_size_mb * 1024 * 1024
                num_chunks = (file_size + chunk_size - 1) // chunk_size
                st.write(f"Will create {num_chunks} chunks")
            else:
                num_chunks = st.number_input("Number of parts:", min_value=2, max_value=50, value=5)
                chunk_size = file_size // num_chunks
                st.write(f"Each chunk ≈ {format_file_size(chunk_size)}")

        if st.button("Split File"):
            try:
                file_data = uploaded_file.getvalue()
                file_name = Path(uploaded_file.name).stem
                file_ext = Path(uploaded_file.name).suffix

                st.write("**Download split files:**")

                for i in range(num_chunks):
                    start_pos = i * chunk_size
                    end_pos = min((i + 1) * chunk_size, len(file_data))
                    chunk_data = file_data[start_pos:end_pos]

                    chunk_filename = f"{file_name}_part{i + 1:03d}{file_ext}"

                    st.download_button(
                        label=f"📄 {chunk_filename} ({format_file_size(len(chunk_data))})",
                        data=chunk_data,
                        file_name=chunk_filename,
                        key=f"chunk_{i}"
                    )

                st.success(f"File split into {num_chunks} parts successfully!")

            except Exception as e:
                st.error(f"Error splitting file: {str(e)}")


def file_merger():
    """Merge multiple files into one"""
    st.write("### File Merger")

    uploaded_files = st.file_uploader(
        "Upload files to merge (in order)",
        accept_multiple_files=True,
        key="file_merger"
    )

    if uploaded_files:
        st.write(f"**Selected {len(uploaded_files)} files for merging:**")

        total_size = 0
        for i, file in enumerate(uploaded_files):
            st.write(f"{i + 1}. {file.name} ({format_file_size(file.size)})")
            total_size += file.size

        st.write(f"**Combined size:** {format_file_size(total_size)}")

        # Merge options
        col1, col2 = st.columns(2)

        with col1:
            output_filename = st.text_input("Output filename:", value="merged_file.bin")

        with col2:
            merge_method = st.selectbox(
                "Merge method:",
                ["Binary concatenation", "With separators"]
            )

        if merge_method == "With separators":
            separator = st.text_input("Separator (for text files):", value="\n---\n")

        if st.button("Merge Files"):
            try:
                merged_data = io.BytesIO()

                for i, file in enumerate(uploaded_files):
                    file_data = file.getvalue()
                    merged_data.write(file_data)

                    # Add separator if not the last file
                    if merge_method == "With separators" and i < len(uploaded_files) - 1:
                        merged_data.write(separator.encode('utf-8'))

                merged_data.seek(0)

                st.download_button(
                    label="Download Merged File",
                    data=merged_data.getvalue(),
                    file_name=output_filename,
                    mime="application/octet-stream"
                )

                st.success(f"Successfully merged {len(uploaded_files)} files!")

            except Exception as e:
                st.error(f"Error merging files: {str(e)}")


def pdf_split_merge():
    """PDF splitting and merging operations"""
    st.write("### PDF Split & Merge")

    tab1, tab2 = st.tabs(["Split PDF", "Merge PDFs"])

    with tab1:
        st.write("**Split PDF Pages**")

        pdf_file = st.file_uploader("Upload PDF to split", type=['pdf'], key="pdf_split")

        if pdf_file is not None:
            st.warning("PDF splitting requires PyPDF2 or similar library.")
            st.info("This would allow splitting by page ranges, odd/even pages, or individual pages.")

            # Mock interface for PDF splitting
            col1, col2 = st.columns(2)

            with col1:
                split_method = st.selectbox(
                    "Split method:",
                    ["Individual pages", "Page ranges", "Even/Odd pages", "Every N pages"]
                )

            with col2:
                if split_method == "Page ranges":
                    page_ranges = st.text_input("Page ranges (e.g., 1-5,10-15):", "1-5")
                elif split_method == "Every N pages":
                    pages_per_file = st.number_input("Pages per file:", min_value=1, value=5)

            if st.button("Split PDF"):
                st.info(f"Would split PDF using method: {split_method}")
                st.warning("Requires PyPDF2/PyMuPDF implementation.")

    with tab2:
        st.write("**Merge PDF Files**")

        pdf_files = st.file_uploader(
            "Upload PDF files to merge",
            type=['pdf'],
            accept_multiple_files=True,
            key="pdf_merge"
        )

        if pdf_files:
            st.write(f"**Selected {len(pdf_files)} PDF files:**")
            for i, file in enumerate(pdf_files):
                st.write(f"{i + 1}. {file.name}")

            # Merge options
            output_name = st.text_input("Output PDF name:", "merged_document.pdf")

            if st.button("Merge PDFs"):
                st.warning("PDF merging requires PyPDF2 or similar library.")
                st.info(f"Would merge {len(pdf_files)} PDF files into {output_name}")


def csv_excel_operations():
    """CSV and Excel file operations"""
    st.write("### CSV/Excel Operations")

    operation = st.selectbox(
        "Select operation:",
        ["Split CSV by rows", "Split CSV by columns", "Merge CSV files", "Excel sheet operations"]
    )

    if operation == "Split CSV by rows":
        csv_row_splitter()
    elif operation == "Split CSV by columns":
        csv_column_splitter()
    elif operation == "Merge CSV files":
        csv_merger()
    elif operation == "Excel sheet operations":
        excel_operations()


def csv_row_splitter():
    """Split CSV file by rows"""
    st.write("**Split CSV by Rows**")

    csv_file = st.file_uploader("Upload CSV file", type=['csv'], key="csv_row_split")

    if csv_file is not None:
        try:
            df = pd.read_csv(csv_file)
            total_rows = len(df)

            st.write(f"**CSV Info:**")
            st.write(f"- Rows: {total_rows}")
            st.write(f"- Columns: {len(df.columns)}")

            # Display preview
            st.write("**Data Preview:**")
            st.dataframe(df.head())

            # Split options
            col1, col2 = st.columns(2)

            with col1:
                split_method = st.radio(
                    "Split method:",
                    ["By number of rows", "By number of files"]
                )

            with col2:
                if split_method == "By number of rows":
                    rows_per_file = st.number_input("Rows per file:", min_value=1, max_value=total_rows,
                                                    value=min(1000, total_rows // 2))
                    num_files = (total_rows + rows_per_file - 1) // rows_per_file
                    st.write(f"Will create {num_files} files")
                else:
                    num_files = st.number_input("Number of files:", min_value=2, max_value=20, value=5)
                    rows_per_file = total_rows // num_files
                    st.write(f"≈ {rows_per_file} rows per file")

            if st.button("Split CSV"):
                try:
                    st.write("**Download split CSV files:**")

                    for i in range(num_files):
                        start_row = i * rows_per_file
                        end_row = min((i + 1) * rows_per_file, total_rows)

                        if start_row >= total_rows:
                            break

                        chunk_df = df.iloc[start_row:end_row]

                        # Convert to CSV
                        csv_buffer = io.StringIO()
                        chunk_df.to_csv(csv_buffer, index=False)

                        filename = f"{Path(csv_file.name).stem}_part{i + 1}.csv"

                        st.download_button(
                            label=f"📊 {filename} ({len(chunk_df)} rows)",
                            data=csv_buffer.getvalue(),
                            file_name=filename,
                            mime="text/csv",
                            key=f"csv_chunk_{i}"
                        )

                    st.success(f"CSV split into {num_files} files successfully!")

                except Exception as e:
                    st.error(f"Error splitting CSV: {str(e)}")

        except Exception as e:
            st.error(f"Error reading CSV file: {str(e)}")


def csv_column_splitter():
    """Split CSV file by columns"""
    st.write("**Split CSV by Columns**")

    csv_file = st.file_uploader("Upload CSV file", type=['csv'], key="csv_col_split")

    if csv_file is not None:
        try:
            df = pd.read_csv(csv_file)

            st.write(f"**Columns in CSV ({len(df.columns)}):**")

            # Column selection for splitting
            selected_columns = st.multiselect(
                "Select columns to extract:",
                df.columns.tolist(),
                default=df.columns.tolist()[:3] if len(df.columns) >= 3 else df.columns.tolist()
            )

            if selected_columns:
                preview_df = df[selected_columns]
                st.write("**Preview of selected columns:**")
                st.dataframe(preview_df.head())

                if st.button("Extract Selected Columns"):
                    csv_buffer = io.StringIO()
                    preview_df.to_csv(csv_buffer, index=False)

                    filename = f"{Path(csv_file.name).stem}_selected_columns.csv"

                    st.download_button(
                        label=f"Download Extracted CSV",
                        data=csv_buffer.getvalue(),
                        file_name=filename,
                        mime="text/csv"
                    )

                    st.success(f"Extracted {len(selected_columns)} columns successfully!")

        except Exception as e:
            st.error(f"Error processing CSV file: {str(e)}")


def csv_merger():
    """Merge multiple CSV files"""
    st.write("**Merge CSV Files**")

    csv_files = st.file_uploader(
        "Upload CSV files to merge",
        type=['csv'],
        accept_multiple_files=True,
        key="csv_merge"
    )

    if csv_files:
        merge_method = st.selectbox(
            "Merge method:",
            ["Vertical (append rows)", "Horizontal (join columns)"]
        )

        try:
            dataframes = []
            for csv_file in csv_files:
                df = pd.read_csv(csv_file)
                dataframes.append(df)
                st.write(f"• {csv_file.name}: {len(df)} rows, {len(df.columns)} columns")

            if st.button("Merge CSV Files"):
                if merge_method == "Vertical (append rows)":
                    merged_df = pd.concat(dataframes, ignore_index=True)
                else:
                    # Horizontal merge (assuming same number of rows)
                    merged_df = pd.concat(dataframes, axis=1)

                st.write("**Merged Data Preview:**")
                st.dataframe(merged_df.head())

                # Download merged CSV
                csv_buffer = io.StringIO()
                merged_df.to_csv(csv_buffer, index=False)

                st.download_button(
                    label="Download Merged CSV",
                    data=csv_buffer.getvalue(),
                    file_name="merged_data.csv",
                    mime="text/csv"
                )

                st.success(f"Successfully merged {len(csv_files)} CSV files!")
                st.write(f"Result: {len(merged_df)} rows, {len(merged_df.columns)} columns")

        except Exception as e:
            st.error(f"Error merging CSV files: {str(e)}")


def excel_operations():
    """Excel file operations"""
    st.write("**Excel Sheet Operations**")

    excel_file = st.file_uploader("Upload Excel file", type=['xlsx', 'xls'], key="excel_ops")

    if excel_file is not None:
        try:
            # Read all sheets
            excel_data = pd.read_excel(excel_file, sheet_name=None)
            sheet_names = list(excel_data.keys())

            st.write(f"**Sheets in Excel file ({len(sheet_names)}):**")
            for sheet in sheet_names:
                rows = len(excel_data[sheet])
                cols = len(excel_data[sheet].columns)
                st.write(f"• {sheet}: {rows} rows, {cols} columns")

            operation = st.selectbox(
                "Select operation:",
                ["Extract specific sheets", "Split into separate files", "Combine all sheets"]
            )

            if operation == "Extract specific sheets":
                selected_sheets = st.multiselect("Select sheets to extract:", sheet_names)

                if selected_sheets and st.button("Extract Sheets"):
                    for sheet_name in selected_sheets:
                        csv_buffer = io.StringIO()
                        excel_data[sheet_name].to_csv(csv_buffer, index=False)

                        st.download_button(
                            label=f"📊 {sheet_name}.csv",
                            data=csv_buffer.getvalue(),
                            file_name=f"{sheet_name}.csv",
                            mime="text/csv",
                            key=f"sheet_{sheet_name}"
                        )

                    st.success(f"Extracted {len(selected_sheets)} sheets as CSV files!")

            elif operation == "Split into separate files":
                if st.button("Split All Sheets"):
                    for sheet_name in sheet_names:
                        csv_buffer = io.StringIO()
                        excel_data[sheet_name].to_csv(csv_buffer, index=False)

                        st.download_button(
                            label=f"📊 {sheet_name}.csv",
                            data=csv_buffer.getvalue(),
                            file_name=f"{sheet_name}.csv",
                            mime="text/csv",
                            key=f"split_{sheet_name}"
                        )

                    st.success(f"Split {len(sheet_names)} sheets into separate CSV files!")

            elif operation == "Combine all sheets":
                if st.button("Combine All Sheets"):
                    combined_df = pd.concat(excel_data.values(), ignore_index=True)

                    csv_buffer = io.StringIO()
                    combined_df.to_csv(csv_buffer, index=False)

                    st.download_button(
                        label="Download Combined CSV",
                        data=csv_buffer.getvalue(),
                        file_name="combined_sheets.csv",
                        mime="text/csv"
                    )

                    st.success(f"Combined {len(sheet_names)} sheets into one CSV file!")
                    st.write(f"Result: {len(combined_df)} rows, {len(combined_df.columns)} columns")

        except Exception as e:
            st.error(f"Error processing Excel file: {str(e)}")


def text_operations():
    """Text file splitting and joining operations"""
    st.write("### Text File Operations")

    operation = st.selectbox(
        "Select text operation:",
        ["Split text file", "Join text files", "Line-based operations"]
    )

    if operation == "Split text file":
        text_splitter()
    elif operation == "Join text files":
        text_joiner()
    elif operation == "Line-based operations":
        line_operations()


def text_splitter():
    """Split text files by various criteria"""
    st.write("**Split Text File**")

    text_file = st.file_uploader("Upload text file", type=['txt'], key="text_split")

    if text_file is not None:
        try:
            text_content = text_file.read().decode('utf-8')
            lines = text_content.split('\n')

            st.write(f"**File info:**")
            st.write(f"- Characters: {len(text_content)}")
            st.write(f"- Lines: {len(lines)}")
            st.write(f"- Words: {len(text_content.split())}")

            # Preview
            st.write("**Content preview:**")
            st.text_area("", text_content[:500] + "..." if len(text_content) > 500 else text_content, height=150)

            # Split options
            split_by = st.selectbox(
                "Split by:",
                ["Number of lines", "Number of characters", "Custom delimiter", "Paragraphs"]
            )

            if split_by == "Number of lines":
                lines_per_file = st.number_input("Lines per file:", min_value=1, value=100)
                num_files = (len(lines) + lines_per_file - 1) // lines_per_file
                st.write(f"Will create {num_files} files")

                if st.button("Split Text"):
                    for i in range(num_files):
                        start_line = i * lines_per_file
                        end_line = min((i + 1) * lines_per_file, len(lines))
                        chunk_lines = lines[start_line:end_line]
                        chunk_text = '\n'.join(chunk_lines)

                        filename = f"{Path(text_file.name).stem}_part{i + 1}.txt"

                        st.download_button(
                            label=f"📄 {filename} ({len(chunk_lines)} lines)",
                            data=chunk_text,
                            file_name=filename,
                            mime="text/plain",
                            key=f"text_chunk_{i}"
                        )

                    st.success(f"Text split into {num_files} files!")

            elif split_by == "Custom delimiter":
                delimiter = st.text_input("Enter delimiter:", value="---")
                if delimiter and st.button("Split by Delimiter"):
                    chunks = text_content.split(delimiter)

                    for i, chunk in enumerate(chunks):
                        if chunk.strip():  # Skip empty chunks
                            filename = f"{Path(text_file.name).stem}_section{i + 1}.txt"

                            st.download_button(
                                label=f"📄 {filename}",
                                data=chunk.strip(),
                                file_name=filename,
                                mime="text/plain",
                                key=f"delim_chunk_{i}"
                            )

                    st.success(f"Text split into {len(chunks)} sections!")

        except Exception as e:
            st.error(f"Error processing text file: {str(e)}")


def text_joiner():
    """Join multiple text files"""
    st.write("**Join Text Files**")

    text_files = st.file_uploader(
        "Upload text files to join",
        type=['txt'],
        accept_multiple_files=True,
        key="text_join"
    )

    if text_files:
        st.write(f"**Selected {len(text_files)} files:**")
        for file in text_files:
            st.write(f"• {file.name}")

        # Join options
        separator = st.text_input("Separator between files:", value="\n\n---\n\n")
        add_filenames = st.checkbox("Add filename headers", value=True)

        if st.button("Join Text Files"):
            try:
                joined_content = []

                for i, file in enumerate(text_files):
                    content = file.read().decode('utf-8')

                    if add_filenames:
                        header = f"\n=== {file.name} ===\n"
                        joined_content.append(header + content)
                    else:
                        joined_content.append(content)

                final_content = separator.join(joined_content)

                st.download_button(
                    label="Download Joined Text File",
                    data=final_content,
                    file_name="joined_text.txt",
                    mime="text/plain"
                )

                st.success(f"Successfully joined {len(text_files)} text files!")

            except Exception as e:
                st.error(f"Error joining text files: {str(e)}")


def line_operations():
    """Line-based text operations"""
    st.write("**Line-based Operations**")

    text_file = st.file_uploader("Upload text file", type=['txt'], key="line_ops")

    if text_file is not None:
        try:
            text_content = text_file.read().decode('utf-8')
            lines = text_content.split('\n')

            st.write(f"File has {len(lines)} lines")

            operation = st.selectbox(
                "Select operation:",
                ["Extract line range", "Remove empty lines", "Sort lines", "Remove duplicates", "Filter by pattern"]
            )

            if operation == "Extract line range":
                col1, col2 = st.columns(2)
                with col1:
                    start_line = st.number_input("Start line:", min_value=1, max_value=len(lines), value=1)
                with col2:
                    end_line = st.number_input("End line:", min_value=start_line, max_value=len(lines),
                                               value=min(100, len(lines)))

                if st.button("Extract Lines"):
                    extracted_lines = lines[start_line - 1:end_line]
                    result_text = '\n'.join(extracted_lines)

                    st.download_button(
                        label=f"Download Lines {start_line}-{end_line}",
                        data=result_text,
                        file_name=f"{Path(text_file.name).stem}_lines_{start_line}_{end_line}.txt",
                        mime="text/plain"
                    )

            elif operation == "Remove empty lines":
                if st.button("Remove Empty Lines"):
                    non_empty_lines = [line for line in lines if line.strip()]
                    result_text = '\n'.join(non_empty_lines)

                    st.write(f"Removed {len(lines) - len(non_empty_lines)} empty lines")

                    st.download_button(
                        label="Download Cleaned Text",
                        data=result_text,
                        file_name=f"{Path(text_file.name).stem}_no_empty.txt",
                        mime="text/plain"
                    )

            elif operation == "Sort lines":
                sort_order = st.selectbox("Sort order:", ["Ascending", "Descending"])

                if st.button("Sort Lines"):
                    sorted_lines = sorted(lines, reverse=(sort_order == "Descending"))
                    result_text = '\n'.join(sorted_lines)

                    st.download_button(
                        label="Download Sorted Text",
                        data=result_text,
                        file_name=f"{Path(text_file.name).stem}_sorted.txt",
                        mime="text/plain"
                    )

            elif operation == "Remove duplicates":
                if st.button("Remove Duplicate Lines"):
                    unique_lines = []
                    seen = set()
                    for line in lines:
                        if line not in seen:
                            unique_lines.append(line)
                            seen.add(line)

                    result_text = '\n'.join(unique_lines)
                    st.write(f"Removed {len(lines) - len(unique_lines)} duplicate lines")

                    st.download_button(
                        label="Download Deduplicated Text",
                        data=result_text,
                        file_name=f"{Path(text_file.name).stem}_unique.txt",
                        mime="text/plain"
                    )

        except Exception as e:
            st.error(f"Error processing text file: {str(e)}")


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
