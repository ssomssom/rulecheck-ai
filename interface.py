import streamlit as st
import pandas as pd

# Load text extractors, cleaner, and chunker
from loaders import extract_text_pdf, extract_text_docx, clean_text, chunk_by_tokens

# Vector store helpers to save and search chunks
from vectorstore import index_document, search, reset_collection

# Evaluator that scores one control using retrieved evidence
from evaluator import evaluate_control


# 1. Streamlit page setup
st.set_page_config(page_title="Compliance Assistant", layout="wide")
st.title("Compliance Assistant W/ RAG")


# 2. Sidebar controls
with st.sidebar:
    st.subheader("Utilities")
    # Clear the persistent Chroma database on disk
    if st.button("Reset vector store"):
        reset_collection()
        st.success("Cleared the local vector DB")


# 3. File upload
# Accept one or many files in PDF DOCX or TXT
uploaded = st.file_uploader(
    "Upload PDF DOCX or TXT",
    type=["pdf", "docx", "txt"],
    accept_multiple_files=True
)

# When files are uploaded we ingest them
if uploaded:
    for up in uploaded:
        # Read bytes and pick the correct loader based on MIME type
        if up.type == "application/pdf":
            text = extract_text_pdf(up.read())
        elif up.type in ["application/vnd.openxmlformats-officedocument.wordprocessingml.document"]:
            text = extract_text_docx(up.read())
        else:
            # Plain text path for .txt and unknown text types
            text = up.read().decode("utf-8", errors="ignore")

        # Clean messy line breaks spaces and odd characters
        text = clean_text(text)

        # Split into overlapping token sized chunks for retrieval
        chunks = chunk_by_tokens(text, chunk_size=800, overlap=120)

        # Save chunks into Chroma and store each chunk’s embedding vector (meaning) and the original text + metadata
        index_document(doc_id=up.name, chunks=chunks, metadata={"filename": up.name})

    st.success(f"Ingested {len(uploaded)} document(s) into the vector store")


# 4. Quick retrieval sanity check
st.subheader("Quick retrieval test")
q = st.text_input(
    "Type a control style question to make sure that Vector search works properly (Optional)",
    value="Do you enforce least privilege for all roles"
)

# Show the top retrieved chunks so you can verify RAG wiring quickly
if st.button("Search"):
    res = search(q, k=5)
    hits = res.get("documents", [[]])[0]  # list of chunk texts
    metas = res.get("metadatas", [[]])[0] # matching metadata for each chunk
    dists = res.get("distances", [[]])[0] # numeric distances lower is closer

    # Display chunks with a little context
    st.write("Top matches")
    for i, chunk in enumerate(hits):
        meta = metas[i] if i < len(metas) else {}
        dist = dists[i] if i < len(dists) else None
        with st.expander(f"Match {i + 1}  file={meta.get('filename', 'unknown')}  distance={dist}"):
            st.write(chunk)


# 5. Tiny checklist to demonstrate scoring flow
st.subheader("Score a tiny checklist")

# You can replace this with reading controls.csv
controls = pd.read_csv("controls.csv")

# Run evaluation for each control and show a compact table
if st.button("Run scoring"):
    rows = []

    # Loop over each control row and score it
    for _, r in controls.iterrows():
        # evaluate_control retrieves evidence chunks and asks the model for a JSON verdict
        data = evaluate_control(
            control_id=r["id"],
            control_name=r["control"],
            question=r["question"],
            k=5
        )

        # Build a UI friendly row
        rows.append({
            "Control ID": r["id"],
            "Control (Topic discussed)": r["control"],
            "Coverage (How strong the evidence in documents provided is)": data.get("coverage"),
            "Gaps (What’s missing in the uploaded docs relative to the checklist)": "\n".join(f"• {g}" for g in data.get("gap_summary", [])),
            "Risk (What could go wrong if it isn’t fixed)": data.get("risk"),
            "Recommendation (What to do about that gap/problem)": "\n".join(f"• {rec}" for rec in data.get("recommendation", [])),
            "Confidence (How confident AI is about its judgement)": data.get("confidence"),
})


    # Create and display the results table
    df = pd.DataFrame(rows)
    st.dataframe(df.style.set_properties(**{'white-space': 'pre-wrap'}), use_container_width=True)

    # Offer a one click CSV export
    st.download_button(
        "Download CSV",
        df.to_csv(index=False).encode("utf-8-sig"),
        file_name="compliance_results.csv",
        mime="text/csv"
    )
