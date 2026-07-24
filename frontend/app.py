import streamlit as st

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
    from runner import run_tests
except Exception:
    run_tests = None


# -------------------------------------------------
# Page Config
# -------------------------------------------------

st.set_page_config(
    page_title="AI Unit Test Generator",
    page_icon="🧪",
    layout="wide"
)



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


# -------------------------------------------------
# Header
# -------------------------------------------------

st.title("Automatische Generierung von Unit Tests mit Agentic AI")

st.markdown(
    """
    Dieses Tool analysiert Python-Code, generiert automatisch Unit Tests mit `pytest`,
    führt die Tests aus und zeigt die Testabdeckung an.
    """
)

st.divider()


# -------------------------------------------------
# Sidebar
# -------------------------------------------------

with st.sidebar:
    st.header("Projekt-Ablauf")

    st.markdown(
        """
        **1. Datei hochladen**  
        **2. Tests generieren**  
        **3. Tests ausführen**  
        **4. Coverage anzeigen**  
        **5. Testdatei herunterladen**
        """
    )


    st.markdown("---")
    st.subheader("Status")

    if st.session_state.uploaded_code:
        st.success("Datei hochgeladen")
    else:
        st.warning("Keine Datei hochgeladen")

    if st.session_state.generated_tests:
        st.success("Tests generiert")
    else:
        st.warning("Tests noch nicht generiert")

    if st.session_state.test_result:
        st.success("Tests ausgeführt")
    else:
        st.warning("Tests noch nicht ausgeführt")


# -------------------------------------------------
# Main Layout
# -------------------------------------------------

tab_upload, tab_tests, tab_results = st.tabs(
    ["1. Upload", "2. Generierte Tests", "3. Ergebnisse & Coverage"]
)


# -------------------------------------------------
# Tab 1: Upload
# -------------------------------------------------

with tab_upload:
    st.subheader("Python-Datei hochladen")

    uploaded_file = st.file_uploader(
        "Wähle eine Python-Datei aus",
        type=["py"]
    )

    if uploaded_file is not None:
        try:
            code = uploaded_file.getvalue().decode("utf-8")

            is_new_file = (
                st.session_state.uploaded_filename != uploaded_file.name
                or st.session_state.uploaded_code != code
            )

            if is_new_file:
                st.session_state.uploaded_code = code
                st.session_state.uploaded_filename = uploaded_file.name

                # Reset only when a new file is uploaded
                st.session_state.generated_tests = ""
                st.session_state.test_result = None

            st.success(f"Datei erfolgreich hochgeladen: {uploaded_file.name}")

            st.markdown("### Code-Vorschau")
            st.code(code, language="python")

        except UnicodeDecodeError:
            st.error(
                "Die Datei konnte nicht als UTF-8 gelesen werden. "
                "Bitte lade eine normale Python-Datei hoch."
            )
    else:
        st.warning("Bitte lade zuerst eine Python-Datei hoch.")


# -------------------------------------------------
# Tab 2: Generate Tests
# -------------------------------------------------

with tab_tests:
    st.subheader("Unit Tests generieren")

    if AGENT_IMPORT_ERROR is not None:
        st.error("agent.py konnte nicht importiert werden.")
        st.code(
            f"{type(AGENT_IMPORT_ERROR).__name__}: {AGENT_IMPORT_ERROR}",
            language="text"
        )

    if st.session_state.uploaded_code == "":
        st.warning("Bitte lade zuerst eine Python-Datei im Upload-Tab hoch.")
    else:
        col1, col2 = st.columns([1, 2])

        with col1:
            generate_button = st.button("Tests generieren", type="primary")

        with col2:
            st.write(f"Datei: `{st.session_state.uploaded_filename}`")

        if generate_button:
            if generate_tests is None:
                st.error(
                    "Die AI-Funktion `generate_tests` ist nicht verfügbar. "
                    "Bitte prüfe die Datei agent.py."
                )
            else:
                with st.spinner("Tests werden mit AI generiert..."):
                    try:
                        generated_tests = generate_tests(
                            st.session_state.uploaded_code,
                            st.session_state.uploaded_filename
                        )

                        st.session_state.generated_tests = generated_tests
                        st.session_state.test_result = None

                        st.success("Tests wurden erfolgreich mit AI generiert.")

                    except Exception as e:
                        st.session_state.generated_tests = ""
                        st.error("Fehler bei der Testgenerierung.")
                        st.code(f"{type(e).__name__}: {e}", language="text")

        if st.session_state.generated_tests:
            st.markdown("### Generierte pytest-Tests")
            st.code(st.session_state.generated_tests, language="python")

            st.download_button(
                label="test_generated.py herunterladen",
                data=st.session_state.generated_tests,
                file_name="test_generated.py",
                mime="text/x-python"
            )


# -------------------------------------------------
# Tab 3: Results, Coverage and Iterative Process
# -------------------------------------------------

with tab_results:
    st.subheader("Tests ausführen und Coverage anzeigen")

    if st.session_state.generated_tests == "":
        st.warning("Bitte generiere zuerst Tests.")

    else:
        run_button = st.button(
            "Tests ausführen",
            type="primary"
        )

        if run_button:
            with st.status(
                "Agentischer Testprozess läuft...",
                expanded=True
            ) as process_status:

                try:
                    if run_tests is None:
                        st.error(
                            "Das Test-Backend ist derzeit nicht verfügbar."
                        )
                        process_status.update(
                            label="Backend nicht verfügbar",
                            state="error"
                        )

                    else:
                        st.write("Generierte Tests werden ausgeführt...")

                        result = run_tests(
                            st.session_state.uploaded_code,
                            st.session_state.generated_tests,
                            st.session_state.uploaded_filename
                        )

                        st.session_state.test_result = result

                        if result.get("improved", False):
                            st.write(
                                "Fehler wurden erkannt und die Tests "
                                "wurden durch den AI-Agenten verbessert."
                            )

                        process_status.update(
                            label="Testprozess abgeschlossen",
                            state="complete",
                            expanded=False
                        )

                        st.rerun()

                except Exception as e:
                    st.session_state.test_result = {
                        "status": "failed",
                        "passed": 0,
                        "failed": 1,
                        "coverage": 0,
                        "error_output": f"{type(e).__name__}: {e}",
                        "full_output": "",
                        "improved": False,
                        "attempts": []
                    }

                    process_status.update(
                        label="Fehler beim Testprozess",
                        state="error"
                    )

        # ------------------------------------------
        # Display final result
        # ------------------------------------------

        if st.session_state.test_result is not None:
            result = st.session_state.test_result

            st.markdown("### Testergebnisse")

            metric_col1, metric_col2, metric_col3 = st.columns(3)

            with metric_col1:
                st.metric(
                    "Passed Tests",
                    result.get("passed", 0)
                )

            with metric_col2:
                st.metric(
                    "Failed Tests",
                    result.get("failed", 0)
                )

            with metric_col3:
                st.metric(
                    "Coverage",
                    f'{result.get("coverage", 0)}%'
                )

            corrected_source_code = result.get("corrected_source_code", "")

            if corrected_source_code:
                st.markdown("### Korrigierter Quellcode")

                if result.get("source_was_repaired", False):
                    st.success(
                        "Der AI-Agent hat Fehler im Quellcode erkannt "
                        "und automatisch korrigiert."
                    )

                st.code(
                    corrected_source_code,
                    language="python"
                )

                original_filename = st.session_state.uploaded_filename

                if original_filename.endswith(".py"):
                    corrected_filename = (
                        original_filename[:-3] + "_fixed.py"
                    )
                else:
                    corrected_filename = (
                        original_filename + "_fixed.py"
                    )

                st.download_button(
                    label="Korrigierten Quellcode herunterladen",
                    data=corrected_source_code,
                    file_name=corrected_filename,
                    mime="text/x-python",
                    type="primary"
                )

            coverage = result.get("coverage", 0)
            coverage = min(max(coverage, 0), 100)

            st.progress(coverage / 100)

            if result.get("status") == "passed":
                st.success(
                    "Alle Tests wurden erfolgreich ausgeführt."
                )
            else:
                st.error(
                    "Einige Tests sind fehlgeschlagen."
                )

            # --------------------------------------
            # Iterative improvement timeline
            # --------------------------------------

            attempts = result.get("attempts", [])

            if attempts:
                st.markdown(
                    "### Iterativer Verbesserungsprozess"
                )

                if result.get("improved", False):
                    st.success(
                        "Der AI-Agent hat fehlerhafte Tests "
                        "automatisch verbessert."
                    )

                for index, attempt in enumerate(attempts, start=1):
                    attempt_number = attempt.get(
                        "attempt",
                        index
                    )

                    attempt_status = attempt.get(
                        "status",
                        "unknown"
                    )

                    if attempt_status == "passed":
                        status_text = "Erfolgreich"
                        status_icon = "✅"
                    else:
                        status_text = "Fehlgeschlagen"
                        status_icon = "❌"

                    with st.expander(
                        f"{status_icon} Versuch {attempt_number}: "
                        f"{status_text}",
                        expanded=attempt_status != "passed"
                    ):
                        attempt_col1, attempt_col2, attempt_col3 = (
                            st.columns(3)
                        )

                        with attempt_col1:
                            st.metric(
                                "Passed",
                                attempt.get("passed", 0)
                            )

                        with attempt_col2:
                            st.metric(
                                "Failed",
                                attempt.get("failed", 0)
                            )

                        with attempt_col3:
                            st.metric(
                                "Coverage",
                                f'{attempt.get("coverage", 0)}%'
                            )

                        if attempt.get("error_output"):
                            st.markdown(
                                "**Erkannte Fehlermeldung:**"
                            )
                            st.code(
                                attempt["error_output"],
                                language="text"
                            )

                        if attempt.get("test_code"):
                            st.markdown(
                                "**Testversion dieses Versuchs:**"
                            )
                            st.code(
                                attempt["test_code"],
                                language="python"
                            )

            else:
                st.info(
                    "Für diesen Testlauf wurde kein iterativer "
                    "Verbesserungsprozess durchgeführt."
                )

            # --------------------------------------
            # Final errors
            # --------------------------------------

            st.markdown("### Fehlermeldungen")

            if result.get("error_output"):
                st.code(
                    result["error_output"],
                    language="text"
                )
            else:
                st.info(
                    "Keine Fehlermeldungen vorhanden."
                )

            # --------------------------------------
            # Full pytest output
            # --------------------------------------

            if result.get("full_output"):
                with st.expander(
                    "Vollständige pytest-Ausgabe anzeigen"
                ):
                    st.code(
                        result["full_output"],
                        language="text"
                    )