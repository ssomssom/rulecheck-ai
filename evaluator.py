import json, re
from pydantic import BaseModel, Field
from rag_client import client, chat_model
from vectorstore import search

# evaluator.py is basically the judge where it looks at the control question, grabs the most relevant texts from the doc (audit report), asks AI to rate and score it then gives you a clean result.

# Template that tells us what the answer must look like.
class AuditResult(BaseModel):
    control_id: str
    coverage: str = Field(description="Covered or Partially or Not Covered")
    gap_summary: list[str]
    risk: str
    recommendation: list[str]
    confidence: float

# Short system prompt and instruction to AI
SYSTEM_PROMPT = """You are a security auditor.
Use only the provided evidence. If evidence is insufficient, return Not Covered.
Respond ONLY with a JSON object with the exact keys:
control_id, coverage (Covered|Partially|Not Covered),
gap_summary (array of up to 3 short strings),
risk (short string),
recommendation (array of up to 2 short strings),
confidence (number 0-1).
Do not include any extra text before or after the JSON.
"""

# This function does the real work for one control. Think of it like a referee for a control question that's asked.
# You give it one question about security, like “Do we enforce least privilege”. 
# It searches your saved chunks of plain text that you got from loaders.py, stored it through vectorstore.py, to find the few bits of text that best answer that question.
# It glues the best chunks found together as evidence.
# It asks the AI to judge using only that evidence and to answer in a tidy JSON shape.
# If the AI answer is messy, it tries to fix it. If it cannot, it returns Not Covered with low confidence.
# To sum it up: For one checklist question one control question,  it gathers the best matching evidence from your indexed chunks, asks the model to judge coverage using only that evidence, then returns a tidy JSON result that your app can display.

# Upload file → extract and clean → chunk → embed and store in Chroma → retrieve top k chunks for the question → send evidence to the model and use only evidence to amswer the question → get JSON result → display and export.
def evaluate_control(control_id: str, control_name: str, question: str, k: int = 5) -> dict:
    # 1) Retrieve evidence
    hits = search(question, k=k)
    docs = hits.get("documents", [[]])[0]

    # If nothing relevant, skip the model call to save time/money
    if not docs:
        return {
            "control_id": control_id,
            "coverage": "Not Covered",
            "gap_summary": ["No relevant evidence was found in uploaded documents."],
            "risk": "Control cannot be verified from available evidence.",
            "recommendation": ["Provide policy/SOP sections that address this control."],
            "confidence": 0.3,
        }

    evidence = "\n---\n".join(docs)

    # 2) Ask the model to judge, forcing JSON output
    resp = client.responses.create(
        model=chat_model,  # ensure this is "gpt-4o-mini" in rag_client.py
        input=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content":
                f"CONTROL: {control_id} - {control_name}\n"
                f"QUESTION: {question}\n"
                f"EVIDENCE:\n{evidence}"
            },
        ],
        temperature=0.2,
        ##response_format={"type": "json_object"},  # <- supported in current SDKs
    )

    txt = resp.output_text.strip()

    # 3) Parse JSON (with a small fallback)
    try:
        data = json.loads(txt)
    except Exception:
        m = re.search(r"\{.*\}", txt, re.S)
        data = json.loads(m.group(0)) if m else {
            "control_id": control_id,
            "coverage": "Not Covered",
            "gap_summary": ["Could not parse model output"],
            "risk": "Unclear",
            "recommendation": ["Re-run analysis with more evidence"],
            "confidence": 0.0,
        }

    # Ensure control_id is set even if the model omitted it
    data.setdefault("control_id", control_id)
    return data