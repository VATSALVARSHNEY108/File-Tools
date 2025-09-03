import streamlit as st
import tempfile
import os
from pathlib import Path
import pandas as pd
import io
import json
import re
import hashlib
from datetime import datetime
import base64


def specialized_tools():
    """Specialized file tools interface"""

    st.subheader("⚙️ Specialized File Tools")

    # Tool selection
    tool_type = st.selectbox(
        "Select specialized tool:",
        [
            "Code Formatter",
            "Log File Analyzer",
            "Dataset Analyzer",
            "Mail Merger",
            "OCR Text Extractor",
            "File Converter Advanced",
            "Batch Processor",
            "Configuration File Editor"
        ]
    )

    if tool_type == "Code Formatter":
        code_formatter()
    elif tool_type == "Log File Analyzer":
        log_analyzer()
    elif tool_type == "Dataset Analyzer":
        dataset_analyzer()
    elif tool_type == "Mail Merger":
        mail_merger()
    elif tool_type == "OCR Text Extractor":
        ocr_extractor()
    elif tool_type == "File Converter Advanced":
        advanced_converter()
    elif tool_type == "Batch Processor":
        batch_processor()
    elif tool_type == "Configuration File Editor":
        config_editor()


def code_formatter():
    """Format and beautify code files"""
    st.write("### Code Formatter")

    uploaded_code = st.file_uploader(
        "Upload code file to format",
        type=['py', 'js', 'html', 'css', 'json', 'xml', 'sql', 'java', 'cpp', 'c'],
        key="code_formatter"
    )

    if uploaded_code is not None:
        try:
            # Detect encoding
            file_content = uploaded_code.getvalue()
            try:
                code_content = file_content.decode('utf-8')
            except UnicodeDecodeError:
                code_content = file_content.decode('latin-1', errors='replace')

            file_ext = Path(uploaded_code.name).suffix.lower()

            # Display original code
            st.write("**Original Code:**")
            st.code(code_content[:1000] + "..." if len(code_content) > 1000 else code_content,
                    language=get_language_for_extension(file_ext))

            # Formatting options
            col1, col2 = st.columns(2)

            with col1:
                indent_size = st.selectbox("Indentation:", [2, 4, 8], index=1)
                remove_empty_lines = st.checkbox("Remove excessive empty lines")

            with col2:
                normalize_quotes = st.checkbox("Normalize quotes")
                add_trailing_newline = st.checkbox("Add trailing newline", value=True)

            if st.button("Format Code"):
                try:
                    formatted_code = format_code_content(
                        code_content, file_ext, indent_size,
                        remove_empty_lines, normalize_quotes, add_trailing_newline
                    )

                    st.write("**Formatted Code:**")
                    st.code(formatted_code, language=get_language_for_extension(file_ext))

                    # Statistics
                    col1, col2, col3 = st.columns(3)

                    with col1:
                        original_lines = len(code_content.split('\n'))
                        formatted_lines = len(formatted_code.split('\n'))
                        st.metric("Lines", f"{original_lines} → {formatted_lines}")

                    with col2:
                        original_size = len(code_content)
                        formatted_size = len(formatted_code)
                        st.metric("Size", f"{original_size} → {formatted_size} chars")

                    with col3:
                        size_change = (
                                    (formatted_size - original_size) / original_size * 100) if original_size > 0 else 0
                        st.metric("Change", f"{size_change:+.1f}%")

                    # Download formatted code
                    st.download_button(
                        label="Download Formatted Code",
                        data=formatted_code.encode('utf-8'),
                        file_name=f"formatted_{uploaded_code.name}",
                        mime="text/plain"
                    )

                except Exception as e:
                    st.error(f"Error formatting code: {str(e)}")
                    st.info("Basic formatting applied instead of language-specific formatting")

                    # Basic formatting fallback
                    basic_formatted = apply_basic_formatting(code_content, indent_size)
                    st.code(basic_formatted, language=get_language_for_extension(file_ext))

        except Exception as e:
            st.error(f"Error processing code file: {str(e)}")


def get_language_for_extension(ext):
    """Get language identifier for syntax highlighting"""
    language_map = {
        '.py': 'python',
        '.js': 'javascript',
        '.html': 'html',
        '.css': 'css',
        '.json': 'json',
        '.xml': 'xml',
        '.sql': 'sql',
        '.java': 'java',
        '.cpp': 'cpp',
        '.c': 'c'
    }
    return language_map.get(ext, 'text')


def format_code_content(content, file_ext, indent_size, remove_empty_lines, normalize_quotes, add_trailing_newline):
    """Format code content based on file type"""

    if file_ext == '.json':
        return format_json(content, indent_size)
    elif file_ext == '.xml':
        return format_xml(content, indent_size)
    elif file_ext == '.html':
        return format_html(content, indent_size)
    elif file_ext == '.css':
        return format_css(content, indent_size)
    elif file_ext == '.sql':
        return format_sql(content, indent_size)
    else:
        return apply_basic_formatting(content, indent_size, remove_empty_lines, normalize_quotes, add_trailing_newline)


def format_json(content, indent_size):
    """Format JSON content"""
    try:
        parsed = json.loads(content)
        return json.dumps(parsed, indent=indent_size, ensure_ascii=False, sort_keys=True)
    except json.JSONDecodeError:
        return content  # Return original if invalid JSON


def format_xml(content, indent_size):
    """Format XML content"""
    try:
        import xml.dom.minidom
        dom = xml.dom.minidom.parseString(content)
        return dom.toprettyxml(indent=' ' * indent_size)
    except:
        return content  # Return original if invalid XML


def format_html(content, indent_size):
    """Format HTML content"""
    # Basic HTML formatting
    lines = []
    indent_level = 0

    for line in content.split('\n'):
        line = line.strip()
        if not line:
            continue

        # Decrease indent for closing tags
        if line.startswith('</') and not line.startswith('<!'):
            indent_level = max(0, indent_level - 1)

        lines.append(' ' * (indent_level * indent_size) + line)

        # Increase indent for opening tags (but not self-closing or special tags)
        if (line.startswith('<') and not line.startswith('</') and
                not line.startswith('<!') and not line.startswith('<?') and
                not line.endswith('/>') and '>' in line):
            indent_level += 1

    return '\n'.join(lines)


def format_css(content, indent_size):
    """Format CSS content"""
    formatted = []
    indent_level = 0

    for line in content.split('\n'):
        line = line.strip()
        if not line:
            continue

        if line.endswith('{'):
            formatted.append(' ' * (indent_level * indent_size) + line)
            indent_level += 1
        elif line == '}':
            indent_level = max(0, indent_level - 1)
            formatted.append(' ' * (indent_level * indent_size) + line)
        else:
            formatted.append(' ' * (indent_level * indent_size) + line)

    return '\n'.join(formatted)


def format_sql(content, indent_size):
    """Format SQL content"""
    keywords = ['SELECT', 'FROM', 'WHERE', 'JOIN', 'INNER JOIN', 'LEFT JOIN', 'RIGHT JOIN',
                'GROUP BY', 'ORDER BY', 'HAVING', 'INSERT', 'UPDATE', 'DELETE', 'CREATE',
                'ALTER', 'DROP', 'INDEX', 'TABLE', 'VIEW', 'PROCEDURE', 'FUNCTION']

    formatted = content.upper()

    for keyword in keywords:
        formatted = formatted.replace(keyword, f'\n{keyword}')

    lines = [line.strip() for line in formatted.split('\n') if line.strip()]

    return '\n'.join(' ' * indent_size + line if not line.startswith(
        ('SELECT', 'FROM', 'WHERE', 'INSERT', 'UPDATE', 'DELETE', 'CREATE', 'ALTER', 'DROP')) else line for line in
                     lines)


def apply_basic_formatting(content, indent_size, remove_empty_lines=False, normalize_quotes=False,
                           add_trailing_newline=False):
    """Apply basic formatting to any code"""
    lines = content.split('\n')

    # Remove excessive empty lines
    if remove_empty_lines:
        formatted_lines = []
        prev_empty = False

        for line in lines:
            if line.strip():
                formatted_lines.append(line)
                prev_empty = False
            elif not prev_empty:
                formatted_lines.append(line)
                prev_empty = True

        lines = formatted_lines

    # Normalize quotes
    if normalize_quotes:
        lines = [line.replace("'", '"') for line in lines]

    result = '\n'.join(lines)

    # Add trailing newline
    if add_trailing_newline and not result.endswith('\n'):
        result += '\n'

    return result


def log_analyzer():
    """Analyze log files for patterns and errors"""
    st.write("### Log File Analyzer")

    uploaded_log = st.file_uploader(
        "Upload log file to analyze",
        type=['log', 'txt'],
        key="log_analyzer"
    )

    if uploaded_log is not None:
        try:
            # Read log file
            log_content = uploaded_log.getvalue().decode('utf-8', errors='replace')
            lines = log_content.split('\n')

            # Basic log statistics
            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Total Lines", len(lines))

            with col2:
                non_empty_lines = len([line for line in lines if line.strip()])
                st.metric("Non-Empty Lines", non_empty_lines)

            with col3:
                st.metric("File Size", format_file_size(len(log_content)))

            with col4:
                unique_lines = len(set(lines))
                st.metric("Unique Lines", unique_lines)

            # Log level analysis
            log_levels = analyze_log_levels(lines)

            if log_levels:
                st.write("**Log Level Distribution:**")

                # Create log level chart
                level_df = pd.DataFrame(list(log_levels.items()), columns=['Level', 'Count'])
                st.bar_chart(level_df.set_index('Level'))

                # Display log level table
                level_df['Percentage'] = (level_df['Count'] / level_df['Count'].sum() * 100).round(2)
                st.dataframe(level_df)

            # Error analysis
            error_patterns = [
                r'(?i)error',
                r'(?i)exception',
                r'(?i)failed?',
                r'(?i)warning',
                r'(?i)critical',
                r'(?i)fatal'
            ]

            st.write("**Error Analysis:**")

            error_counts = {}
            error_lines = []

            for i, line in enumerate(lines):
                for pattern in error_patterns:
                    if re.search(pattern, line):
                        level = pattern.replace('(?i)', '').upper()
                        error_counts[level] = error_counts.get(level, 0) + 1
                        error_lines.append((i + 1, line.strip()))
                        break

            if error_counts:
                error_df = pd.DataFrame(list(error_counts.items()), columns=['Type', 'Count'])
                st.dataframe(error_df)

                # Show recent errors
                st.write("**Recent Errors/Issues:**")
                for line_num, line in error_lines[-10:]:  # Show last 10 errors
                    st.write(f"Line {line_num}: {line}")
            else:
                st.success("No obvious errors or warnings found in the log file.")

            # Time pattern analysis
            with st.expander("🕒 Time Pattern Analysis"):
                time_patterns = analyze_time_patterns(lines)
                if time_patterns:
                    st.write("**Activity by Hour:**")
                    time_df = pd.DataFrame(list(time_patterns.items()), columns=['Hour', 'Count'])
                    st.bar_chart(time_df.set_index('Hour'))
                else:
                    st.info("No recognizable time patterns found.")

            # IP address analysis
            with st.expander("🌐 IP Address Analysis"):
                ip_addresses = extract_ip_addresses(lines)
                if ip_addresses:
                    st.write("**Top IP Addresses:**")
                    ip_df = pd.DataFrame(list(ip_addresses.most_common(10)), columns=['IP Address', 'Occurrences'])
                    st.dataframe(ip_df)
                else:
                    st.info("No IP addresses found in log file.")

            # Export analysis
            if st.button("Generate Analysis Report"):
                report = generate_log_analysis_report(uploaded_log.name, lines, log_levels, error_counts)

                st.download_button(
                    label="Download Analysis Report",
                    data=report,
                    file_name=f"log_analysis_{Path(uploaded_log.name).stem}.txt",
                    mime="text/plain"
                )

        except Exception as e:
            st.error(f"Error analyzing log file: {str(e)}")


def analyze_log_levels(lines):
    """Analyze log levels in log lines"""
    levels = {}

    # Common log level patterns
    level_patterns = {
        'DEBUG': r'(?i)\b(debug|dbg)\b',
        'INFO': r'(?i)\b(info|information)\b',
        'WARNING': r'(?i)\b(warn|warning)\b',
        'ERROR': r'(?i)\b(error|err)\b',
        'CRITICAL': r'(?i)\b(critical|crit|fatal)\b'
    }

    for line in lines:
        for level, pattern in level_patterns.items():
            if re.search(pattern, line):
                levels[level] = levels.get(level, 0) + 1
                break

    return levels


def analyze_time_patterns(lines):
    """Analyze time patterns in log lines"""
    from collections import defaultdict

    time_hours = defaultdict(int)

    # Common time patterns
    time_patterns = [
        r'(\d{1,2}):(\d{2}):(\d{2})',  # HH:MM:SS
        r'(\d{4})-(\d{2})-(\d{2})\s+(\d{1,2}):(\d{2}):(\d{2})',  # YYYY-MM-DD HH:MM:SS
    ]

    for line in lines:
        for pattern in time_patterns:
            matches = re.findall(pattern, line)
            for match in matches:
                if len(match) >= 3:
                    hour = int(match[-3])  # Get hour component
                    time_hours[hour] += 1
                break

    return dict(time_hours)


def extract_ip_addresses(lines):
    """Extract IP addresses from log lines"""
    from collections import Counter

    ip_pattern = r'\b(?:\d{1,3}\.){3}\d{1,3}\b'
    ip_addresses = []

    for line in lines:
        matches = re.findall(ip_pattern, line)
        for match in matches:
            # Basic IP validation
            parts = match.split('.')
            if all(0 <= int(part) <= 255 for part in parts):
                ip_addresses.append(match)

    return Counter(ip_addresses)


def generate_log_analysis_report(filename, lines, log_levels, error_counts):
    """Generate a comprehensive log analysis report"""
    report = f"""LOG ANALYSIS REPORT
{'=' * 50}

File: {filename}
Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

BASIC STATISTICS:
- Total Lines: {len(lines)}
- Non-Empty Lines: {len([line for line in lines if line.strip()])}
- Unique Lines: {len(set(lines))}

LOG LEVEL DISTRIBUTION:
"""

    if log_levels:
        for level, count in log_levels.items():
            percentage = (count / sum(log_levels.values()) * 100)
            report += f"- {level}: {count} ({percentage:.1f}%)\n"
    else:
        report += "- No log levels detected\n"

    report += "\nERROR ANALYSIS:\n"

    if error_counts:
        for error_type, count in error_counts.items():
            report += f"- {error_type}: {count}\n"
    else:
        report += "- No errors detected\n"

    report += f"\nREPORT GENERATED: {datetime.now()}\n"

    return report


def dataset_analyzer():
    """Analyze datasets for patterns and insights"""
    st.write("### Dataset Analyzer")

    uploaded_dataset = st.file_uploader(
        "Upload dataset file",
        type=['csv', 'xlsx', 'json', 'tsv'],
        key="dataset_analyzer"
    )

    if uploaded_dataset is not None:
        try:
            # Load dataset
            file_ext = Path(uploaded_dataset.name).suffix.lower()

            if file_ext == '.csv':
                df = pd.read_csv(uploaded_dataset)
            elif file_ext == '.xlsx':
                df = pd.read_excel(uploaded_dataset)
            elif file_ext == '.tsv':
                df = pd.read_csv(uploaded_dataset, sep='\t')
            elif file_ext == '.json':
                data = json.load(uploaded_dataset)
                if isinstance(data, list):
                    df = pd.DataFrame(data)
                else:
                    st.error("JSON must contain a list of objects for analysis")
                    return
            else:
                st.error("Unsupported dataset format")
                return

            # Dataset overview
            st.write("**Dataset Overview:**")

            col1, col2, col3, col4 = st.columns(4)

            with col1:
                st.metric("Rows", len(df))
            with col2:
                st.metric("Columns", len(df.columns))
            with col3:
                st.metric("Memory Usage", format_file_size(df.memory_usage(deep=True).sum()))
            with col4:
                missing_percentage = (df.isnull().sum().sum() / (len(df) * len(df.columns)) * 100)
                st.metric("Missing Data", f"{missing_percentage:.1f}%")

            # Data types analysis
            st.write("**Data Types:**")

            type_counts = df.dtypes.value_counts()
            type_df = pd.DataFrame({
                'Data Type': type_counts.index.astype(str),
                'Count': type_counts.values
            })
            st.dataframe(type_df)

            # Missing data analysis
            missing_data = df.isnull().sum()
            missing_data = missing_data[missing_data > 0].sort_values(ascending=False)

            if len(missing_data) > 0:
                st.write("**Missing Data Analysis:**")

                missing_df = pd.DataFrame({
                    'Column': missing_data.index,
                    'Missing Count': missing_data.values,
                    'Missing %': (missing_data.values / len(df) * 100).round(2)
                })

                st.dataframe(missing_df)
                st.bar_chart(missing_df.set_index('Column')['Missing %'])

            # Numeric columns analysis
            numeric_columns = df.select_dtypes(include=[np.number]).columns

            if len(numeric_columns) > 0:
                st.write("**Numeric Columns Analysis:**")

                numeric_stats = df[numeric_columns].describe()
                st.dataframe(numeric_stats)

                # Correlation analysis
                if len(numeric_columns) > 1:
                    with st.expander("📊 Correlation Analysis"):
                        corr_matrix = df[numeric_columns].corr()
                        st.write("**Correlation Matrix:**")
                        st.dataframe(corr_matrix)

            # Categorical columns analysis
            categorical_columns = df.select_dtypes(include=['object']).columns

            if len(categorical_columns) > 0:
                st.write("**Categorical Columns Analysis:**")

                for col in categorical_columns[:5]:  # Show first 5 categorical columns
                    with st.expander(f"📊 {col}"):
                        value_counts = df[col].value_counts().head(10)

                        st.write(f"**Unique Values:** {df[col].nunique()}")
                        st.write(f"**Most Common Values:**")
                        st.dataframe(value_counts.to_frame("Count"))

                        if len(value_counts) > 1:
                            st.bar_chart(value_counts)

            # Data quality assessment
            with st.expander("🔍 Data Quality Assessment"):
                quality_issues = []

                # Check for duplicates
                duplicates = df.duplicated().sum()
                if duplicates > 0:
                    quality_issues.append(f"Duplicate rows: {duplicates}")

                # Check for columns with all missing values
                all_missing = [col for col in df.columns if df[col].isnull().all()]
                if all_missing:
                    quality_issues.append(f"Columns with all missing values: {', '.join(all_missing)}")

                # Check for columns with single unique value
                single_value = [col for col in df.columns if df[col].nunique() == 1]
                if single_value:
                    quality_issues.append(f"Columns with single value: {', '.join(single_value)}")

                if quality_issues:
                    st.write("**Quality Issues Found:**")
                    for issue in quality_issues:
                        st.warning(f"• {issue}")
                else:
                    st.success("No major data quality issues detected!")

            # Generate dataset report
            if st.button("Generate Dataset Report"):
                report = generate_dataset_report(uploaded_dataset.name, df)

                st.download_button(
                    label="Download Dataset Report",
                    data=report,
                    file_name=f"dataset_report_{Path(uploaded_dataset.name).stem}.txt",
                    mime="text/plain"
                )

        except Exception as e:
            st.error(f"Error analyzing dataset: {str(e)}")


def generate_dataset_report(filename, df):
    """Generate a comprehensive dataset report"""
    import numpy as np

    report = f"""DATASET ANALYSIS REPORT
{'=' * 50}

Dataset: {filename}
Analysis Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

BASIC INFORMATION:
- Rows: {len(df)}
- Columns: {len(df.columns)}
- Memory Usage: {df.memory_usage(deep=True).sum()} bytes
- Missing Values: {df.isnull().sum().sum()} ({df.isnull().sum().sum() / (len(df) * len(df.columns)) * 100:.2f}%)

DATA TYPES:
"""

    for dtype, count in df.dtypes.value_counts().items():
        report += f"- {dtype}: {count} columns\n"

    report += "\nCOLUMN DETAILS:\n"

    for col in df.columns:
        report += f"\n{col}:\n"
        report += f"  - Type: {df[col].dtype}\n"
        report += f"  - Non-null count: {df[col].count()}\n"
        report += f"  - Unique values: {df[col].nunique()}\n"

        if df[col].dtype in ['int64', 'float64']:
            report += f"  - Mean: {df[col].mean():.2f}\n"
            report += f"  - Std: {df[col].std():.2f}\n"
            report += f"  - Min: {df[col].min()}\n"
            report += f"  - Max: {df[col].max()}\n"

    report += f"\nREPORT GENERATED: {datetime.now()}\n"

    return report


def mail_merger():
    """Mail merge functionality"""
    st.write("### Mail Merger")

    st.info("Create personalized documents by merging template with data")

    # Template upload
    template_file = st.file_uploader(
        "Upload template file",
        type=['txt', 'html', 'md'],
        key="mail_template"
    )

    # Data upload
    data_file = st.file_uploader(
        "Upload data file (CSV/Excel)",
        type=['csv', 'xlsx'],
        key="mail_data"
    )

    if template_file is not None and data_file is not None:
        try:
            # Read template
            template_content = template_file.getvalue().decode('utf-8')

            # Read data
            file_ext = Path(data_file.name).suffix.lower()
            if file_ext == '.csv':
                df = pd.read_csv(data_file)
            else:
                df = pd.read_excel(data_file)

            st.write("**Template Preview:**")
            st.code(template_content[:500] + "..." if len(template_content) > 500 else template_content)

            st.write(f"**Data Preview ({len(df)} records):**")
            st.dataframe(df.head())

            # Merge options
            col1, col2 = st.columns(2)

            with col1:
                merge_format = st.selectbox("Output format:", ["Individual files", "Single combined file"])

            with col2:
                placeholder_format = st.selectbox("Placeholder format:",
                                                  ["{column_name}", "{{column_name}}", "[column_name]"])

            # Detect placeholders in template
            placeholders = detect_placeholders(template_content, placeholder_format)
            available_columns = set(df.columns)

            st.write("**Placeholder Mapping:**")

            mapping = {}
            for placeholder in placeholders:
                col1, col2 = st.columns(2)

                with col1:
                    st.write(f"Template: `{placeholder}`")

                with col2:
                    clean_placeholder = placeholder.strip('{}[]')
                    default_column = clean_placeholder if clean_placeholder in available_columns else None

                    mapping[placeholder] = st.selectbox(
                        f"Map to column:",
                        [""] + list(df.columns),
                        index=list(df.columns).index(default_column) + 1 if default_column else 0,
                        key=f"map_{placeholder}"
                    )

            if st.button("Generate Merged Documents"):
                try:
                    merged_documents = []

                    for index, row in df.iterrows():
                        merged_content = template_content

                        # Replace placeholders
                        for placeholder, column in mapping.items():
                            if column:
                                value = str(row[column]) if pd.notna(row[column]) else ""
                                merged_content = merged_content.replace(placeholder, value)

                        merged_documents.append({
                            'index': index,
                            'content': merged_content,
                            'data': row.to_dict()
                        })

                    st.success(f"Generated {len(merged_documents)} merged documents!")

                    if merge_format == "Individual files":
                        st.write("**Download Individual Documents:**")

                        for i, doc in enumerate(merged_documents[:10]):  # Show first 10
                            filename = f"merged_document_{i + 1}.txt"

                            st.download_button(
                                label=f"📄 Document {i + 1}",
                                data=doc['content'].encode('utf-8'),
                                file_name=filename,
                                mime="text/plain",
                                key=f"download_{i}"
                            )

                        if len(merged_documents) > 10:
                            st.info(f"First 10 documents shown. Total: {len(merged_documents)}")

                    else:
                        # Combine all documents
                        combined_content = ""
                        separator = "\n" + "=" * 50 + f"\nDOCUMENT {{}} of {len(merged_documents)}\n" + "=" * 50 + "\n\n"

                        for i, doc in enumerate(merged_documents):
                            combined_content += separator.format(i + 1)
                            combined_content += doc['content']
                            combined_content += "\n\n"

                        st.download_button(
                            label="Download Combined Documents",
                            data=combined_content.encode('utf-8'),
                            file_name="merged_documents_combined.txt",
                            mime="text/plain"
                        )

                except Exception as e:
                    st.error(f"Error generating merged documents: {str(e)}")

        except Exception as e:
            st.error(f"Error processing files: {str(e)}")


def detect_placeholders(template, format_type):
    """Detect placeholders in template based on format"""
    if format_type == "{column_name}":
        pattern = r'\{([^}]+)\}'
    elif format_type == "{{column_name}}":
        pattern = r'\{\{([^}]+)\}\}'
    elif format_type == "[column_name]":
        pattern = r'\[([^\]]+)\]'
    else:
        pattern = r'\{([^}]+)\}'

    matches = re.findall(pattern, template)

    # Return full placeholder format
    if format_type == "{column_name}":
        return [f"{{{match}}}" for match in matches]
    elif format_type == "{{column_name}}":
        return [f"{{{{{match}}}}}" for match in matches]
    elif format_type == "[column_name]":
        return [f"[{match}]" for match in matches]

    return matches


def ocr_extractor():
    """OCR text extraction from images"""
    st.write("### OCR Text Extractor")

    st.warning("OCR functionality requires pytesseract and Tesseract OCR engine to be installed")

    uploaded_images = st.file_uploader(
        "Upload images for OCR text extraction",
        type=['png', 'jpg', 'jpeg', 'bmp', 'tiff'],
        accept_multiple_files=True,
        key="ocr_extractor"
    )

    if uploaded_images:
        st.write(f"**Selected {len(uploaded_images)} images for OCR processing:**")

        # OCR options
        col1, col2 = st.columns(2)

        with col1:
            language = st.selectbox("OCR Language:", ["eng", "spa", "fra", "deu", "ita", "por"])
            confidence_threshold = st.slider("Confidence threshold:", 0, 100, 60)

        with col2:
            output_format = st.selectbox("Output format:", ["Plain text", "Structured data", "Both"])
            preprocess_image = st.checkbox("Preprocess images", value=True)

        if st.button("Extract Text from Images"):
            try:
                st.info("OCR processing would extract text from uploaded images")
                st.warning("Install pytesseract library for actual OCR functionality")

                # Simulate OCR results
                results = []

                for i, image_file in enumerate(uploaded_images):
                    try:
                        from PIL import Image

                        image = Image.open(image_file)

                        # Mock OCR result
                        mock_text = f"[Extracted text from {image_file.name}]\n\nThis is simulated OCR output.\nInstall pytesseract for actual text extraction.\n\nImage dimensions: {image.size[0]} x {image.size[1]}"

                        results.append({
                            'filename': image_file.name,
                            'text': mock_text,
                            'confidence': 85.5,  # Mock confidence
                            'words_detected': len(mock_text.split()),
                            'image_size': image.size
                        })

                        # Display result
                        with st.expander(f"📷 {image_file.name}"):
                            col1, col2 = st.columns([1, 2])

                            with col1:
                                st.image(image, caption=image_file.name, use_column_width=True)

                            with col2:
                                st.write("**Extracted Text:**")
                                st.text_area("", mock_text, height=200, key=f"ocr_result_{i}")

                                st.write(f"**Confidence:** {85.5}%")
                                st.write(f"**Words detected:** {len(mock_text.split())}")

                    except Exception as e:
                        st.error(f"Error processing {image_file.name}: {str(e)}")

                # Combined results
                if results:
                    st.write("**OCR Summary:**")

                    col1, col2, col3 = st.columns(3)

                    with col1:
                        st.metric("Images Processed", len(results))
                    with col2:
                        avg_confidence = sum(r['confidence'] for r in results) / len(results)
                        st.metric("Avg Confidence", f"{avg_confidence:.1f}%")
                    with col3:
                        total_words = sum(r['words_detected'] for r in results)
                        st.metric("Total Words", total_words)

                    # Export all extracted text
                    combined_text = ""
                    for result in results:
                        combined_text += f"\n{'=' * 50}\n"
                        combined_text += f"FILE: {result['filename']}\n"
                        combined_text += f"CONFIDENCE: {result['confidence']}%\n"
                        combined_text += f"{'=' * 50}\n\n"
                        combined_text += result['text']
                        combined_text += "\n\n"

                    st.download_button(
                        label="Download All Extracted Text",
                        data=combined_text.encode('utf-8'),
                        file_name="ocr_extracted_text.txt",
                        mime="text/plain"
                    )

            except Exception as e:
                st.error(f"Error in OCR processing: {str(e)}")


def advanced_converter():
    """Advanced file conversion with multiple formats"""
    st.write("### Advanced File Converter")

    uploaded_files = st.file_uploader(
        "Upload files for advanced conversion",
        accept_multiple_files=True,
        key="advanced_converter"
    )

    if uploaded_files:
        st.write(f"**Selected {len(uploaded_files)} files for conversion:**")

        # Conversion options
        conversion_type = st.selectbox(
            "Conversion type:",
            [
                "Batch Image Resize/Convert",
                "Document to PDF",
                "Data Format Conversion",
                "Audio Format Conversion",
                "Video Format Conversion",
                "Text Encoding Conversion"
            ]
        )

        if conversion_type == "Batch Image Resize/Convert":
            batch_image_conversion(uploaded_files)
        elif conversion_type == "Document to PDF":
            document_to_pdf_conversion(uploaded_files)
        elif conversion_type == "Data Format Conversion":
            data_format_conversion(uploaded_files)
        elif conversion_type == "Text Encoding Conversion":
            text_encoding_conversion(uploaded_files)
        else:
            st.info(f"{conversion_type} requires additional media processing libraries")


def batch_image_conversion(files):
    """Batch image conversion and resizing"""
    image_files = [f for f in files if f.type and f.type.startswith('image/')]

    if not image_files:
        st.warning("No image files found in uploaded files")
        return

    st.write(f"**Processing {len(image_files)} image files:**")

    # Conversion options
    col1, col2, col3 = st.columns(3)

    with col1:
        target_format = st.selectbox("Target format:", ["PNG", "JPEG", "BMP", "TIFF", "WEBP"])
        quality = st.slider("JPEG Quality:", 1, 100, 85) if target_format == "JPEG" else 100

    with col2:
        resize_option = st.selectbox("Resize option:", ["No resize", "Fixed width", "Fixed height", "Fixed dimensions",
                                                        "Scale percentage"])

        if resize_option == "Fixed width":
            target_width = st.number_input("Width (px):", min_value=1, value=800)
        elif resize_option == "Fixed height":
            target_height = st.number_input("Height (px):", min_value=1, value=600)
        elif resize_option == "Fixed dimensions":
            target_width = st.number_input("Width (px):", min_value=1, value=800, key="fixed_width")
            target_height = st.number_input("Height (px):", min_value=1, value=600, key="fixed_height")
        elif resize_option == "Scale percentage":
            scale_percent = st.number_input("Scale (%):", min_value=1, max_value=500, value=100)

    with col3:
        maintain_aspect = st.checkbox("Maintain aspect ratio", value=True)
        add_watermark = st.checkbox("Add text watermark")

        if add_watermark:
            watermark_text = st.text_input("Watermark text:", "© Converted")

    if st.button("Convert Images"):
        try:
            from PIL import Image, ImageDraw, ImageFont

            st.write("**Converted Images:**")

            for i, image_file in enumerate(image_files):
                try:
                    # Load image
                    image = Image.open(image_file)
                    original_size = image.size

                    # Resize if needed
                    if resize_option == "Fixed width":
                        new_height = int(original_size[1] * target_width / original_size[0])
                        if maintain_aspect:
                            image = image.resize((target_width, new_height), Image.Resampling.LANCZOS)
                        else:
                            image = image.resize((target_width, original_size[1]), Image.Resampling.LANCZOS)

                    elif resize_option == "Fixed height":
                        new_width = int(original_size[0] * target_height / original_size[1])
                        if maintain_aspect:
                            image = image.resize((new_width, target_height), Image.Resampling.LANCZOS)
                        else:
                            image = image.resize((original_size[0], target_height), Image.Resampling.LANCZOS)

                    elif resize_option == "Fixed dimensions":
                        if maintain_aspect:
                            image.thumbnail((target_width, target_height), Image.Resampling.LANCZOS)
                        else:
                            image = image.resize((target_width, target_height), Image.Resampling.LANCZOS)

                    elif resize_option == "Scale percentage":
                        new_width = int(original_size[0] * scale_percent / 100)
                        new_height = int(original_size[1] * scale_percent / 100)
                        image = image.resize((new_width, new_height), Image.Resampling.LANCZOS)

                    # Add watermark if requested
                    if add_watermark and watermark_text:
                        image = add_text_watermark_simple(image, watermark_text)

                    # Convert format if needed
                    if target_format == "JPEG" and image.mode in ("RGBA", "LA", "P"):
                        image = image.convert("RGB")

                    # Save to buffer
                    img_buffer = io.BytesIO()

                    if target_format == "JPEG":
                        image.save(img_buffer, format=target_format, quality=quality)
                    else:
                        image.save(img_buffer, format=target_format)

                    img_buffer.seek(0)

                    # Generate filename
                    original_name = Path(image_file.name).stem
                    new_filename = f"{original_name}_converted.{target_format.lower()}"

                    # Download button
                    st.download_button(
                        label=f"🖼️ {new_filename} ({image.size[0]}×{image.size[1]})",
                        data=img_buffer.getvalue(),
                        file_name=new_filename,
                        mime=f"image/{target_format.lower()}",
                        key=f"download_img_{i}"
                    )

                except Exception as e:
                    st.error(f"Error converting {image_file.name}: {str(e)}")

            st.success(f"Converted {len(image_files)} images successfully!")

        except Exception as e:
            st.error(f"Error in batch image conversion: {str(e)}")


def add_text_watermark_simple(image, text):
    """Add simple text watermark to image"""
    try:
        from PIL import ImageDraw, ImageFont

        # Create a copy
        watermarked = image.copy()
        draw = ImageDraw.Draw(watermarked)

        # Try to use a font
        try:
            font = ImageFont.truetype("arial.ttf", 20)
        except:
            font = ImageFont.load_default()

        # Get text dimensions
        bbox = draw.textbbox((0, 0), text, font=font)
        text_width = bbox[2] - bbox[0]
        text_height = bbox[3] - bbox[1]

        # Position in bottom right
        x = watermarked.width - text_width - 20
        y = watermarked.height - text_height - 20

        # Add text with semi-transparent white background
        draw.rectangle([x - 5, y - 5, x + text_width + 5, y + text_height + 5], fill=(255, 255, 255, 128))
        draw.text((x, y), text, fill=(0, 0, 0, 255), font=font)

        return watermarked

    except:
        return image  # Return original if watermarking fails


def document_to_pdf_conversion(files):
    """Convert documents to PDF"""
    st.info("Document to PDF conversion requires additional libraries")
    st.warning("Install reportlab, weasyprint, or similar libraries for PDF generation")

    doc_files = [f for f in files if f.name.lower().endswith(('.txt', '.md', '.html', '.docx'))]

    if doc_files:
        st.write(f"**Found {len(doc_files)} document files:**")

        for doc_file in doc_files:
            st.write(f"• {doc_file.name} ({format_file_size(doc_file.size)})")

        st.info("Would convert these documents to PDF format using appropriate libraries")


def data_format_conversion(files):
    """Convert between different data formats"""
    data_files = [f for f in files if f.name.lower().endswith(('.csv', '.xlsx', '.json', '.xml'))]

    if not data_files:
        st.warning("No data files found in uploaded files")
        return

    st.write(f"**Processing {len(data_files)} data files:**")

    # Target format selection
    target_format = st.selectbox("Target format:", ["CSV", "JSON", "Excel", "XML"])

    if st.button("Convert Data Files"):
        try:
            for data_file in data_files:
                try:
                    file_ext = Path(data_file.name).suffix.lower()

                    # Load data based on source format
                    if file_ext == '.csv':
                        df = pd.read_csv(data_file)
                    elif file_ext in ['.xlsx', '.xls']:
                        df = pd.read_excel(data_file)
                    elif file_ext == '.json':
                        data = json.load(data_file)
                        if isinstance(data, list):
                            df = pd.DataFrame(data)
                        else:
                            continue
                    else:
                        continue

                    # Convert to target format
                    original_name = Path(data_file.name).stem

                    if target_format == "CSV":
                        csv_buffer = io.StringIO()
                        df.to_csv(csv_buffer, index=False)

                        st.download_button(
                            label=f"📊 {original_name}.csv",
                            data=csv_buffer.getvalue(),
                            file_name=f"{original_name}.csv",
                            mime="text/csv",
                            key=f"csv_{data_file.name}"
                        )

                    elif target_format == "JSON":
                        json_data = df.to_json(orient='records', indent=2)

                        st.download_button(
                            label=f"📄 {original_name}.json",
                            data=json_data,
                            file_name=f"{original_name}.json",
                            mime="application/json",
                            key=f"json_{data_file.name}"
                        )

                    elif target_format == "Excel":
                        excel_buffer = io.BytesIO()
                        with pd.ExcelWriter(excel_buffer, engine='openpyxl') as writer:
                            df.to_excel(writer, index=False, sheet_name='Data')
                        excel_buffer.seek(0)

                        st.download_button(
                            label=f"📈 {original_name}.xlsx",
                            data=excel_buffer.getvalue(),
                            file_name=f"{original_name}.xlsx",
                            mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                            key=f"excel_{data_file.name}"
                        )

                    elif target_format == "XML":
                        xml_data = df.to_xml()

                        st.download_button(
                            label=f"📄 {original_name}.xml",
                            data=xml_data,
                            file_name=f"{original_name}.xml",
                            mime="application/xml",
                            key=f"xml_{data_file.name}"
                        )

                except Exception as e:
                    st.error(f"Error converting {data_file.name}: {str(e)}")

            st.success("Data format conversion completed!")

        except Exception as e:
            st.error(f"Error in data format conversion: {str(e)}")


def text_encoding_conversion(files):
    """Convert text files between different encodings"""
    text_files = [f for f in files if f.name.lower().endswith(('.txt', '.csv', '.log', '.md'))]

    if not text_files:
        st.warning("No text files found in uploaded files")
        return

    st.write(f"**Processing {len(text_files)} text files:**")

    # Encoding options
    col1, col2 = st.columns(2)

    with col1:
        source_encoding = st.selectbox("Source encoding:", ["auto-detect", "utf-8", "latin-1", "cp1252", "ascii"])

    with col2:
        target_encoding = st.selectbox("Target encoding:", ["utf-8", "latin-1", "cp1252", "ascii", "utf-16"])

    if st.button("Convert Text Encodings"):
        try:
            for text_file in text_files:
                try:
                    # Read file with source encoding
                    if source_encoding == "auto-detect":
                        # Try common encodings
                        encodings_to_try = ['utf-8', 'latin-1', 'cp1252', 'ascii']
                        content = None
                        detected_encoding = None

                        for enc in encodings_to_try:
                            try:
                                content = text_file.getvalue().decode(enc)
                                detected_encoding = enc
                                break
                            except UnicodeDecodeError:
                                continue

                        if content is None:
                            st.error(f"Could not detect encoding for {text_file.name}")
                            continue
                    else:
                        content = text_file.getvalue().decode(source_encoding)
                        detected_encoding = source_encoding

                    # Convert to target encoding
                    converted_data = content.encode(target_encoding)

                    # Generate filename
                    original_name = Path(text_file.name).stem
                    extension = Path(text_file.name).suffix
                    new_filename = f"{original_name}_{target_encoding}{extension}"

                    st.download_button(
                        label=f"📄 {new_filename} ({detected_encoding} → {target_encoding})",
                        data=converted_data,
                        file_name=new_filename,
                        mime="text/plain",
                        key=f"encoding_{text_file.name}"
                    )

                except UnicodeDecodeError as e:
                    st.error(f"Encoding error for {text_file.name}: {str(e)}")
                except Exception as e:
                    st.error(f"Error converting {text_file.name}: {str(e)}")

            st.success("Text encoding conversion completed!")

        except Exception as e:
            st.error(f"Error in text encoding conversion: {str(e)}")


def batch_processor():
    """Batch processing operations"""
    st.write("### Batch Processor")

    uploaded_files = st.file_uploader(
        "Upload files for batch processing",
        accept_multiple_files=True,
        key="batch_processor"
    )

    if uploaded_files:
        st.write(f"**Selected {len(uploaded_files)} files for batch processing:**")

        # Processing options
        process_type = st.selectbox(
            "Batch operation:",
            [
                "Rename Files",
                "Add Timestamps",
                "Change Extensions",
                "Apply Prefix/Suffix",
                "Generate Checksums",
                "Create File Index"
            ]
        )

        if process_type == "Rename Files":
            batch_rename_files(uploaded_files)
        elif process_type == "Add Timestamps":
            batch_add_timestamps(uploaded_files)
        elif process_type == "Change Extensions":
            batch_change_extensions(uploaded_files)
        elif process_type == "Apply Prefix/Suffix":
            batch_prefix_suffix(uploaded_files)
        elif process_type == "Generate Checksums":
            batch_generate_checksums(uploaded_files)
        elif process_type == "Create File Index":
            create_file_index(uploaded_files)


def batch_rename_files(files):
    """Batch rename files with pattern"""
    st.write("**Batch File Rename:**")

    col1, col2 = st.columns(2)

    with col1:
        rename_pattern = st.selectbox(
            "Rename pattern:",
            ["Sequential numbers", "Custom pattern", "Date-based", "Hash-based"]
        )

    with col2:
        if rename_pattern == "Sequential numbers":
            base_name = st.text_input("Base name:", "file")
            start_number = st.number_input("Start number:", min_value=1, value=1)
            padding = st.number_input("Number padding:", min_value=1, value=3)
        elif rename_pattern == "Custom pattern":
            custom_pattern = st.text_input("Pattern (use {n} for number):", "{original_name}_{n}")

    preserve_extensions = st.checkbox("Preserve file extensions", value=True)

    if st.button("Apply Batch Rename"):
        renamed_files = []

        for i, file in enumerate(files):
            original_name = file.name
            extension = Path(file.name).suffix if preserve_extensions else ""

            if rename_pattern == "Sequential numbers":
                number = str(start_number + i).zfill(padding)
                new_name = f"{base_name}_{number}{extension}"
            elif rename_pattern == "Date-based":
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                new_name = f"{timestamp}_{i + 1:03d}{extension}"
            elif rename_pattern == "Hash-based":
                file_hash = hashlib.md5(file.getvalue()).hexdigest()[:8]
                new_name = f"{file_hash}{extension}"
            else:  # Custom pattern
                new_name = custom_pattern.replace("{n}", str(i + 1)).replace("{original_name}",
                                                                             Path(file.name).stem) + extension

            renamed_files.append({
                'original': original_name,
                'new': new_name,
                'data': file.getvalue()
            })

        st.write("**Renamed Files:**")

        for i, renamed_file in enumerate(renamed_files):
            col1, col2, col3 = st.columns([2, 2, 1])

            with col1:
                st.write(f"{renamed_file['original']}")
            with col2:
                st.write(f"→ {renamed_file['new']}")
            with col3:
                st.download_button(
                    label="📥",
                    data=renamed_file['data'],
                    file_name=renamed_file['new'],
                    key=f"rename_{i}"
                )


def batch_add_timestamps(files):
    """Add timestamps to filenames"""
    st.write("**Add Timestamps to Files:**")

    timestamp_format = st.selectbox(
        "Timestamp format:",
        ["YYYYMMDD_HHMMSS", "YYYY-MM-DD_HH-MM-SS", "YYYYMMDD", "Unix timestamp"]
    )

    position = st.selectbox("Timestamp position:", ["Prefix", "Suffix (before extension)"])

    if st.button("Add Timestamps"):
        timestamped_files = []
        current_time = datetime.now()

        for file in files:
            original_name = Path(file.name).stem
            extension = Path(file.name).suffix

            if timestamp_format == "YYYYMMDD_HHMMSS":
                timestamp = current_time.strftime("%Y%m%d_%H%M%S")
            elif timestamp_format == "YYYY-MM-DD_HH-MM-SS":
                timestamp = current_time.strftime("%Y-%m-%d_%H-%M-%S")
            elif timestamp_format == "YYYYMMDD":
                timestamp = current_time.strftime("%Y%m%d")
            else:  # Unix timestamp
                timestamp = str(int(current_time.timestamp()))

            if position == "Prefix":
                new_name = f"{timestamp}_{original_name}{extension}"
            else:
                new_name = f"{original_name}_{timestamp}{extension}"

            timestamped_files.append({
                'original': file.name,
                'new': new_name,
                'data': file.getvalue()
            })

        st.write("**Files with Timestamps:**")

        for i, timestamped_file in enumerate(timestamped_files):
            col1, col2 = st.columns(2)

            with col1:
                st.write(f"{timestamped_file['original']} → {timestamped_file['new']}")

            with col2:
                st.download_button(
                    label=f"📥 {timestamped_file['new']}",
                    data=timestamped_file['data'],
                    file_name=timestamped_file['new'],
                    key=f"timestamp_{i}"
                )


def batch_change_extensions(files):
    """Change file extensions in batch"""
    st.write("**Change File Extensions:**")

    col1, col2 = st.columns(2)

    with col1:
        new_extension = st.text_input("New extension (with dot):", ".txt")

    with col2:
        operation = st.selectbox("Operation:", ["Replace extension", "Add extension"])

    if st.button("Change Extensions"):
        modified_files = []

        for file in files:
            original_name = file.name

            if operation == "Replace extension":
                new_name = f"{Path(file.name).stem}{new_extension}"
            else:  # Add extension
                new_name = f"{file.name}{new_extension}"

            modified_files.append({
                'original': original_name,
                'new': new_name,
                'data': file.getvalue()
            })

        st.write("**Files with New Extensions:**")

        for i, modified_file in enumerate(modified_files):
            st.download_button(
                label=f"📄 {modified_file['new']}",
                data=modified_file['data'],
                file_name=modified_file['new'],
                key=f"ext_change_{i}"
            )


def batch_prefix_suffix(files):
    """Add prefix or suffix to filenames"""
    st.write("**Add Prefix/Suffix:**")

    col1, col2 = st.columns(2)

    with col1:
        prefix = st.text_input("Prefix:", "")

    with col2:
        suffix = st.text_input("Suffix (before extension):", "")

    if prefix or suffix:
        if st.button("Apply Prefix/Suffix"):
            modified_files = []

            for file in files:
                original_stem = Path(file.name).stem
                extension = Path(file.name).suffix

                new_name = f"{prefix}{original_stem}{suffix}{extension}"

                modified_files.append({
                    'original': file.name,
                    'new': new_name,
                    'data': file.getvalue()
                })

            st.write("**Modified Files:**")

            for i, modified_file in enumerate(modified_files):
                st.download_button(
                    label=f"📄 {modified_file['new']}",
                    data=modified_file['data'],
                    file_name=modified_file['new'],
                    key=f"prefix_suffix_{i}"
                )


def batch_generate_checksums(files):
    """Generate checksums for batch of files"""
    st.write("**Generate Checksums:**")

    hash_algorithms = st.multiselect(
        "Select hash algorithms:",
        ["MD5", "SHA1", "SHA256", "SHA512"],
        default=["MD5", "SHA256"]
    )

    if hash_algorithms and st.button("Generate Checksums"):
        checksum_data = []

        progress_bar = st.progress(0)

        for i, file in enumerate(files):
            progress_bar.progress((i + 1) / len(files))

            file_data = file.getvalue()
            file_checksums = {
                'filename': file.name,
                'size': len(file_data)
            }

            for algorithm in hash_algorithms:
                if algorithm == "MD5":
                    hash_value = hashlib.md5(file_data).hexdigest()
                elif algorithm == "SHA1":
                    hash_value = hashlib.sha1(file_data).hexdigest()
                elif algorithm == "SHA256":
                    hash_value = hashlib.sha256(file_data).hexdigest()
                elif algorithm == "SHA512":
                    hash_value = hashlib.sha512(file_data).hexdigest()

                file_checksums[algorithm] = hash_value

            checksum_data.append(file_checksums)

        progress_bar.empty()

        # Display results
        df = pd.DataFrame(checksum_data)
        st.dataframe(df, use_container_width=True)

        # Export checksums
        csv_buffer = io.StringIO()
        df.to_csv(csv_buffer, index=False)

        st.download_button(
            label="Download Checksums CSV",
            data=csv_buffer.getvalue(),
            file_name="batch_checksums.csv",
            mime="text/csv"
        )


def create_file_index(files):
    """Create an index of uploaded files"""
    st.write("**Create File Index:**")

    index_format = st.selectbox("Index format:", ["CSV", "JSON", "HTML", "Markdown"])

    if st.button("Create Index"):
        index_data = []

        for i, file in enumerate(files, 1):
            file_info = {
                'Index': i,
                'Filename': file.name,
                'Size': file.size,
                'Size_Formatted': format_file_size(file.size),
                'Extension': Path(file.name).suffix,
                'Type': file.type or 'Unknown',
                'Created': datetime.now().strftime('%Y-%m-%d %H:%M:%S')
            }
            index_data.append(file_info)

        if index_format == "CSV":
            df = pd.DataFrame(index_data)
            csv_buffer = io.StringIO()
            df.to_csv(csv_buffer, index=False)

            st.download_button(
                label="Download CSV Index",
                data=csv_buffer.getvalue(),
                file_name="file_index.csv",
                mime="text/csv"
            )

        elif index_format == "JSON":
            json_data = json.dumps(index_data, indent=2)

            st.download_button(
                label="Download JSON Index",
                data=json_data,
                file_name="file_index.json",
                mime="application/json"
            )

        elif index_format == "HTML":
            html_content = generate_html_index(index_data)

            st.download_button(
                label="Download HTML Index",
                data=html_content,
                file_name="file_index.html",
                mime="text/html"
            )

        elif index_format == "Markdown":
            md_content = generate_markdown_index(index_data)

            st.download_button(
                label="Download Markdown Index",
                data=md_content,
                file_name="file_index.md",
                mime="text/markdown"
            )


def generate_html_index(index_data):
    """Generate HTML file index"""
    html_content = """
<!DOCTYPE html>
<html>
<head>
    <title>File Index</title>
    <style>
        body { font-family: Arial, sans-serif; margin: 20px; }
        table { border-collapse: collapse; width: 100%; }
        th, td { border: 1px solid #ddd; padding: 8px; text-align: left; }
        th { background-color: #f2f2f2; }
        tr:nth-child(even) { background-color: #f9f9f9; }
    </style>
</head>
<body>
    <h1>File Index</h1>
    <p>Generated on: """ + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + """</p>
    <table>
        <tr>
            <th>Index</th>
            <th>Filename</th>
            <th>Size</th>
            <th>Type</th>
            <th>Extension</th>
        </tr>
"""

    for item in index_data:
        html_content += f"""
        <tr>
            <td>{item['Index']}</td>
            <td>{item['Filename']}</td>
            <td>{item['Size_Formatted']}</td>
            <td>{item['Type']}</td>
            <td>{item['Extension']}</td>
        </tr>
"""

    html_content += """
    </table>
</body>
</html>
"""

    return html_content


def generate_markdown_index(index_data):
    """Generate Markdown file index"""
    md_content = f"""# File Index

Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

| Index | Filename | Size | Type | Extension |
|-------|----------|------|------|-----------|
"""

    for item in index_data:
        md_content += f"| {item['Index']} | {item['Filename']} | {item['Size_Formatted']} | {item['Type']} | {item['Extension']} |\n"

    return md_content


def config_editor():
    """Configuration file editor"""
    st.write("### Configuration File Editor")

    uploaded_config = st.file_uploader(
        "Upload configuration file",
        type=['ini', 'conf', 'cfg', 'properties', 'env', 'json', 'yaml', 'yml'],
        key="config_editor"
    )

    if uploaded_config is not None:
        file_ext = Path(uploaded_config.name).suffix.lower()

        try:
            if file_ext in ['.ini', '.conf', '.cfg']:
                edit_ini_config(uploaded_config)
            elif file_ext == '.json':
                edit_json_config(uploaded_config)
            elif file_ext in ['.yaml', '.yml']:
                edit_yaml_config(uploaded_config)
            elif file_ext in ['.env', '.properties']:
                edit_properties_config(uploaded_config)
            else:
                st.warning(f"Configuration format {file_ext} not fully supported")

        except Exception as e:
            st.error(f"Error editing configuration file: {str(e)}")


def edit_ini_config(config_file):
    """Edit INI configuration files"""
    try:
        import configparser

        config_content = config_file.getvalue().decode('utf-8')

        # Parse INI file
        config = configparser.ConfigParser()
        config.read_string(config_content)

        st.write("**INI Configuration Editor:**")

        # Display sections and keys
        modified_config = configparser.ConfigParser()

        for section_name in config.sections():
            modified_config.add_section(section_name)

            with st.expander(f"📁 Section: [{section_name}]"):
                for key, value in config[section_name].items():
                    new_value = st.text_input(f"{key}:", value=value, key=f"ini_{section_name}_{key}")
                    modified_config.set(section_name, key, new_value)

        # Add new section
        with st.expander("➕ Add New Section"):
            new_section = st.text_input("Section name:")
            new_key = st.text_input("Key:")
            new_value = st.text_input("Value:")

            if st.button("Add Section/Key") and new_section and new_key:
                if not modified_config.has_section(new_section):
                    modified_config.add_section(new_section)
                modified_config.set(new_section, new_key, new_value)
                st.rerun()

        # Generate modified INI
        if st.button("Generate Modified Config"):
            output = io.StringIO()
            modified_config.write(output)
            modified_content = output.getvalue()

            st.download_button(
                label="Download Modified INI",
                data=modified_content,
                file_name=f"modified_{config_file.name}",
                mime="text/plain"
            )

    except Exception as e:
        st.error(f"Error parsing INI file: {str(e)}")
        # Fall back to text editor
        edit_text_config(config_file)


def edit_json_config(config_file):
    """Edit JSON configuration files"""
    try:
        config_content = json.load(config_file)

        st.write("**JSON Configuration Editor:**")

        # Use Streamlit's JSON editor (simplified)
        st.json(config_content)

        # Text area for editing
        json_str = json.dumps(config_content, indent=2)
        edited_json = st.text_area("Edit JSON:", value=json_str, height=400)

        if st.button("Validate and Save JSON"):
            try:
                parsed_json = json.loads(edited_json)

                st.success("✅ Valid JSON!")

                st.download_button(
                    label="Download Modified JSON",
                    data=edited_json,
                    file_name=f"modified_{config_file.name}",
                    mime="application/json"
                )

            except json.JSONDecodeError as e:
                st.error(f"❌ Invalid JSON: {str(e)}")

    except Exception as e:
        st.error(f"Error parsing JSON file: {str(e)}")


def edit_yaml_config(config_file):
    """Edit YAML configuration files"""
    st.info("YAML editing requires PyYAML library")

    try:
        config_content = config_file.getvalue().decode('utf-8')

        st.write("**YAML Configuration Editor:**")

        # Display as text editor
        edited_yaml = st.text_area("Edit YAML:", value=config_content, height=400)

        if st.button("Save YAML"):
            st.download_button(
                label="Download Modified YAML",
                data=edited_yaml,
                file_name=f"modified_{config_file.name}",
                mime="text/yaml"
            )

    except Exception as e:
        st.error(f"Error editing YAML file: {str(e)}")


def edit_properties_config(config_file):
    """Edit properties/env configuration files"""
    try:
        config_content = config_file.getvalue().decode('utf-8')

        st.write("**Properties Configuration Editor:**")

        # Parse properties
        properties = {}
        for line in config_content.split('\n'):
            line = line.strip()
            if line and not line.startswith('#') and '=' in line:
                key, value = line.split('=', 1)
                properties[key.strip()] = value.strip()

        # Edit properties
        modified_properties = {}

        for key, value in properties.items():
            new_value = st.text_input(f"{key}:", value=value, key=f"prop_{key}")
            modified_properties[key] = new_value

        # Add new property
        with st.expander("➕ Add New Property"):
            new_key = st.text_input("Property name:")
            new_value = st.text_input("Property value:")

            if st.button("Add Property") and new_key:
                modified_properties[new_key] = new_value
                st.rerun()

        # Generate modified properties
        if st.button("Generate Modified Properties"):
            modified_content = ""

            for key, value in modified_properties.items():
                modified_content += f"{key}={value}\n"

            st.download_button(
                label="Download Modified Properties",
                data=modified_content,
                file_name=f"modified_{config_file.name}",
                mime="text/plain"
            )

    except Exception as e:
        st.error(f"Error editing properties file: {str(e)}")


def edit_text_config(config_file):
    """Fallback text editor for configuration files"""
    try:
        config_content = config_file.getvalue().decode('utf-8')

        st.write("**Text Configuration Editor:**")

        edited_content = st.text_area("Edit configuration:", value=config_content, height=400)

        if st.button("Save Configuration"):
            st.download_button(
                label="Download Modified Configuration",
                data=edited_content,
                file_name=f"modified_{config_file.name}",
                mime="text/plain"
            )

    except Exception as e:
        st.error(f"Error editing configuration file: {str(e)}")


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
