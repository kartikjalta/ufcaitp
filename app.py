import streamlit as st
import os
from markitdown import MarkItDown
import requests

# Page Configuration
st.set_page_config(page_title="Universal Doc Reader", page_icon="📄", layout="wide")

def get_file_size(file_path):
    """Returns file size in MB."""
    size_bytes = os.path.getsize(file_path)
    return size_bytes / (1024 * 1024)

def format_size(size_mb):
    """Formats size for display."""
    if size_mb < 0.1:
        return f"{size_mb * 1024:.2f} KB"
    return f"{size_mb:.2f} MB"

def main():
    st.title("📄 Universal Document Reader")
    st.markdown("Convert Office docs, PDFs, and HTML into clean Markdown instantly.")
    st.divider()

    # Initialize Engine
    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0 (UniversalDocReader/1.0)"})
    mid = MarkItDown(requests_session=session)

    # 1. Upload Area
    uploaded_files = st.file_uploader(
        "Drag and drop files here", 
        type=["docx", "xlsx", "pptx", "pdf", "html", "zip"],
        accept_multiple_files=True
    )

    if uploaded_files:
        for uploaded_file in uploaded_files:
            file_name = uploaded_file.name
            base_name = os.path.splitext(file_name)[0]
            
            with st.expander(f"📄 {file_name}", expanded=True):
                try:
                    # Save uploaded file to temp path
                    temp_input_path = f"temp_{file_name}"
                    with open(temp_input_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())

                    # Get Original Size
                    original_size_mb = get_file_size(temp_input_path)

                    # 2. Conversion
                    result = mid.convert(temp_input_path)
                    content = result.text_content
                    
                    # Calculate Converted Size
                    content_bytes = len(content.encode('utf-8'))
                    converted_size_mb = content_bytes / (1024 * 1024)

                    # UI Tabs
                    tab_preview, tab_stats = st.tabs(["👁️ Preview", "📊 File Size Comparison"])

                    with tab_preview:
                        st.text_area("Markdown Preview", content, height=300, key=f"p_{file_name}")
                        
                        col1, col2 = st.columns(2)
                        with col1:
                            st.download_button("⬇️ .md", content, f"{base_name}_converted.md", "text/markdown", key=f"m_{file_name}")
                        with col2:
                            st.download_button("⬇️ .txt", content, f"{base_name}_converted.txt", "text/plain", key=f"t_{file_name}")

                    with tab_stats:
                        # Calculation for reduction percentage
                        if original_size_mb > 0:
                            reduction = ((original_size_mb - converted_size_mb) / original_size_mb) * 100
                        else:
                            reduction = 0

                        # Display Table
                        data = {
                            "Version": ["Original File", "Converted Text"],
                            "Size": [format_size(original_size_mb), format_size(converted_size_mb)]
                        }
                        st.table(data)
                        
                        if reduction > 0:
                            st.success(f"💡 Text version is **{reduction:.1f}% smaller** than the original file.")

                    # Cleanup
                    os.remove(temp_input_path)

                except Exception as e:
                    st.error(f"⚠️ Could not read **{file_name}**. Please check the format.")
                    if os.path.exists(temp_input_path):
                        os.remove(temp_input_path)

if __name__ == "__main__":
    main()

