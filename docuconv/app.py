import sys
import pathlib
from typing import List
import streamlit as st

# Ensure project root on path (works when run via scripts/setup.* or streamlit directly)
_ROOT = pathlib.Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from docuconv import convert_to_pdf, BatchConversionError, FileValidationError  # type: ignore  # noqa: E402
from docuconv.converters import core as conv_core  # type: ignore  # noqa: E402
from docuconv.converters.core import ConversionResult  # type: ignore  # noqa: E402

SUPPORTED_EXTS = conv_core.SUPPORTED_EXTS
MAX_FILES = conv_core.MAX_FILES
MAX_TOTAL_BYTES = conv_core.MAX_TOTAL_BYTES

st.set_page_config(page_title="DocuConv", page_icon="🗎", layout="centered")

# Session state init
if 'results' not in st.session_state:
    st.session_state.results = []

# Header only (dark mode toggle removed)
st.title("DocuConv")

st.caption("Local document to PDF converter - fully offline")

# Pandoc availability notice
if not getattr(conv_core, '_PANDOC_AVAILABLE', False):
    st.warning("Pandoc not detected. Using text extraction fallbacks; install pandoc for higher fidelity conversions.")

st.markdown(
    f"Supported: {', '.join(sorted(SUPPORTED_EXTS))} | Max files: {MAX_FILES} | Total size: {MAX_TOTAL_BYTES//1024//1024}MB"
)

uploaded = st.file_uploader(
    "Upload documents", type=[e.strip('.') for e in SUPPORTED_EXTS], accept_multiple_files=True, help="Drag & drop or browse",
)

# Pre-validate
too_many = False
too_large = False
if uploaded:
    if len(uploaded) > MAX_FILES:
        st.error(f"Too many files (max {MAX_FILES})")
        too_many = True
    total_size = sum(f.size for f in uploaded)
    if total_size > MAX_TOTAL_BYTES:
        st.error("Total size exceeds 10MB limit")
        too_large = True

progress_placeholder = st.empty()
convert_disabled = not uploaded or too_many or too_large

if st.button("Convert to PDF", disabled=convert_disabled, type="primary"):
    if not uploaded:
        st.warning("No files uploaded")
    elif too_many or too_large:
        st.warning("Fix the validation errors above before converting.")
    else:
        files = [(f.name, f.read()) for f in uploaded]
        try:
            progress = progress_placeholder.progress(0, text="Starting conversion...")
            results = convert_to_pdf(files)
            for i, r in enumerate(results, start=1):
                progress.progress(i/len(results), text=f"Converted {r.source_name}")
            progress.empty()
            st.session_state.results = results
        except (BatchConversionError, FileValidationError) as e:
            st.error(str(e))

results = st.session_state.results
if results:
    st.subheader("Results")
    success_count = sum(1 for r in results if not r.error)
    st.write(f"{success_count}/{len(results)} converted successfully")
    for r in results:
        if r.error:
            st.error(f"{r.source_name}: {r.error}")
        else:
            st.download_button(
                label=f"Download {r.source_name}.pdf",
                data=r.pdf_bytes,
                file_name=f"{r.source_name}.pdf",
                mime="application/pdf",
                key=f"dl_{r.source_name}"
            )

reset_col, spacer = st.columns([1,4])
with reset_col:
    if st.button("Reset", help="Clear results and file selection"):
        st.session_state.results = []
        st.rerun()

st.markdown("---")
privacy_msg = "All processing local • No data leaves your machine"
if not getattr(conv_core, '_PANDOC_AVAILABLE', False):
    privacy_msg += " • (Install Pandoc for richer formatting)"
st.caption(privacy_msg)
