import streamlit as st
import os
import tempfile
from pathlib import Path

# Import utility modules
from utils.file_converter import file_conversion_tools
from utils.file_compressor import compression_tools
from utils.file_splitter import splitting_merging_tools
from utils.file_editor import editing_tools
from utils.file_manager import management_tools
from utils.file_security import security_tools
from utils.file_transfer import transfer_tools
from utils.file_inspector import inspection_tools
from utils.file_viewer import viewer_tools
from utils.specialized_tools import specialized_tools

# Configure page
st.set_page_config(
    page_title="File Management Suite",
    page_icon="📁",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Initialize session state
if 'selected_category' not in st.session_state:
    st.session_state.selected_category = None
if 'dark_mode' not in st.session_state:
    st.session_state.dark_mode = False

# Dark mode toggle in header
col1, col2, col3 = st.columns([3, 1, 1])
with col1:
    st.title("📁 Comprehensive File Management Suite")
with col3:
    if st.button("🌙 Dark Mode" if not st.session_state.dark_mode else "☀️ Light Mode"):
        st.session_state.dark_mode = not st.session_state.dark_mode
        st.rerun()

# Apply dark mode CSS
if st.session_state.dark_mode:
    st.markdown("""
    <style>
    .stApp {
        background-color: #0e1117;
        color: #fafafa;
    }
    .stSelectbox > div > div {
        background-color: #262730;
        color: #fafafa;
    }
    .feature-box {
        background-color: #262730;
        border: 2px solid #404040;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
        margin: 10px;
        transition: all 0.3s ease;
        cursor: pointer;
        color: #fafafa;
    }
    .feature-box:hover {
        border-color: #ff4b4b;
        box-shadow: 0 4px 8px rgba(255, 75, 75, 0.3);
        transform: translateY(-2px);
    }
    .feature-box.selected {
        border-color: #ff4b4b;
        background-color: rgba(255, 75, 75, 0.1);
    }
    </style>
    """, unsafe_allow_html=True)
else:
    st.markdown("""
    <style>
    .feature-box {
        background-color: #ffffff;
        border: 2px solid #e0e0e0;
        padding: 20px;
        border-radius: 10px;
        text-align: center;
        margin: 10px;
        transition: all 0.3s ease;
        cursor: pointer;
        color: #333333;
    }
    .feature-box:hover {
        border-color: #ff4b4b;
        box-shadow: 0 4px 8px rgba(255, 75, 75, 0.3);
        transform: translateY(-2px);
    }
    .feature-box.selected {
        border-color: #ff4b4b;
        background-color: rgba(255, 75, 75, 0.1);
    }
    </style>
    """, unsafe_allow_html=True)

st.markdown("---")

# Define tool categories
categories = {
    "🔄 File Conversion Tools": {
        "description": "Convert between different file formats",
        "function": file_conversion_tools
    },
    "📦 Compression & Decompression": {
        "description": "Compress and extract files",
        "function": compression_tools
    },
    "✂️ File Splitting & Merging": {
        "description": "Split large files or merge multiple files",
        "function": splitting_merging_tools
    },
    "✏️ File Editing Tools": {
        "description": "Edit and modify various file types",
        "function": editing_tools
    },
    "📂 File Management Tools": {
        "description": "Organize, find duplicates, and manage files",
        "function": management_tools
    },
    "🔒 File Security Tools": {
        "description": "Encrypt, decrypt, and secure your files",
        "function": security_tools
    },
    "📤 File Transfer & Sharing": {
        "description": "Share and transfer files securely",
        "function": transfer_tools
    },
    "🔍 Format Inspection & Metadata": {
        "description": "Analyze file formats and extract metadata",
        "function": inspection_tools
    },
    "👀 File Preview & Viewing": {
        "description": "View and preview various file types",
        "function": viewer_tools
    },
    "⚙️ Specialized File Tools": {
        "description": "Advanced tools for specific file types",
        "function": specialized_tools
    }
}

# Display feature selection boxes
if st.session_state.selected_category is None:
    st.header("🛠️ Choose Your Tool Category")
    st.markdown("Click on any feature box below to access the tools:")

    # Create a grid layout for feature boxes
    cols = st.columns(2)
    category_keys = list(categories.keys())

    for i, category_name in enumerate(category_keys):
        with cols[i % 2]:
            # Create clickable feature box
            box_class = "selected" if st.session_state.selected_category == category_name else ""

            if st.button(f"**{category_name}**\n\n{categories[category_name]['description']}",
                         key=f"category_{i}",
                         use_container_width=True):
                st.session_state.selected_category = category_name
                st.rerun()

    # Add a back button in sidebar when no category is selected
    st.sidebar.title("🏠 Navigation")
    st.sidebar.markdown("Select a tool category from the main area to get started!")

else:
    # Show selected category and back button
    selected_category = st.session_state.selected_category
    st.sidebar.title("🏠 Navigation")
    if st.sidebar.button("← Back to Categories"):
        st.session_state.selected_category = None
        st.rerun()

    st.sidebar.markdown("---")
    st.sidebar.markdown(f"**Current Tool:**")
    st.sidebar.markdown(f"{selected_category}")
    st.sidebar.markdown(f"*{categories[selected_category]['description']}*")

# Main content area
if st.session_state.selected_category is not None:
    with st.container():
        # Display selected category
        selected_category = st.session_state.selected_category
        st.header(selected_category)
        st.markdown(categories[selected_category]['description'])
        st.markdown("---")

        # Call the appropriate function
        try:
            categories[selected_category]['function']()
        except Exception as e:
            st.error(f"An error occurred: {str(e)}")
            st.info("Please try again or contact support if the issue persists.")

# Footer
st.markdown("---")
st.markdown(
    """
    <div style='text-align: center; color: gray; padding: 20px;'>
        <p>File Management Suite - Your comprehensive solution for file operations</p>
        <p>⚠️ For large files, processing may take some time. Please be patient.</p>
    </div>
    """,
    unsafe_allow_html=True
)

# Create temp directory if it doesn't exist
temp_dir = Path(tempfile.gettempdir()) / "file_management_suite"
temp_dir.mkdir(exist_ok=True)
