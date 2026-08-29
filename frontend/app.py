import streamlit as st
import pandas as pd
import json
import os
from datetime import datetime

try:
    from backend_client import (
        call_generate_tests,
        call_run_tests,
        BackendUnavailableError,
    )
except Exception as import_error:
    call_generate_tests = None
    call_run_tests = None
    BackendUnavailableError = Exception
    AGENT_IMPORT_ERROR = import_error
else:
    AGENT_IMPORT_ERROR = None

# -------------------------------------------------
# BLACK AND WHITE CSS
# -------------------------------------------------

st.markdown("""
<style>
    .stApp {
        background-color: #000000;
    }
    .main > div {
        background-color: #000000;
        padding: 20px 30px;
        max-width: 100%;
    }
    h1, h2, h3, h4, h5, h6 {
        color: #ffffff !important;
        font-family: 'Courier New', monospace !important;
        font-weight: 300 !important;
    }
    p, li, div, span, label {
        color: #cccccc !important;
        font-family: 'Courier New', monospace !important;
    }
    .stButton button {
        background-color: #333333 !important;
        color: #ffffff !important;
        border: 1px solid #666666 !important;
        border-radius: 4px !important;
        font-family: 'Courier New', monospace !important;
        font-weight: 400 !important;
        padding: 8px 20px !important;
        transition: all 0.2s ease !important;
    }
    .stButton button:hover {
        background-color: #555555 !important;
        border-color: #888888 !important;
    }
    .stDownloadButton button {
        background-color: #333333 !important;
        color: #ffffff !important;
        border: 1px solid #666666 !important;
        border-radius: 4px !important;
        font-family: 'Courier New', monospace !important;
        font-weight: 400 !important;
        padding: 8px 20px !important;
    }
    .stDownloadButton button:hover {
        background-color: #555555 !important;
        border-color: #888888 !important;
    }
    .stCodeBlock {
        background-color: #111111 !important;
        border: 1px solid #333333 !important;
        border-radius: 4px !important;
    }
    .stCodeBlock pre {
        color: #e0e0e0 !important;
        background-color: #111111 !important;
    }
    .stAlert {
        background-color: #111111 !important;
        border: 1px solid #333333 !important;
        border-radius: 4px !important;
    }
    .stAlert .stAlertContent {
        color: #cccccc !important;
    }
    .stFileUploader {
        background-color: #111111 !important;
        border: 2px dashed #333333 !important;
        border-radius: 4px !important;
    }
    .stFileUploader label {
        color: #888888 !important;
    }
    .stExpander {
        background-color: #111111 !important;
        border: 1px solid #333333 !important;
        border-radius: 4px !important;
    }
    .stExpander summary {
        color: #cccccc !important;
        font-family: 'Courier New', monospace !important;
    }
    .stProgress > div > div {
        background-color: #666666 !important;
    }
    .stProgress > div {
        background-color: #222222 !important;
    }
    .stMetric {
        background-color: #111111 !important;
        border: 1px solid #333333 !important;
        border-radius: 4px !important;
        padding: 15px !important;
    }
    .stMetric label {
        color: #888888 !important;
        font-size: 0.8rem !important;
        font-family: 'Courier New', monospace !important;
    }
    .stMetric .value {
        color: #ffffff !important;
        font-size: 1.8rem !important;
        font-weight: 300 !important;
        font-family: 'Courier New', monospace !important;
    }
    hr {
        border: none;
        height: 1px;
        background: #333333;
        margin: 20px 0;
    }
    .file-info {
        background-color: #111111;
        border: 1px solid #333333;
        border-radius: 4px;
        padding: 15px;
        margin: 10px 0;
        color: #cccccc;
        font-family: 'Courier New', monospace;
        line-height: 1.6;
    }
    .file-info b {
        color: #ffffff;
    }
    .status-text {
        padding: 6px 14px;
        border-radius: 4px;
        font-family: 'Courier New', monospace;
        font-size: 0.9rem;
        display: inline-block;
    }
    .status-text.success {
        color: #88cc88;
        border-left: 3px solid #88cc88;
        background-color: rgba(136, 204, 136, 0.05);
    }
    .status-text.error {
        color: #cc8888;
        border-left: 3px solid #cc8888;
        background-color: rgba(204, 136, 136, 0.05);
    }
    .status-text.warning {
        color: #cccc88;
        border-left: 3px solid #cccc88;
        background-color: rgba(204, 204, 136, 0.05);
    }
    .bug-category {
        background-color: #111111;
        border: 1px solid #333333;
        border-radius: 4px;
        padding: 10px 15px;
        margin: 5px 0;
    }
    .bug-category .title {
        color: #ffffff;
        font-family: 'Courier New', monospace;
        font-weight: bold;
    }
    .bug-category .test {
        color: #cccccc;
        font-family: 'Courier New', monospace;
        padding: 2px 0 2px 20px;
    }
    .bug-category .suggestion {
        color: #888888;
        font-family: 'Courier New', monospace;
        font-size: 0.8rem;
        padding: 2px 0 2px 35px;
        font-style: italic;
    }
    .dataframe {
        background-color: #111111 !important;
        border: 1px solid #333333 !important;
        border-radius: 4px !important;
    }
    .dataframe thead tr th {
        background-color: #1a1a1a !important;
        color: #ffffff !important;
        font-family: 'Courier New', monospace !important;
        border-bottom: 1px solid #333333 !important;
    }
    .dataframe tbody tr td {
        color: #cccccc !important;
        font-family: 'Courier New', monospace !important;
        border-bottom: 1px solid #1a1a1a !important;
    }
    .dataframe tbody tr:hover {
        background-color: #1a1a1a !important;
    }
    .gate-pass {
        color: #88cc88 !important;
        font-family: 'Courier New', monospace !important;
    }
    .gate-fail {
        color: #cc8888 !important;
        font-family: 'Courier New', monospace !important;
    }
    #MainMenu {visibility: hidden;}
    footer {visibility: hidden;}
    header {visibility: hidden;}
</style>
""", unsafe_allow_html=True)

st.set_page_config(
    page_title="Test Generator",
    page_icon="",
    layout="wide"
)

# Session State
if "uploaded_code" not in st.session_state:
    st.session_state.uploaded_code = ""

if "uploaded_filename" not in st.session_state:
    st.session_state.uploaded_filename = ""

if "generated_tests" not in st.session_state:
    st.session_state.generated_tests = ""

if "generation_iterations" not in st.session_state:
    st.session_state.generation_iterations = []

if "test_result" not in st.session_state:
    st.session_state.test_result = None

if "saved_results" not in st.session_state:
    st.session_state.saved_results = []

# Load saved results from file
SAVE_FILE = "saved_results.json"

def load_saved_results():
    if os.path.exists(SAVE_FILE):
        try:
            with open(SAVE_FILE, 'r') as f:
                return json.load(f)
        except:
            return []
    return []

def save_results(results):
    with open(SAVE_FILE, 'w') as f:
        json.dump(results, f, indent=2)

# Header
st.markdown("<h1>Test Generator</h1>", unsafe_allow_html=True)
st.markdown("<p style='color: #666666; letter-spacing: 2px; font-size: 0.8rem;'>AUTONOMOUS TESTING FRAMEWORK</p>", unsafe_allow_html=True)
st.markdown("<hr>", unsafe_allow_html=True)

# Phase 1: Upload
st.markdown("<h2>Phase 1: Upload Source File</h2>", unsafe_allow_html=True)

uploaded_file = st.file_uploader("Choose a Python file (.py)", type=["py"]) 

# Demo loader: load the included calculator sample
if st.button("Load Demo (Calculator)"):
    try:
        demo_path = os.path.join(os.path.dirname(__file__), "..", "demo", "calculator.py")
        # normalize path relative to app root
        demo_path = os.path.normpath(os.path.join(os.getcwd(), "demo", "calculator.py"))
        with open(demo_path, 'r', encoding='utf-8') as f:
            code = f.read()
        st.session_state.uploaded_code = code
        st.session_state.uploaded_filename = "calculator.py"
        st.session_state.generated_tests = ""
        st.session_state.generation_iterations = []
        st.session_state.test_result = None
        st.experimental_rerun()
    except Exception as e:
        st.markdown(f'<div class="status-text error">Demo load failed: {e}</div>', unsafe_allow_html=True)

if uploaded_file is not None:
    try:
        code = uploaded_file.getvalue().decode("utf-8")
        
        if st.session_state.uploaded_filename != uploaded_file.name or st.session_state.uploaded_code != code:
            st.session_state.uploaded_code = code
            st.session_state.uploaded_filename = uploaded_file.name
            st.session_state.generated_tests = ""
            st.session_state.generation_iterations = []
            st.session_state.test_result = None
        
        st.markdown(f"""
        <div class="file-info">
            <b>File:</b> {uploaded_file.name}<br>
            <b>Lines:</b> {len(code.split(chr(10)))}<br>
            <b>Size:</b> {len(code)} bytes
        </div>
        """, unsafe_allow_html=True)
        
        with st.expander("View source code"):
            st.code(code, language="python")
        
    except Exception as e:
        st.markdown(f'<div class="status-text error">Error: {e}</div>', unsafe_allow_html=True)

st.markdown("<hr>", unsafe_allow_html=True)

# Phase 2: Generate Tests
st.markdown("<h2>Phase 2: Generate Tests</h2>", unsafe_allow_html=True)

if st.session_state.uploaded_code == "":
    st.markdown('<div class="status-text warning">Please upload a file first</div>', unsafe_allow_html=True)
else:
    col1, col2 = st.columns([1, 3])
    
    with col1:
        generate_button = st.button("Generate Tests", type="primary")
    
    with col2:
        st.markdown(f"<p style='padding-top: 8px; color: #666666;'>File: {st.session_state.uploaded_filename}</p>", unsafe_allow_html=True)
    
    if generate_button:
        if call_generate_tests is None:
            st.markdown('<div class="status-text error">Backend not available</div>', unsafe_allow_html=True)
        else:
            with st.spinner("Generating tests..."):
                try:
                    response = call_generate_tests(
                        st.session_state.uploaded_code,
                        st.session_state.uploaded_filename
                    )
                    
                    if response.get("status") in ["success", "partial"]:
                        st.session_state.generated_tests = response.get("final_test_code", "")
                        st.session_state.generation_iterations = response.get("iterations", [])
                        st.session_state.test_result = None
                        
                        cov = response.get("coverage_percent", 0)
                        n_iter = response.get("total_iterations", 1)
                        
                        if response.get("status") == "success":
                            st.markdown(f'<div class="status-text success">Generation complete: {cov}% coverage</div>', unsafe_allow_html=True)
                        else:
                            st.markdown(f'<div class="status-text warning">Partial: {cov}% coverage</div>', unsafe_allow_html=True)
                        
                        st.markdown(f"<p style='color: #666666;'>Iterations: {n_iter}</p>", unsafe_allow_html=True)
                    else:
                        st.markdown(f'<div class="status-text error">Failed: {response.get("message", "Unknown error")}</div>', unsafe_allow_html=True)
                        
                except Exception as e:
                    st.markdown(f'<div class="status-text error">Error: {e}</div>', unsafe_allow_html=True)
    
    if st.session_state.generated_tests:
        st.markdown("<h3>Generated Test Code</h3>", unsafe_allow_html=True)
        st.code(st.session_state.generated_tests, language="python")
        
        st.download_button(
            label="Download test_generated.py",
            data=st.session_state.generated_tests,
            file_name="test_generated.py",
            mime="text/x-python"
        )

st.markdown("<hr>", unsafe_allow_html=True)

# Phase 3: Run Tests
st.markdown("<h2>Phase 3: Run Tests and Analyze</h2>", unsafe_allow_html=True)

if st.session_state.generated_tests == "":
    st.markdown('<div class="status-text warning">Please generate tests first</div>', unsafe_allow_html=True)
else:
    run_button = st.button("Run Tests", type="primary")
    
    if run_button:
        if call_run_tests is None:
            st.markdown('<div class="status-text error">Backend not available</div>', unsafe_allow_html=True)
        else:
            with st.spinner("Running tests..."):
                try:
                    run_result = call_run_tests(
                        st.session_state.uploaded_code,
                        st.session_state.generated_tests
                    )
                    
                    coverage = run_result.get("coverage_percent", 0)
                    passed_tests = run_result.get("passed_tests", [])
                    failed_tests = run_result.get("failed_tests", [])
                    
                    result = {
                        "filename": st.session_state.uploaded_filename,
                        "timestamp": datetime.now().isoformat(),
                        "status": "passed" if len(failed_tests) == 0 else "failed",
                        "passed": len(passed_tests),
                        "failed": len(failed_tests),
                        "coverage": coverage,
                        "passed_tests": passed_tests,
                        "failed_tests": failed_tests,
                        "error_output": run_result.get("error", ""),
                        "full_output": run_result.get("full_output", ""),
                        "attempts": []
                    }
                    
                    if st.session_state.generation_iterations:
                        for it in st.session_state.generation_iterations:
                            result["attempts"].append({
                                "attempt": it.get("iteration", 1),
                                "coverage": it.get("coverage_percent", 0),
                                "passed": len(it.get("passed_tests", [])),
                                "failed": len(it.get("failed_tests", [])),
                                "passed_tests": it.get("passed_tests", []),
                                "failed_tests": it.get("failed_tests", []),
                            })
                    
                    st.session_state.test_result = result
                    
                    # Save result
                    saved = load_saved_results()
                    saved.append(result)
                    save_results(saved)
                    st.session_state.saved_results = saved
                    
                    st.rerun()
                    
                except Exception as e:
                    st.markdown(f'<div class="status-text error">Error: {e}</div>', unsafe_allow_html=True)
    
    # Display Results
    if st.session_state.test_result is not None:
        result = st.session_state.test_result
        attempts = result.get("attempts", [])
        
        # 1. KEY METRICS
        st.markdown("<h3>Iteration Performance Metrics</h3>", unsafe_allow_html=True)
        
        coverage_improvement = 0
        pass_rate = 0
        bug_fix_rate = 0
        
        if attempts:
            first = attempts[0]
            last = attempts[-1]
            coverage_improvement = last.get("coverage", 0) - first.get("coverage", 0)
            total_tests = result.get("passed", 0) + result.get("failed", 0)
            pass_rate = (result.get("passed", 0) / total_tests * 100) if total_tests > 0 else 0
            
            if len(attempts) >= 2:
                first_failed = first.get("failed", 0)
                last_failed = last.get("failed", 0)
                if first_failed > 0:
                    bug_fix_rate = ((first_failed - last_failed) / first_failed * 100)
                else:
                    bug_fix_rate = 0
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric("Total Iterations", len(attempts))
            st.metric("Initial Coverage", f"{attempts[0]['coverage']}%" if attempts else "0%")
        with col2:
            st.metric("Final Coverage", f"{result.get('coverage', 0)}%")
            st.metric("Coverage Delta", f"+{coverage_improvement}%" if coverage_improvement > 0 else f"{coverage_improvement}%")
        with col3:
            total_tests = result.get("passed", 0) + result.get("failed", 0)
            st.metric("Total Tests", total_tests)
            st.metric("Pass Rate", f"{pass_rate:.1f}%")
        with col4:
            st.metric("Bugs Found", result.get("failed", 0))
            st.metric("Bug Fix Rate", f"{bug_fix_rate:.1f}%" if bug_fix_rate > 0 else "0%")
        
        st.markdown("<hr>", unsafe_allow_html=True)
        
        # 2. COVERAGE PROGRESS CHART
        if attempts and len(attempts) > 0:
            st.markdown("<h3>Coverage Progress</h3>", unsafe_allow_html=True)
            
            chart_data = pd.DataFrame({
                'Iteration': [f"I{a['attempt']}" for a in attempts],
                'Coverage (%)': [a['coverage'] for a in attempts]
            })
            st.bar_chart(chart_data.set_index('Iteration'))
            
            if coverage_improvement > 0:
                st.markdown(f'<div class="status-text success">Coverage improved by {coverage_improvement}% over {len(attempts)} iterations</div>', unsafe_allow_html=True)
            elif coverage_improvement == 0:
                st.markdown(f'<div class="status-text warning">Coverage unchanged at {attempts[0]["coverage"]}%</div>', unsafe_allow_html=True)
        
        st.markdown("<hr>", unsafe_allow_html=True)
        
        # 3. ITERATION ANALYSIS with test lists
        if attempts:
            st.markdown("<h3>Iteration Analysis</h3>", unsafe_allow_html=True)
            
            for attempt in attempts:
                total = attempt.get('passed', 0) + attempt.get('failed', 0)
                pass_rate_iter = (attempt.get('passed', 0) / total * 100) if total > 0 else 0
                status_icon = "[PASS]" if attempt.get("failed", 0) == 0 else "[FAIL]"
                
                with st.expander(f"{status_icon} Iteration {attempt.get('attempt', 1)} - Coverage: {attempt.get('coverage', 0)}% - Pass Rate: {pass_rate_iter:.1f}%"):
                    col1, col2 = st.columns(2)
                    with col1:
                        st.metric("Tests Passed", attempt.get('passed', 0))
                        st.metric("Tests Failed", attempt.get('failed', 0))
                    with col2:
                        st.metric("Pass Rate", f"{pass_rate_iter:.1f}%")
                    
                    # Show list of tests in this iteration
                    st.markdown("<b>All Tests in this Iteration:</b>", unsafe_allow_html=True)
                    all_tests = attempt.get('passed_tests', []) + attempt.get('failed_tests', [])
                    if all_tests:
                        for test in all_tests:
                            if test in attempt.get('failed_tests', []):
                                st.markdown(f"- ❌ {test}")
                            else:
                                st.markdown(f"- ✅ {test}")
                    else:
                        st.markdown("<i>No tests recorded</i>", unsafe_allow_html=True)
        
        st.markdown("<hr>", unsafe_allow_html=True)
        
        # 4. QUALITY GATES
        st.markdown("<h3>Quality Gates</h3>", unsafe_allow_html=True)
        
        gates = {
            "Coverage Target (>=90%)": result.get('coverage', 0) >= 90,
            "No Critical Bugs (<3 failures)": result.get('failed', 0) < 3,
            "Test Stability (<=3 iterations)": len(attempts) <= 3,
            "Positive Improvement": coverage_improvement > 0 if attempts else False
        }
        
        for gate, passed in gates.items():
            status = "PASS" if passed else "FAIL"
            color = "#88cc88" if passed else "#cc8888"
            st.markdown(f'<div style="color: {color}; font-family: monospace;">{status} - {gate}</div>', unsafe_allow_html=True)
        
        # 5. BUG ANALYSIS
        if result.get("failed", 0) > 0:
            st.markdown("<hr>", unsafe_allow_html=True)
            st.markdown("<h3>Bug Analysis</h3>", unsafe_allow_html=True)
            
            failed_tests = result.get("failed_tests", [])
            
            bug_categories = {
                "Edge Cases": [],
                "Error Handling": [],
                "Logic Errors": [],
                "Return Values": [],
                "Other": []
            }
            
            for test in failed_tests:
                if "zero" in test.lower() or "empty" in test.lower():
                    bug_categories["Edge Cases"].append(test)
                elif "negative" in test.lower() or "error" in test.lower():
                    bug_categories["Error Handling"].append(test)
                elif "subtract" in test.lower() or "multiply" in test.lower() or "add" in test.lower():
                    bug_categories["Logic Errors"].append(test)
                elif "fibonacci" in test.lower() or "factorial" in test.lower() or "average" in test.lower():
                    bug_categories["Return Values"].append(test)
                else:
                    bug_categories["Other"].append(test)
            
            for category, tests in bug_categories.items():
                if tests:
                    st.markdown(f"""
                    <div class="bug-category">
                        <div class="title">[BUG] {category} ({len(tests)} tests)</div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    for test in tests:
                        suggestion = ""
                        if "negative" in test:
                            suggestion = "→ Check handling of negative values"
                        elif "zero" in test:
                            suggestion = "→ Check edge case when value is zero"
                        elif "empty" in test:
                            suggestion = "→ Check handling of empty collections"
                        elif "divide" in test and "zero" in test:
                            suggestion = "→ Check division by zero handling"
                        elif "fibonacci" in test:
                            suggestion = "→ Check base cases for n=0,1,2"
                        elif "factorial" in test:
                            suggestion = "→ Check error handling for negative numbers"
                        elif "average" in test:
                            suggestion = "→ Check handling of empty or invalid input"
                        
                        st.markdown(f"""
                        <div class="bug-category">
                            <div class="test">- {test}</div>
                            <div class="suggestion">{suggestion}</div>
                        </div>
                        """, unsafe_allow_html=True)
        
        # 6. ERROR DETAILS
        if result.get("error_output"):
            st.markdown("<hr>", unsafe_allow_html=True)
            st.markdown("<h3>Error Details</h3>", unsafe_allow_html=True)
            st.code(result["error_output"], language="text")
        
        # 7. FULL OUTPUT
        if result.get("full_output"):
            with st.expander("Full pytest output"):
                st.code(result["full_output"], language="text")

# -------------------------------------------------
# SAVED RESULTS SECTION
# -------------------------------------------------

st.markdown("<hr>", unsafe_allow_html=True)
st.markdown("<h2>Saved Test Results</h2>", unsafe_allow_html=True)

# Load saved results
saved_results = load_saved_results()

if saved_results:
    # Show list of saved results
    for idx, result in enumerate(saved_results):
        filename = result.get("filename", "unknown")
        timestamp = result.get("timestamp", "unknown")
        coverage = result.get("coverage", 0)
        passed = result.get("passed", 0)
        failed = result.get("failed", 0)
        status = result.get("status", "unknown")
        
        status_icon = "[PASS]" if status == "passed" else "[FAIL]"
        status_color = "#88cc88" if status == "passed" else "#cc8888"
        
        with st.expander(f"{status_icon} {filename} - Coverage: {coverage}% - {timestamp[:19]}"):
            st.markdown(f"""
            <div style="font-family: monospace; color: #cccccc;">
                <b>File:</b> {filename}<br>
                <b>Date:</b> {timestamp}<br>
                <b>Status:</b> <span style="color: {status_color};">{status.upper()}</span><br>
                <b>Coverage:</b> {coverage}%<br>
                <b>Passed:</b> {passed}<br>
                <b>Failed:</b> {failed}<br>
            </div>
            """, unsafe_allow_html=True)
            
            # Show iteration history
            attempts = result.get("attempts", [])
            if attempts:
                st.markdown("<b>Iteration History:</b>", unsafe_allow_html=True)
                df_data = []
                for attempt in attempts:
                    df_data.append({
                        "Iteration": attempt.get("attempt", 1),
                        "Coverage": f"{attempt.get('coverage', 0)}%",
                        "Passed": attempt.get("passed", 0),
                        "Failed": attempt.get("failed", 0)
                    })
                df = pd.DataFrame(df_data)
                st.dataframe(df, use_container_width=True, hide_index=True)
            
            # Show tests from each iteration
            if attempts:
                for attempt in attempts:
                    all_tests = attempt.get('passed_tests', []) + attempt.get('failed_tests', [])
                    if all_tests:
                        with st.expander(f"Tests from Iteration {attempt.get('attempt', 1)}"):
                            for test in all_tests:
                                if test in attempt.get('failed_tests', []):
                                    st.markdown(f"- ❌ {test}")
                                else:
                                    st.markdown(f"- ✅ {test}")
            
            # Button to load this result
            if st.button(f"Load this result", key=f"load_{idx}"):
                st.session_state.test_result = result
                st.session_state.uploaded_filename = filename
                st.rerun()
            
            # Button to delete this result
            if st.button(f"Delete", key=f"delete_{idx}"):
                saved_results.pop(idx)
                save_results(saved_results)
                st.rerun()
else:
    st.markdown('<div class="status-text warning">No saved results found</div>', unsafe_allow_html=True)