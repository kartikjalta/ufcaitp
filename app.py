import streamlit as st
import os
from markitdown import MarkItDown
import requests

# Page Configuration
st.set_page_config(page_title="Universal Doc Reader", page_icon="📄", layout="wide")

def main():
    st.title("📄 Universal Document Reader")
    st.markdown("Convert Office docs, PDFs, and HTML into clean Markdown instantly.")
    st.divider()

    # Initialize MarkItDown with custom request settings for stability
    # We create a session to handle User-Agent and Timeouts for internal URL processing
    session = requests.Session()
    session.headers.update({"User-Agent": "Mozilla/5.0 (UniversalDocReader/1.0)"})
    
    # MarkItDown allows passing a custom request session or arguments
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
            
            with st.expander(f"📄 Processing: {file_name}", expanded=True):
                try:
                    # Save uploaded file to a temporary location for MarkItDown to process
                    temp_path = f"temp_{file_name}"
                    with open(temp_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())

                    # 2. Processing Engine
                    # We set a timeout context if it were a network call, 
                    # but MarkItDown handles local files synchronously.
                    result = mid.convert(temp_path)
                    content = result.text_content

                    # 3. Instant Preview
                    st.text_area(
                        label="Extracted Content Preview",
                        value=content,
                        height=300,
                        key=f"preview_{file_name}"
                    )

                    # 4. Download Options
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.download_button(
                            label="⬇️ Download as Markdown (.md)",
                            data=content,
                            file_name=f"{base_name}_converted.md",
                            mime="text/markdown",
                            key=f"md_{file_name}"
                        )
                    
                    with col2:
                        st.download_button(
                            label="⬇️ Download as Text (.txt)",
                            data=content,
                            file_name=f"{base_name}_converted.txt",
                            mime="text/plain",
                            key=f"txt_{file_name}"
                        )

                    # Cleanup temp file
                    os.remove(temp_path)

                except Exception as e:
                    # 5. Resilience / Error Handling
                    st.error(f"⚠️ Could not read **{file_name}**. Please check the format.")
                    # Log error for developer visibility in console
                    print(f"Error processing {file_name}: {e}")
                    if os.path.exists(temp_path):
                        os.remove(temp_path)

if __name__ == "__main__":
    main()
  
