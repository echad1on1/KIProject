import os
import streamlit as st
import httpx

# -------------------------------------------------
# Imports from project files
# -------------------------------------------------

try:
    from agent import generate_tests
except Exception as import_error:
    generate_tests = None
    AGENT_IMPORT_ERROR = import_error
else:
    AGENT_IMPORT_ERROR = None


try:
    from runner import run_tests, repair_code
except Exception:
    run_tests = None
    repair_code = None


BACKEND_URL = os.getenv("BACKEND_URL", "http://localhost:8000")


# -------------------------------------------------
# Page Config & Styling
# -------------------------------------------------

st.set_page_config(
    page_title="AI Unit Test Generator & Self-Healing Agent",
    page_icon="🧪",
    layout="wide"
)

st.markdown("""
<style>
    .main-header {
        font-size: 2.2rem;
        font-weight: 700;
        color: #1E293B;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1.1rem;
        color: #64748B;
        margin-bottom: 1.5rem;
    }
    .badge-online {
        background-color: #DEF7EC;
        color: #03543F;
        font-weight: 600;
        padding: 4px 12px;
        border-radius: 12px;
        font-size: 0.85rem;
    }
    .badge-offline {
        background-color: #FDE8E8;
        color: #9B1C1C;
        font-weight: 600;
        padding: 4px 12px;
        border-radius: 12px;
        font-size: 0.85rem;
    }
</style>
""", unsafe_allow_html=True)


# Check Backend Connection Status
def check_backend():
    try:
        resp = httpx.get(f"{BACKEND_URL}/", timeout=2.0)
        return resp.status_code == 200
    except Exception:
        return False


backend_online = check_backend()


# -------------------------------------------------
# Session State
# -------------------------------------------------

if "uploaded_code" not in st.session_state:
    st.session_state.uploaded_code = ""

if "uploaded_filename" not in st.session_state:
    st.session_state.uploaded_filename = ""

if "generated_tests" not in st.session_state:
    st.session_state.generated_tests = ""

if "test_result" not in st.session_state:
    st.session_state.test_result = None

if "repaired_code" not in st.session_state:
    st.session_state.repaired_code = ""


# -------------------------------------------------
# Header
# -------------------------------------------------

col_title, col_status = st.columns([3, 1])

with col_title:
    st.markdown('<div class="main-header">🧪 AI Unit Test Generator & Self-Healing Agent</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="sub-header">Automatische Testgenerierung mit Agentic AI, Coverage-Analyse & KI-Quellcode-Reparatur</div>',
        unsafe_allow_html=True
    )

with col_status:
    st.write("")
    if backend_online:
        st.markdown('<span class="badge-online">🟢 Backend FastAPI API (Online)</span>', unsafe_allow_html=True)
    else:
        st.markdown('<span class="badge-offline">🟡 Fallback Standalone Modus</span>', unsafe_allow_html=True)

st.divider()


# -------------------------------------------------
# Sidebar
# -------------------------------------------------

with st.sidebar:
    st.header("⚙️ Agenten-Steuerung")

    st.markdown(
        """
        **1. Datei hochladen oder Beispiel wählen**  
        **2. Tests generieren (LLM Feedback-Loop)**  
        **3. Tests ausführen & Coverage prüfen**  
        **4. ✨ AI Quellcode-Reparatur (bei Fehlern)**
        """
    )

    st.markdown("---")
    st.subheader("📊 Status")

    if st.session_state.uploaded_code:
        st.success(f"Code bereit: `{st.session_state.uploaded_filename}`")
    else:
        st.warning("Keine Datei geladen")

    if st.session_state.generated_tests:
        st.success("Tests generiert")
    else:
        st.info("Tests noch nicht generiert")

    if st.session_state.test_result:
        st.success("Tests ausgeführt")
    else:
        st.info("Tests noch nicht ausgeführt")


# -------------------------------------------------
# Main Layout Tabs
# -------------------------------------------------

tab_upload, tab_tests, tab_results = st.tabs(
    ["1. 📁 Upload & Beispiele", "2. 🤖 Generierte Tests", "3. 🚀 Ergebnisse, Coverage & AI-Fix"]
)


# -------------------------------------------------
# Tab 1: Upload & Example Selector
# -------------------------------------------------

with tab_upload:
    st.subheader("Python-Datei hochladen oder Beispiel wählen")

    col_upload, col_examples = st.columns([1, 1])

    with col_upload:
        st.markdown("#### Custom Datei hochladen")
        uploaded_file = st.file_uploader(
            "Wähle eine Python-Datei (.py)",
            type=["py"]
        )

        if uploaded_file is not None:
            try:
                code = uploaded_file.getvalue().decode("utf-8")
                if (st.session_state.uploaded_filename != uploaded_file.name or st.session_state.uploaded_code != code):
                    st.session_state.uploaded_code = code
                    st.session_state.uploaded_filename = uploaded_file.name
                    st.session_state.generated_tests = ""
                    st.session_state.test_result = None
                    st.session_state.repaired_code = ""
            except Exception as e:
                st.error(f"Fehler beim Lesen der Datei: {e}")

    with col_examples:
        st.markdown("#### Schnellauswahl mit mitgelieferten Beispielen")
        btn_col1, btn_col2 = st.columns(2)

        with btn_col1:
            if st.button("🧮 calculator.py laden"):
                example_path = os.path.join(os.path.dirname(__file__), "examples", "calculator.py")
                if os.path.exists(example_path):
                    with open(example_path, "r", encoding="utf-8") as f:
                        st.session_state.uploaded_code = f.read()
                        st.session_state.uploaded_filename = "calculator.py"
                        st.session_state.generated_tests = ""
                        st.session_state.test_result = None
                        st.session_state.repaired_code = ""
                    st.success("calculator.py geladen!")

        with btn_col2:
            if st.button("🐛 order_service_buggy.py laden"):
                example_path = os.path.join(os.path.dirname(__file__), "examples", "order_service_buggy.py")
                if os.path.exists(example_path):
                    with open(example_path, "r", encoding="utf-8") as f:
                        st.session_state.uploaded_code = f.read()
                        st.session_state.uploaded_filename = "order_service_buggy.py"
                        st.session_state.generated_tests = ""
                        st.session_state.test_result = None
                        st.session_state.repaired_code = ""
                    st.success("order_service_buggy.py geladen!")

    if st.session_state.uploaded_code:
        st.markdown(f"### Code-Vorschau: `{st.session_state.uploaded_filename}`")
        st.code(st.session_state.uploaded_code, language="python")


# -------------------------------------------------
# Tab 2: Generate Tests
# -------------------------------------------------

with tab_tests:
    st.subheader("Unit Tests mit Agentic AI generieren")

    if st.session_state.uploaded_code == "":
        st.warning("Bitte lade zuerst eine Python-Datei im Upload-Tab hoch oder wähle ein Beispiel.")
    else:
        col1, col2 = st.columns([1, 2])

        with col1:
            generate_button = st.button("⚡ Tests generieren (LLM Feedback-Loop)", type="primary")

        with col2:
            st.write(f"Aktive Datei: `{st.session_state.uploaded_filename}`")

        if generate_button:
            with st.spinner("AI Agent generiert Tests und analysiert Coverage..."):
                try:
                    generated_tests = generate_tests(
                        st.session_state.uploaded_code,
                        st.session_state.uploaded_filename
                    )

                    st.session_state.generated_tests = generated_tests
                    st.session_state.test_result = None
                    st.session_state.repaired_code = ""
                    st.success("Tests wurden erfolgreich generiert!")

                except Exception as e:
                    st.session_state.generated_tests = ""
                    st.error(f"Fehler bei der Testgenerierung: {e}")

        if st.session_state.generated_tests:
            st.markdown("### Generierter pytest Code")
            st.code(st.session_state.generated_tests, language="python")

            st.download_button(
                label="📥 test_generated.py herunterladen",
                data=st.session_state.generated_tests,
                file_name="test_generated.py",
                mime="text/x-python"
            )


# -------------------------------------------------
# Tab 3: Results, Coverage and AI Code Repair
# -------------------------------------------------

with tab_results:
    st.subheader("Testausführung, Coverage-Messung & AI-Quellcode-Reparatur")

    if st.session_state.generated_tests == "":
        st.warning("Bitte generiere zuerst Tests in Tab 2.")

    else:
        col_run, col_repair = st.columns([1, 1])

        with col_run:
            run_button = st.button("▶️ Tests ausführen", type="primary")

        if run_button:
            with st.spinner("Tests werden ausgeführt..."):
                try:
                    result = run_tests(
                        st.session_state.uploaded_code,
                        st.session_state.generated_tests,
                        st.session_state.uploaded_filename
                    )
                    st.session_state.test_result = result
                    st.rerun()
                except Exception as e:
                    st.error(f"Fehler bei der Testausführung: {e}")

        # ------------------------------------------
        # Display Test Results
        # ------------------------------------------

        if st.session_state.test_result is not None:
            result = st.session_state.test_result

            st.markdown("### 📊 Testergebnisse")

            metric_col1, metric_col2, metric_col3 = st.columns(3)

            with metric_col1:
                st.metric("Passed Tests", result.get("passed", 0))

            with metric_col2:
                st.metric("Failed Tests", result.get("failed", 0))

            with metric_col3:
                coverage_val = result.get("coverage", 0)
                st.metric("Coverage", f"{coverage_val}%")

            st.progress(min(max(coverage_val, 0), 100) / 100.0)

            if result.get("status") == "passed":
                st.success("✅ Alle Unit-Tests wurden erfolgreich bestanden!")
            else:
                st.error("❌ Einige Tests sind fehlgeschlagen (Bugs im Quellcode oder fehlerhafte Assertions erkannt).")

                # AI Self-Healing Source Code Repair trigger!
                st.markdown("---")
                st.markdown("### ✨ Agentic AI Self-Healing: Quellcode automatisch reparieren")
                st.info("Der AI-Agent kann die Fehlermeldungen analysieren und den fehlerhaften Quellcode so korrigieren, dass alle Tests bestehen.")

                if st.button("🛠️ AI Quellcode-Reparatur starten", type="primary"):
                    with st.spinner("AI-Agent analysiert Fehler und repariert den Quellcode..."):
                        if repair_code is not None:
                            repair_res = repair_code(
                                st.session_state.uploaded_code,
                                st.session_state.generated_tests,
                                st.session_state.uploaded_filename
                            )
                            if repair_res.get("status") in ["success", "partial_fix"]:
                                st.session_state.repaired_code = repair_res.get("repaired_source_code", "")
                                st.success("Quellcode wurde erfolgreich vom AI-Agenten repariert!")
                            else:
                                st.error("Reparatur konnte nicht durchgeführt werden.")

            # --------------------------------------
            # Show Repaired Code if available
            # --------------------------------------
            if st.session_state.repaired_code:
                st.markdown("---")
                st.markdown("### 🎯 Reparierter Quellcode (AI Auto-Fix)")
                st.code(st.session_state.repaired_code, language="python")

                orig_filename = st.session_state.uploaded_filename
                fixed_filename = orig_filename.replace(".py", "_fixed.py") if orig_filename.endswith(".py") else orig_filename + "_fixed.py"

                st.download_button(
                    label=f"💾 {fixed_filename} herunterladen",
                    data=st.session_state.repaired_code,
                    file_name=fixed_filename,
                    mime="text/x-python",
                    type="primary"
                )

            # --------------------------------------
            # Full Execution Output
            # --------------------------------------
            if result.get("full_output"):
                with st.expander("🔍 Vollständiges pytest-Protokoll anzeigen"):
                    st.code(result["full_output"], language="text")