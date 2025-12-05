# src/api/streamlit_app_llm.py
import streamlit as st
import json
from src.ingestion.pdf_parser import extract_text
from src.preprocessing.cleaner import clean_text
from src.preprocessing.splitter import split_into_clauses
from src.extraction.rules_extractor import extract_interest, extract_amounts, extract_prepayment_clause
from src.risk_detection.risk_rules import detect_risks
from src.llm.prompts import build_contract_prompt
from src.llm.llm_client import call_openai_chat
import os

st.set_page_config(layout="wide", page_title="Car Lease/Loan Contract AI — LLM")
st.title("Car Lease/Loan Contract Review — LLM Demo")

uploaded = st.file_uploader("Upload 1 contract PDF", type=["pdf"], accept_multiple_files=False)

def process_file_bytes(fbytes):
    tmp = "tmp_upload.pdf"
    with open(tmp, "wb") as f:
        f.write(fbytes.getbuffer())
    raw = extract_text(tmp)
    clean = clean_text(raw)
    clauses = split_into_clauses(clean)
    extracted = {
        "interest": extract_interest(clean),
        "amounts": extract_amounts(clean),
        "prepayment_clause": extract_prepayment_clause(clean),
        "clauses_text": " ".join(clauses[:20])
    }
    flags = detect_risks(extracted)
    return clean, extracted, flags

if uploaded:
    clean, extracted, flags = process_file_bytes(uploaded)
    st.subheader("Extracted fields")
    st.json(extracted)
    st.subheader("Risk flags")
    st.json(flags)

    st.markdown("---")
    st.write("LLM integration (call OpenAI)")
    enable_call = st.checkbox("Enable LLM call (requires OPENAI_API_KEY in environment)", value=False)
    model = st.selectbox("Model (choose model you have access to)", options=["gpt-4o-mini", "gpt-4", "gpt-4o"], index=0)
    if enable_call:
        st.info("LLM calls will be billed to your OpenAI account. Ensure your API key is set as an environment variable.")
        prompt = build_contract_prompt(extracted, flags)
        st.subheader("Prompt preview (you can edit before sending)")
        prompt_area = st.text_area("LLM Prompt", value=prompt, height=300)
        if st.button("Call LLM and Generate Negotiation Points"):
            with st.spinner("Calling LLM..."):
                try:
                    resp = call_openai_chat(prompt_area, model=model)
                    st.subheader("LLM Response (parsed)")
                    st.json(resp)
                    # allow download
                    st.download_button("Download LLM JSON", json.dumps(resp, indent=2), file_name="negotiation_response.json")
                except Exception as e:
                    st.error(f"LLM call failed: {e}")
else:
    st.info("Upload a single PDF to start.")
