"""
MediGuard Flow - Streamlit Application Interface
An enhanced, professional front-end dashboard for the MediGuard Flow Agentic AI project.
Implements custom styling, responsive widgets, and integrates the PDF Reader module.
"""

import os
import streamlit as st
from io import BytesIO
from dotenv import load_dotenv
from tools.pdf_reader import extract_text_from_pdf
from graph.builder import build_graph
from graph.state import MedicalState
from agents.report_generator import generate_final_report
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Preformatted
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle

load_dotenv()

# Compile the workflow graph
compiled_graph = build_graph()


def generate_pdf(text: str) -> bytes:
    """Generates a PDF byte stream from formatted text using ReportLab, preserving formatting."""
    # Safe character replacements for default ReportLab fonts
    safe_text = text.replace("⚠", "[WARNING]").replace("•", "*")
    
    buffer = BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )
    
    styles = getSampleStyleSheet()
    style = ParagraphStyle(
        name="CourierPreformatted",
        parent=styles["Normal"],
        fontName="Courier",
        fontSize=9,
        leading=11
    )
    
    pre = Preformatted(safe_text, style, maxLineLength=80)
    doc.build([pre])
    pdf_data = buffer.getvalue()
    buffer.close()
    return pdf_data


# ==============================================================================
# PAGE CONFIGURATION
# ==============================================================================
st.set_page_config(
    page_title="MediGuard Flow",
    page_icon="🩺",
    layout="wide"
)

# ==============================================================================
# CUSTOM STYLING (CSS)
# ==============================================================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700&family=Outfit:wght@400;600;700;800&display=swap');
    
    /* Font definitions */
    html, body, [class*="css"] {
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    
    h1, h2, h3, h4 {
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
    }

    /* Primary header card */
    .header-card {
        background: linear-gradient(135deg, #0f172a 0%, #1e293b 100%);
        color: #f8fafc;
        padding: 2.5rem;
        border-radius: 16px;
        margin-bottom: 2.5rem;
        border: 1px solid #334155;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.1), 0 8px 10px -6px rgba(0, 0, 0, 0.1);
    }
    
    .header-main-title {
        font-size: 2.6rem;
        font-weight: 800;
        margin: 0;
        letter-spacing: -0.025em;
        background: linear-gradient(135deg, #38bdf8 0%, #818cf8 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .header-subtitle {
        font-size: 1.15rem;
        margin-top: 0.6rem;
        color: #94a3b8;
        font-weight: 400;
    }

    /* Custom sidebar formatting */
    .sidebar-header {
        font-size: 1.5rem;
        font-weight: 800;
        color: #0f172a;
        margin-bottom: 0.2rem;
    }
    .sidebar-tagline {
        font-size: 0.9rem;
        font-style: italic;
        color: #475569;
        margin-bottom: 1rem;
        line-height: 1.3;
    }

    /* Footer styling */
    .footer {
        text-align: center;
        padding: 2.5rem 0;
        font-size: 0.9rem;
        color: #64748b;
        border-top: 1px solid #e2e8f0;
        margin-top: 5rem;
        font-weight: 500;
    }
</style>
""", unsafe_allow_html=True)





# ==============================================================================
# HEADER RENDERER
# ==============================================================================
def render_header():
    """Renders the top branding card with a title, subtitle, and icons/emojis."""
    st.markdown("""
    <div class="header-card">
        <h1 class="header-main-title">🩺 MediGuard Flow</h1>
        <div class="header-subtitle">
            ✨ <b>AI-Powered Medical Report Simplifier</b><br/>
            Convert complex clinical records into patient-friendly language while verifying safety and accuracy.
        </div>
    </div>
    """, unsafe_allow_html=True)


# ==============================================================================
# INPUT SECTION RENDERER
# ==============================================================================
def render_input_section():
    """Renders the PDF drag & drop, the OR separator, the text area, and the analyze button."""
    st.markdown("### 📥 Document Ingestion")
    
    # Drag & Drop PDF Uploader (Accepts only PDF, widget unmodified)
    uploaded_file = st.file_uploader(
        "Drag and drop your medical report (PDF) here",
        type=["pdf"],
        help="Upload patient charts, clinical summaries, or laboratory tests in PDF format."
    )

    # Visual OR Separator
    st.markdown(
        "<div style='text-align: center; margin: 1.5rem 0; font-weight: bold; color: #64748b;'>— OR —</div>",
        unsafe_allow_html=True
    )

    # Large text input area (widget unmodified)
    text_input = st.text_area(
        "Paste clinical text directly",
        height=200,
        placeholder="Paste your medical report here...",
        help="Paste physician records, lab findings, or notes to analyze directly."
    )

    # Add space helper
    st.markdown("<div style='height: 15px;'></div>", unsafe_allow_html=True)

    # Primary analysis trigger button
    analyze_clicked = st.button("🔍 Analyze Report", use_container_width=True, type="primary")

    return analyze_clicked, uploaded_file, text_input


# ==============================================================================
# OUTPUT CARDS / PLACEHOLDERS RENDERER
# ==============================================================================
def render_output_section(is_analyzed: bool):
    """
    Renders dynamic agent output sections organized into expanders.
    
    Args:
        is_analyzed (bool): Flags if the user has triggered an analysis.
    """
    st.markdown("---")
    st.markdown("### 📊 Analysis Output")
    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # 1. 📝 Patient-Friendly Summary Expander
    with st.expander("📝 Patient-Friendly Summary", expanded=True):
        if is_analyzed:
            st.markdown(st.session_state.simplified_report)
        else:
            st.info("Awaiting report analysis to generate patient-friendly summary.")

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # 2. 📚 Medical Terms Expander
    with st.expander("📚 Medical Terms", expanded=False):
        if is_analyzed:
            if st.session_state.medical_dictionary:
                for term, details in st.session_state.medical_dictionary.items():
                    st.markdown(f"### • {details.get('simple_name', '')}")
                    st.write(f"**Simple Name:** {details.get('simple_name', '')}")
                    st.write(f"**Medical Term:** {term}")
                    st.write(f"**Meaning:** {details.get('meaning', '')}")
                    st.write(f"**Category:** {details.get('category', '')}")
                    st.markdown("---")
            else:
                st.write("No medical jargon terms from the dictionary were identified in the text.")
        else:
            st.info("Awaiting report analysis to identify and define clinical jargon.")

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # 3. ✔ Medical Audit Expander
    with st.expander("✔ Medical Audit", expanded=False):
        if is_analyzed:
            st.markdown(st.session_state.audit_report)
        else:
            st.info("Awaiting report analysis to audit translation accuracy.")

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # 4. ⚠ Emergency Status Expander
    with st.expander("⚠ Emergency Status", expanded=True):
        if is_analyzed:
            if st.session_state.emergency_detected:
                terms_str = ", ".join(st.session_state.emergency_terms)
                st.warning(
                    f"🚨 **Emergency terms detected:** {terms_str}\n\n"
                    "Immediate clinical attention is required."
                )
            else:
                st.success("No emergency terms detected.")
        else:
            st.info("Awaiting report analysis to run emergency triage check.")

    st.markdown("<div style='height: 10px;'></div>", unsafe_allow_html=True)

    # 5. 📄 Disclaimer Expander
    with st.expander("📄 Disclaimer", expanded=False):
        if is_analyzed:
            st.markdown(st.session_state.disclaimer)
        else:
            st.info("Awaiting report analysis to generate regulatory disclaimers.")

    st.markdown("<div style='height: 15px;'></div>", unsafe_allow_html=True)

    # 6. 📋 Final Report Card
    with st.container(border=True):
        st.markdown("#### 📋 Final Combined Medical Report")
        if is_analyzed:
            st.text_area(
                "Complete AI Generated Medical Report",
                value=st.session_state.final_report,
                height=500,
                key="final_report_area",
                disabled=True
            )
            
            # Download buttons side-by-side
            col_dl1, col_dl2 = st.columns(2)
            with col_dl1:
                st.download_button(
                    label="Download TXT",
                    data=st.session_state.final_report,
                    file_name="MediGuard_Report.txt",
                    mime="text/plain",
                    use_container_width=True
                )
            with col_dl2:
                try:
                    pdf_bytes = generate_pdf(st.session_state.final_report)
                    st.download_button(
                        label="Download PDF",
                        data=pdf_bytes,
                        file_name="MediGuard_Report.pdf",
                        mime="application/pdf",
                        use_container_width=True
                    )
                except Exception as ex:
                    st.error(f"Failed to generate PDF: {ex}")
        else:
            st.info("Awaiting report analysis to construct final report.")


# ==============================================================================
# MAIN APPLICATION ENTRY POINT
# ==============================================================================
def main():
    # Render main dashboard branding header
    render_header()

    # Initialize session states for document processing
    if "analyzed" not in st.session_state:
        st.session_state.analyzed = False
    if "extracted_success" not in st.session_state:
        st.session_state.extracted_success = None
    if "extracted_text" not in st.session_state:
        st.session_state.extracted_text = ""
    if "extracted_pages" not in st.session_state:
        st.session_state.extracted_pages = 0
    if "extraction_error" not in st.session_state:
        st.session_state.extraction_error = ""

    # Pipeline output keys
    if "simplified_report" not in st.session_state:
        st.session_state.simplified_report = ""
    if "medical_dictionary" not in st.session_state:
        st.session_state.medical_dictionary = {}
    if "audit_report" not in st.session_state:
        st.session_state.audit_report = ""
    if "disclaimer" not in st.session_state:
        st.session_state.disclaimer = ""
    if "final_report" not in st.session_state:
        st.session_state.final_report = ""
    if "error" not in st.session_state:
        st.session_state.error = ""
    if "emergency_detected" not in st.session_state:
        st.session_state.emergency_detected = False
    if "emergency_terms" not in st.session_state:
        st.session_state.emergency_terms = []

    # Create the main content container
    with st.container():
        # Render the input controls and capture actions
        col_input, col_output = st.columns([1, 1.2], gap="large")

        with col_input:
            analyze_clicked, uploaded_file, text_input = render_input_section()

            # Define analysis workflow logic
            text_to_process = ""
            run_analysis = False

            if analyze_clicked:
                # Reset previous states
                st.session_state.error = ""
                st.session_state.analyzed = False
                
                if uploaded_file is not None:
                    # PDF upload case
                    res = extract_text_from_pdf(uploaded_file)
                    if res["success"]:
                        text_extracted = res["text"]
                        if not text_extracted or not text_extracted.strip():
                            st.session_state.extracted_success = False
                            st.session_state.extracted_text = ""
                            st.session_state.extracted_pages = 0
                            st.session_state.extraction_error = "The extracted text is empty."
                            st.session_state.error = "The extracted text is empty."
                            run_analysis = False
                        else:
                            st.session_state.extracted_success = True
                            st.session_state.extracted_text = text_extracted
                            st.session_state.extracted_pages = res["pages"]
                            st.session_state.extraction_error = ""
                            text_to_process = text_extracted
                            run_analysis = True
                    else:
                        st.session_state.extracted_success = False
                        st.session_state.extracted_text = ""
                        st.session_state.extracted_pages = 0
                        st.session_state.extraction_error = res["error"]
                        st.session_state.error = res["error"]
                        run_analysis = False
                else:
                    # No PDF uploaded. Check if direct text input is provided.
                    if len(text_input.strip()) > 0:
                        st.session_state.extracted_success = None
                        st.session_state.extracted_text = text_input
                        st.session_state.extraction_error = ""
                        text_to_process = text_input
                        run_analysis = True
                    else:
                        # If no PDF is uploaded and no text input is provided: Do nothing.
                        run_analysis = False

                # Execute LangGraph pipeline if validation checks pass
                if run_analysis:
                    with st.spinner("Analyzing medical report..."):
                        try:
                            # 1. Initialize progress bar
                            progress_bar = st.progress(0.0, text="🧬 Building LangGraph workflow...")
                            import time
                            time.sleep(0.3)
                            
                            progress_bar.progress(0.2, text="🕵️ Running safety triage guard...")
                            time.sleep(0.2)
                            
                            # 2. Create the initial MedicalState dictionary
                            initial_state: MedicalState = {
                                "raw_text": text_to_process,
                                "cleaned_text": text_to_process,
                                "emergency_detected": False,
                                "emergency_terms": [],
                                "simplified_report": "",
                                "medical_dictionary": {},
                                "missing_terms": [],
                                "audit_report": "",
                                "disclaimer": "",
                                "final_report": "",
                                "error": ""
                            }
                            
                            progress_bar.progress(0.4, text="✍️ Translating medical jargon...")
                            # Invoke workflow execution using compiled_graph
                            result = compiled_graph.invoke(initial_state)
                            
                            progress_bar.progress(0.7, text="📚 Scanning medical dictionary glossary...")
                            time.sleep(0.2)
                            
                            progress_bar.progress(0.85, text="🔍 Running accuracy clinical audit...")
                            time.sleep(0.2)
                            
                            progress_bar.progress(0.95, text="📄 Attaching disclaimer notices...")
                            result = generate_final_report(result)
                            time.sleep(0.2)
                            
                            progress_bar.progress(1.0, text="✅ Processing complete!")
                            time.sleep(0.3)
                            progress_bar.empty()
                            
                            # 3. Retrieve values and populate session state
                            st.session_state.simplified_report = result.get("simplified_report", "")
                            st.session_state.medical_dictionary = result.get("medical_dictionary", {})
                            st.session_state.audit_report = result.get("audit_report", "")
                            st.session_state.disclaimer = result.get("disclaimer", "")
                            st.session_state.final_report = result.get("final_report", "")
                            st.session_state.error = result.get("error", "")
                            st.session_state.emergency_detected = result.get("emergency_detected", False)
                            st.session_state.emergency_terms = result.get("emergency_terms", [])
                            
                            if st.session_state.error:
                                st.session_state.analyzed = False
                            else:
                                st.session_state.analyzed = True
                                
                        except Exception as ex:
                            err_msg = f"Pipeline execution failed: {str(ex)}"
                            st.session_state.error = err_msg
                            st.session_state.analyzed = False

            # Display PDF extraction success and characteristics below the button
            if st.session_state.extracted_success is True:
                st.success("✅ PDF processed successfully.")
                st.write(f"**Pages:** {st.session_state.extracted_pages}")
                st.write(f"**Total characters extracted:** {len(st.session_state.extracted_text)}")
                
                # Show extracted report heading and text area
                st.markdown("### Extracted Medical Report")
                st.text_area(
                    "Extracted Text content",
                    value=st.session_state.extracted_text,
                    height=250,
                    disabled=True
                )
            elif st.session_state.extracted_success is False:
                st.error(st.session_state.extraction_error)

        with col_output:
            # Display status alerts
            if st.session_state.error:
                st.error(f"❌ Error: {st.session_state.error}")
            elif st.session_state.analyzed:
                st.success("✅ Report successfully analyzed and translated!")

            # Render the resulting placeholder sections
            render_output_section(st.session_state.analyzed)

    # Footer section
    st.markdown("""
    <div class="footer">
        Developed as an Agentic AI Internship Project using LangGraph and Ollama.
    </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    main()
