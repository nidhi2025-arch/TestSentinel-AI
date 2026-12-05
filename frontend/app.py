"""Streamlit dashboard connected to implemented TestSentinel API routes."""

import json
import os

import httpx
import streamlit as st

API = os.getenv("API_BASE_URL", "http://127.0.0.1:8000").rstrip("/")
if API and not API.startswith(("http://", "https://")):
    API = "https://" + API
PAGES = [
    "Overview",
    "Requirement Studio",
    "Knowledge Base",
    "AI Agent Workflow",
    "Test Case Studio",
    "Human Approval Center",
    "Execution Center",
    "Defect Intelligence",
    "AI Evaluation and Observability",
    "Reports and Settings",
]
st.set_page_config(page_title="TestSentinel AI", page_icon="Shield", layout="wide")
st.markdown(
    """<style>
    .stApp{background:#f4f7fb;color:#14243a}.block-container{padding-top:1.5rem}
    [data-testid="stSidebar"]{background:#10233f}
    .hero{background:linear-gradient(110deg,#10233f,#1c4f82);
    padding:1.4rem 2rem;border-radius:14px;color:white}
    </style>""",
    unsafe_allow_html=True,
)
with st.sidebar:
    st.title("TestSentinel AI")
    selected = st.radio("Workspace", PAGES)
st.markdown(
    '<div class="hero"><h1>Quality Engineering Command Center</h1>'
    "<p>Synthetic banking · evidence-aware · mock-first</p></div>",
    unsafe_allow_html=True,
)


def api_get(path: str, **params):
    response = httpx.get(f"{API}{path}", params=params or None, timeout=10)
    response.raise_for_status()
    return response.json()


def api_post(path: str, payload: dict | None = None, *, headers: dict | None = None, files=None):
    response = httpx.post(f"{API}{path}", json=payload, headers=headers, files=files, timeout=30)
    response.raise_for_status()
    return response.json()


try:
    info = api_get("/api/v1/system/info")
    health = "Connected"
except httpx.HTTPError as exc:
    info, health = {}, f"Unavailable ({exc})"
col1, col2, col3 = st.columns(3)
col1.metric("Backend", health)
col2.metric("Version", info.get("version", "unavailable"))
col3.metric("Provider", info.get("llm_provider", "unavailable"))
st.subheader(selected)

if selected == "Overview":
    if info:
        st.json(info)
        try:
            st.metric("Persisted evaluations", len(api_get("/api/v1/evaluations")))
        except httpx.HTTPError as exc:
            st.warning(str(exc))
elif selected == "Requirement Studio":
    text = st.text_area("Requirement", placeholder="A payment transfer must ...")
    if st.button("Run requirement-to-test workflow", disabled=len(text.strip()) < 10):
        try:
            st.session_state["active_run"] = api_post("/api/v1/workflows", {"requirement": text})
        except httpx.HTTPError as exc:
            st.error(str(exc))
elif selected == "Knowledge Base":
    query = st.text_input("Search indexed synthetic knowledge")
    if query:
        try:
            st.json(api_get("/api/v1/knowledge/search", q=query))
        except httpx.HTTPError as exc:
            st.error(str(exc))
    upload = st.file_uploader("Upload UTF-8 TXT, Markdown, or JSON knowledge", type=["txt", "md", "json"])
    if upload is not None and st.button("Ingest and rebuild index"):
        try:
            result = api_post("/api/v1/knowledge/documents", files={"file": (upload.name, upload.getvalue())})
            st.success(
                f"Indexed {result['chunks_created']} chunks using {result['index']['method']} retrieval."
            )
            st.json(result)
        except httpx.HTTPError as exc:
            st.error(str(exc))
    st.caption(
        "Uploaded documents are bounded to 1 MB, stored in SQLite, "
        "and trigger persistent index metadata rebuild."
    )
elif selected == "AI Agent Workflow":
    active = st.session_state.get("active_run", {"status": "No workflow run in this session"})
    st.json(active)
    if active.get("run_id"):
        try:
            st.subheader("Seven-agent trace")
            st.dataframe(
                api_get(f"/api/v1/workflows/{active['run_id']}/events"), width="stretch", hide_index=True
            )
        except httpx.HTTPError as exc:
            st.warning(str(exc))
elif selected == "Test Case Studio":
    result = st.session_state.get("active_run")
    if result:
        st.dataframe(result.get("scenarios", []), use_container_width=True)
        st.json(result.get("traceability", {}))
        st.download_button(
            "Download structured specification",
            json.dumps(result.get("artifact", {}), indent=2),
            "test-spec.json",
        )
    else:
        st.info("Start a workflow in Requirement Studio to view tests.")
elif selected == "Human Approval Center":
    result = st.session_state.get("active_run")
    if result:
        reviewer = st.text_input("Reviewer identity")
        decision = st.selectbox("Decision", ["approve", "reject"])
        if st.button("Submit review", disabled=not reviewer.strip()):
            try:
                approval = api_post(
                    "/api/v1/approvals",
                    {"artifact": result["artifact"], "reviewer": reviewer, "decision": decision},
                    headers={"X-Reviewer-ID": reviewer},
                )
                st.json(approval)
                if decision == "approve" and st.button("Consume approval (execution remains disabled)"):
                    st.json(
                        api_post(
                            f"/api/v1/approvals/{approval['approval_id']}/consume",
                            {"artifact": result["artifact"]},
                            headers={"X-Reviewer-ID": reviewer},
                        )
                    )
            except httpx.HTTPError as exc:
                st.error(str(exc))
    else:
        st.info("Generate an artifact before reviewing it.")
elif selected == "Execution Center":
    st.error("Disabled: isolated execution has not been verified.")
elif selected == "Defect Intelligence":
    active = st.session_state.get("active_run")
    st.info("Generated execution is fail-closed until an isolated runner is verified.")
    st.json(active.get("defects", []) if active else [])
elif selected == "AI Evaluation and Observability":
    try:
        if st.button("Run deterministic benchmark"):
            st.json(api_post("/api/v1/evaluations/benchmark"))
        st.json({"evaluations": api_get("/api/v1/evaluations"), "audit": api_get("/api/v1/audit")})
    except httpx.HTTPError as exc:
        st.error(str(exc))
elif selected == "Reports and Settings":
    run_id = st.text_input("Run ID")
    if run_id:
        try:
            report = api_get(f"/api/v1/reports/{run_id}")
            st.json(report)
            st.download_button("Download report JSON", json.dumps(report, indent=2), f"report-{run_id}.json")
        except httpx.HTTPError as exc:
            st.error(f"Report unavailable: {exc}")
    if info:
        st.json(info)
