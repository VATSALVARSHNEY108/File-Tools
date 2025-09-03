import streamlit as st
import tempfile
import os
from pathlib import Path
import pandas as pd
from PIL import Image
import json
import csv
import io


def file_conversion_tools():
    """File conversion tools interface"""

    st.subheader("🔄 File Conversion Tools")

    # Conversion type selection
    conversion_type = st.selectbox(
        "Select conversion type:",
        [
            "PDF to Excel/Excel to PDF",
            "Image to PDF/PDF to Image",
            "CSV to Excel/Excel to CSV",
            "JSON to CSV/CSV to JSON",
            "Text to PDF",
            "Image Format Conversion",
            "Document Format Converter"
        ]
    )

    if conversion_type == "PDF to Excel/Excel to PDF":
        pdf_excel_converter()
    elif conversion_type == "Image to PDF/PDF to Image":
        image_pdf_converter()
    elif conversion_type == "CSV to Excel/Excel to CSV":
        csv_excel_converter()
    elif conversion_type == "JSON to CSV/CSV to JSON":
        json_csv_converter()
    elif conversion_type == "Text to PDF":
        text_pdf_converter()
    elif conversion_type == "Image Format Conversion":
        image_format_converter()
    elif conversion_type == "Document Format Converter":
        document_converter()


def pdf_excel_converter():
    """Convert between PDF and Excel formats"""
    st.write("### PDF ↔ Excel Converter")

    col1, col2 = st.columns(2)

    with col1:
        st.write("**PDF to Excel**")
        pdf_file = st.file_uploader("Upload PDF file", type=['pdf'], key="pdf_to_excel")

        if pdf_file is not None:
            if st.button("Convert PDF to Excel", key="pdf_excel_btn"):
                try:
                    # This would require pdfplumber or similar library
                    st.warning("PDF to Excel conversion requires additional libraries. Please install pdfplumber.")
                    st.info("For now, this is a placeholder for PDF table extraction to Excel.")
                except Exception as e:
                    st.error(f"Error converting PDF to Excel: {str(e)}")

    with col2:
        st.write("**Excel to PDF**")
        excel_file = st.file_uploader("Upload Excel file", type=['xlsx', 'xls'], key="excel_to_pdf")

        if excel_file is not None:
            if st.button("Convert Excel to PDF", key="excel_pdf_btn"):
                try:
                    # Read Excel file
                    df = pd.read_excel(excel_file)

                    # Convert to HTML then to PDF (requires reportlab)
                    html_string = df.to_html(index=False)
                    st.success("Excel file processed successfully!")
                    st.write("Preview of Excel data:")
                    st.dataframe(df)
                    st.warning("PDF generation requires reportlab library for full implementation.")

                except Exception as e:
                    st.error(f"Error converting Excel to PDF: {str(e)}")


def image_pdf_converter():
    """Convert between images and PDF"""
    st.write("### Image ↔ PDF Converter")

    col1, col2 = st.columns(2)

    with col1:
        st.write("**Images to PDF**")
        image_files = st.file_uploader(
            "Upload image files",
            type=['png', 'jpg', 'jpeg', 'bmp', 'tiff'],
            accept_multiple_files=True,
            key="images_to_pdf"
        )

        if image_files:
            if st.button("Convert Images to PDF", key="img_pdf_btn"):
                try:
                    from reportlab.pdfgen import canvas
                    from reportlab.lib.pagesizes import letter

                    # Create PDF
                    buffer = io.BytesIO()
                    pdf = canvas.Canvas(buffer, pagesize=letter)

                    for img_file in image_files:
                        img = Image.open(img_file)
                        # Convert to RGB if necessary
                        if img.mode != 'RGB':
                            img = img.convert('RGB')

                        # Save image temporarily
                        temp_img_path = f"/tmp/{img_file.name}"
                        img.save(temp_img_path)

                        # Add to PDF
                        pdf.drawImage(temp_img_path, 50, 50, width=500, height=700, preserveAspectRatio=True)
                        pdf.showPage()

                        # Clean up temp file
                        os.remove(temp_img_path)

                    pdf.save()
                    buffer.seek(0)

                    st.download_button(
                        label="Download PDF",
                        data=buffer.getvalue(),
                        file_name="converted_images.pdf",
                        mime="application/pdf"
                    )

                except ImportError:
                    st.warning("reportlab library required for PDF generation. Using alternative method...")
                    st.info(f"Selected {len(image_files)} images for conversion.")
                except Exception as e:
                    st.error(f"Error converting images to PDF: {str(e)}")

    with col2:
        st.write("**PDF to Images**")
        pdf_file = st.file_uploader("Upload PDF file", type=['pdf'], key="pdf_to_images")

        if pdf_file is not None:
            if st.button("Convert PDF to Images", key="pdf_img_btn"):
                try:
                    st.warning("PDF to Images conversion requires pdf2image library.")
                    st.info("This feature would extract each page as a separate image.")
                except Exception as e:
                    st.error(f"Error converting PDF to images: {str(e)}")


def csv_excel_converter():
    """Convert between CSV and Excel formats"""
    st.write("### CSV ↔ Excel Converter")

    col1, col2 = st.columns(2)

    with col1:
        st.write("**CSV to Excel**")
        csv_file = st.file_uploader("Upload CSV file", type=['csv'], key="csv_to_excel")

        if csv_file is not None:
            try:
                # Read CSV
                df = pd.read_csv(csv_file)
                st.write("CSV Preview:")
                st.dataframe(df.head())

                if st.button("Convert to Excel", key="csv_excel_btn"):
                    # Convert to Excel
                    buffer = io.BytesIO()
                    with pd.ExcelWriter(buffer, engine='openpyxl') as writer:
                        df.to_excel(writer, index=False, sheet_name='Sheet1')
                    buffer.seek(0)

                    st.download_button(
                        label="Download Excel file",
                        data=buffer.getvalue(),
                        file_name=f"{Path(csv_file.name).stem}.xlsx",
                        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    )

            except Exception as e:
                st.error(f"Error processing CSV file: {str(e)}")

    with col2:
        st.write("**Excel to CSV**")
        excel_file = st.file_uploader("Upload Excel file", type=['xlsx', 'xls'], key="excel_to_csv")

        if excel_file is not None:
            try:
                # Read Excel
                df = pd.read_excel(excel_file)
                st.write("Excel Preview:")
                st.dataframe(df.head())

                if st.button("Convert to CSV", key="excel_csv_btn"):
                    # Convert to CSV
                    csv_buffer = io.StringIO()
                    df.to_csv(csv_buffer, index=False)

                    st.download_button(
                        label="Download CSV file",
                        data=csv_buffer.getvalue(),
                        file_name=f"{Path(excel_file.name).stem}.csv",
                        mime="text/csv"
                    )

            except Exception as e:
                st.error(f"Error processing Excel file: {str(e)}")


def json_csv_converter():
    """Convert between JSON and CSV formats"""
    st.write("### JSON ↔ CSV Converter")

    col1, col2 = st.columns(2)

    with col1:
        st.write("**JSON to CSV**")
        json_file = st.file_uploader("Upload JSON file", type=['json'], key="json_to_csv")

        if json_file is not None:
            try:
                # Read JSON
                json_data = json.load(json_file)

                # Convert to DataFrame
                if isinstance(json_data, list):
                    df = pd.DataFrame(json_data)
                elif isinstance(json_data, dict):
                    df = pd.DataFrame([json_data])
                else:
                    st.error("Unsupported JSON format")
                    return

                st.write("JSON Preview:")
                st.dataframe(df.head())

                if st.button("Convert to CSV", key="json_csv_btn"):
                    csv_buffer = io.StringIO()
                    df.to_csv(csv_buffer, index=False)

                    st.download_button(
                        label="Download CSV file",
                        data=csv_buffer.getvalue(),
                        file_name=f"{Path(json_file.name).stem}.csv",
                        mime="text/csv"
                    )

            except Exception as e:
                st.error(f"Error processing JSON file: {str(e)}")

    with col2:
        st.write("**CSV to JSON**")
        csv_file = st.file_uploader("Upload CSV file", type=['csv'], key="csv_to_json")

        if csv_file is not None:
            try:
                # Read CSV
                df = pd.read_csv(csv_file)
                st.write("CSV Preview:")
                st.dataframe(df.head())

                if st.button("Convert to JSON", key="csv_json_btn"):
                    # Convert to JSON
                    json_data = df.to_json(orient='records', indent=2)

                    st.download_button(
                        label="Download JSON file",
                        data=json_data,
                        file_name=f"{Path(csv_file.name).stem}.json",
                        mime="application/json"
                    )

            except Exception as e:
                st.error(f"Error processing CSV file: {str(e)}")


def text_pdf_converter():
    """Convert text to PDF"""
    st.write("### Text to PDF Converter")

    # Text input methods
    input_method = st.radio("Choose input method:", ["Upload text file", "Enter text directly"])

    text_content = ""

    if input_method == "Upload text file":
        text_file = st.file_uploader("Upload text file", type=['txt'], key="text_file")
        if text_file is not None:
            text_content = str(text_file.read(), "utf-8")
            st.text_area("Text content preview:",
                         text_content[:500] + "..." if len(text_content) > 500 else text_content, height=200)
    else:
        text_content = st.text_area("Enter your text:", height=200)

    if text_content and st.button("Convert Text to PDF"):
        try:
            from reportlab.pdfgen import canvas
            from reportlab.lib.pagesizes import letter
            from reportlab.lib.utils import simpleSplit

            buffer = io.BytesIO()
            pdf = canvas.Canvas(buffer, pagesize=letter)

            # Text wrapping and PDF generation
            lines = text_content.split('\n')
            y_position = 750

            for line in lines:
                wrapped_lines = simpleSplit(line, 'Helvetica', 12, 500)
                for wrapped_line in wrapped_lines:
                    if y_position < 50:  # Start new page
                        pdf.showPage()
                        y_position = 750
                    pdf.drawString(50, y_position, wrapped_line)
                    y_position -= 15

            pdf.save()
            buffer.seek(0)

            st.download_button(
                label="Download PDF",
                data=buffer.getvalue(),
                file_name="text_to_pdf.pdf",
                mime="application/pdf"
            )

        except ImportError:
            st.warning("reportlab library required for PDF generation.")
            st.info("Text content ready for conversion.")
        except Exception as e:
            st.error(f"Error converting text to PDF: {str(e)}")


def image_format_converter():
    """Convert between different image formats"""
    st.write("### Image Format Converter")

    uploaded_image = st.file_uploader(
        "Upload image file",
        type=['png', 'jpg', 'jpeg', 'bmp', 'tiff', 'webp'],
        key="image_format_conv"
    )

    if uploaded_image is not None:
        # Display original image
        image = Image.open(uploaded_image)
        col1, col2 = st.columns(2)

        with col1:
            st.write("**Original Image**")
            st.image(image, caption=f"Original: {uploaded_image.name}")
            st.write(f"Format: {image.format}")
            st.write(f"Size: {image.size}")
            st.write(f"Mode: {image.mode}")

        with col2:
            st.write("**Convert To**")
            target_format = st.selectbox(
                "Select target format:",
                ["PNG", "JPEG", "BMP", "TIFF", "WEBP"]
            )

            if target_format == "JPEG" and image.mode in ("RGBA", "LA", "P"):
                st.warning("Converting transparent image to JPEG. Transparency will be lost.")

            if st.button("Convert Image"):
                try:
                    # Convert image
                    if target_format == "JPEG" and image.mode in ("RGBA", "LA", "P"):
                        # Convert to RGB for JPEG
                        converted_image = image.convert("RGB")
                    else:
                        converted_image = image

                    # Save to buffer
                    buffer = io.BytesIO()
                    converted_image.save(buffer, format=target_format)
                    buffer.seek(0)

                    # Generate filename
                    original_name = Path(uploaded_image.name).stem
                    new_filename = f"{original_name}.{target_format.lower()}"

                    # Determine MIME type
                    mime_types = {
                        "PNG": "image/png",
                        "JPEG": "image/jpeg",
                        "BMP": "image/bmp",
                        "TIFF": "image/tiff",
                        "WEBP": "image/webp"
                    }

                    st.download_button(
                        label=f"Download {target_format}",
                        data=buffer.getvalue(),
                        file_name=new_filename,
                        mime=mime_types[target_format]
                    )

                    st.success(f"Image converted to {target_format} successfully!")

                except Exception as e:
                    st.error(f"Error converting image: {str(e)}")


def document_converter():
    """Document format converter placeholder"""
    st.write("### Document Format Converter")
    st.info("This feature supports conversion between various document formats.")

    # Document converter options
    conversion_options = [
        "DOCX to PDF",
        "TXT to DOCX",
        "HTML to PDF",
        "Markdown to HTML",
        "RTF to TXT"
    ]

    selected_conversion = st.selectbox("Select conversion type:", conversion_options)

    uploaded_file = st.file_uploader(
        "Upload document file",
        type=['docx', 'txt', 'html', 'md', 'rtf'],
        key="doc_converter"
    )

    if uploaded_file is not None:
        st.write(f"Selected conversion: **{selected_conversion}**")
        st.write(f"Uploaded file: **{uploaded_file.name}**")

        if st.button("Convert Document"):
            st.warning("Document conversion requires additional libraries (python-docx, weasyprint, markdown, etc.)")
            st.info("This is a placeholder for document format conversion functionality.")
