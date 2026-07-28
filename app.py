import streamlit as st
import requests

# ============ CONFIG — EDIT THESE TO MATCH YOUR SETUP ============
FASTAPI_BASE_URL = "http://localhost:5000/api/v1"   # or "http://localhost/api/v1" if going through nginx
GRAFANA_URL = "http://localhost:3000"

DASHBOARDS = {
    "FastAPI Observability": f"{GRAFANA_URL}/d/fea3x93t76328c/fastapi-observability-2",
    "Node Exporter (Host)": f"{GRAFANA_URL}/d/rYdddlPWk/node-exporter-full",
    "PostgreSQL": f"{GRAFANA_URL}/d/wGgaPlciz/postgresql-exporter-quickstart-and-dashboard",
    "Qdrant": f"{GRAFANA_URL}/d/qdrant_prom_only_divakar/qdrant-dashboard-prometheus-metrics-only",
}
# ===================================================================

st.set_page_config(page_title="Agentic RAG Control Panel", layout="wide", initial_sidebar_state="expanded")

if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = True  # dark is default


def section_header(title):
    """Subheader with a small yellow accent rule underneath — used sparingly for visual rhythm."""
    st.markdown(f"### {title}")
    st.markdown('<hr class="yellow-rule">', unsafe_allow_html=True)


def render_result(data, level=0):
    """Render API responses as clean readable text — no curly braces, no quote marks."""
    indent = "&nbsp;&nbsp;&nbsp;&nbsp;" * level
    if isinstance(data, dict):
        for k, v in data.items():
            label = str(k).replace("_", " ").title()
            if isinstance(v, (dict, list)) and v:
                st.markdown(f"{indent}**{label}**", unsafe_allow_html=True)
                render_result(v, level + 1)
            elif isinstance(v, list) and not v:
                st.markdown(f"{indent}**{label}:** _none_", unsafe_allow_html=True)
            else:
                st.markdown(f"{indent}**{label}:** {v}", unsafe_allow_html=True)
    elif isinstance(data, list):
        for item in data:
            if isinstance(item, (dict, list)):
                render_result(item, level + 1)
            else:
                st.markdown(f"{indent}• {item}", unsafe_allow_html=True)
    else:
        st.markdown(f"{indent}{data}", unsafe_allow_html=True)


def get_uploaded_file_names(pid):
    """Fetch the real stored filenames so users don't have to copy-paste them."""
    try:
        r = requests.get(f"{FASTAPI_BASE_URL}/data/get_uploaded_files/{pid}", timeout=15)
        if r.status_code == 200:
            return r.json().get("file_names", [])
    except requests.exceptions.ConnectionError:
        pass
    return []


# ---------------- THEME ----------------
if st.session_state.dark_mode:
    bg = "#1E2229"
    surface = "#262B33"
    surface_2 = "#2E343D"
    text = "#E8EAED"
    muted = "#9AA1AC"
    border = "rgba(255,255,255,0.08)"
else:
    bg = "#F4F5F7"
    surface = "#FFFFFF"
    surface_2 = "#ECEEF1"
    text = "#1E2229"
    muted = "#6B7280"
    border = "rgba(20,33,61,0.08)"

navy = "#14213D"
navy_soft = "#22345C"
yellow = "#FFE28A"
yellow_deep = "#F5C542"

st.markdown(f"""
<link href="https://fonts.googleapis.com/css2?family=Manrope:wght@500;700;800&family=Inter:wght@400;500;600&display=swap" rel="stylesheet">
<style>
    /* Kill Streamlit's default black toolbar/header + footer + menu — this was the stray frame */
    header[data-testid="stHeader"] {{
        background-color: {bg} !important;
        height: 0;
        min-height: 0;
    }}
    header[data-testid="stHeader"] * {{
        display: none;
    }}
    #MainMenu {{ visibility: hidden; }}
    footer {{ visibility: hidden; height: 0; }}
    div[data-testid="stDecoration"] {{ display: none; }}
    div[data-testid="stStatusWidget"] {{ display: none; }}

    /* Apply background to every layer Streamlit actually renders, not just .stApp */
    html, body,
    .stApp,
    div[data-testid="stAppViewContainer"],
    div[data-testid="stMain"],
    section.main,
    div[data-testid="stMainBlockContainer"] {{
        background-color: {bg} !important;
        color: {text};
        font-family: 'Inter', sans-serif;
    }}

    html, body {{
        min-height: 100vh;
    }}

    h1, h2, h3, h4 {{
        font-family: 'Manrope', sans-serif;
        color: {text} !important;
        font-weight: 800;
    }}

    p, span, label, div {{
        color: {text};
    }}

    .block-container {{
        padding-top: 1rem !important;
        padding-bottom: 2rem;
        max-width: 1100px;
    }}

    /* Small yellow accent utility — used sparingly on subheaders */
    .yellow-accent {{
        color: {yellow_deep} !important;
        font-weight: 700;
    }}
    hr.yellow-rule {{
        border: none;
        height: 2px;
        width: 48px;
        background-color: {yellow_deep};
        margin: 0.25rem 0 1rem 0;
    }}

    /* ---------------- Sidebar: navy, stays consistent across modes ---------------- */
    section[data-testid="stSidebar"] {{
        background: linear-gradient(180deg, {navy} 0%, {navy_soft} 100%) !important;
        min-width: 300px !important;
        width: 300px !important;
        border-right: 3px solid {yellow_deep};
    }}
    section[data-testid="stSidebar"] * {{
        color: #F4F6FB !important;
    }}
    section[data-testid="stSidebar"] h1,
    section[data-testid="stSidebar"] h2,
    section[data-testid="stSidebar"] h3 {{
        color: {yellow_deep} !important;
        text-shadow: 0 0 1px rgba(0,0,0,0.2);
    }}

    section[data-testid="stSidebar"] div[role="radiogroup"] {{
        gap: 6px;
        display: flex;
        flex-direction: column;
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] label {{
        background-color: rgba(255,255,255,0.06);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 999px;
        padding: 10px 18px;
        margin-bottom: 2px;
        display: flex;
        align-items: center;
        width: 100%;
        transition: all 0.18s ease;
        font-weight: 500;
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {{
        background-color: rgba(255, 226, 138, 0.14);
        border-color: {yellow};
        transform: translateX(2px);
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {{
        background-color: {yellow} !important;
        border-color: {yellow} !important;
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) * {{
        color: {navy} !important;
        fill: {navy} !important;
        font-weight: 700 !important;
    }}
    section[data-testid="stSidebar"] hr {{
        border-color: rgba(255,255,255,0.15);
    }}

    /* ---------------- Buttons ---------------- */
    .stButton > button {{
        background-color: {yellow};
        color: {navy};
        border: none;
        font-weight: 700;
        border-radius: 10px;
        padding: 0.5rem 1.2rem;
        transition: all 0.15s ease;
    }}
    /* Force navy on every descendant — Streamlit wraps button labels in inner <p>/<div> tags
       that otherwise inherit the page's default text color and end up unreadable on yellow */
    .stButton > button *,
    .stButton > button p,
    .stButton > button div,
    .stButton > button span,
    .stButton > button svg {{
        color: {navy} !important;
        fill: {navy} !important;
    }}
    .stButton > button:hover {{
        background-color: {yellow_deep};
        color: {navy};
        transform: translateY(-1px);
        box-shadow: 0 4px 10px rgba(0,0,0,0.2);
    }}
    .stButton > button[kind="primary"] {{
        background-color: {navy};
        color: white;
    }}
    .stButton > button[kind="primary"] *,
    .stButton > button[kind="primary"] p,
    .stButton > button[kind="primary"] div,
    .stButton > button[kind="primary"] span,
    .stButton > button[kind="primary"] svg {{
        color: white !important;
        fill: white !important;
    }}
    .stButton > button[kind="primary"]:hover {{
        background-color: {navy_soft};
        color: white;
    }}

    /* ---------------- Surfaces / cards ---------------- */
    div[data-testid="stVerticalBlockBorderWrapper"] {{
        background-color: {surface};
        border-radius: 14px;
        border: 1px solid {border};
    }}

    /* ---------------- Chat: centered, ChatGPT-style bubbles ---------------- */
    .chat-wrap {{
        max-width: 760px;
        margin: 0 auto;
    }}
    div[data-testid="stChatMessage"] {{
        background-color: {surface};
        border: 1px solid {border};
        border-radius: 16px;
        padding: 4px 8px;
        margin-bottom: 4px;
    }}

    /* Container matches the page background — only the input pill itself is navy */
    div[data-testid="stBottomBlockContainer"],
    div[data-testid="stBottom"] {{
        background-color: {bg} !important;
        border-top: 1px solid {border};
    }}
    div[data-testid="stChatInput"] {{
        max-width: 760px;
        margin: 0.6rem auto 0.6rem auto;
    }}
    div[data-testid="stChatInput"] textarea {{
        background-color: {navy_soft} !important;
        border-radius: 24px !important;
        border: 1px solid rgba(255,255,255,0.12) !important;
        color: #F4F6FB !important;
        padding: 0.75rem 1.1rem !important;
    }}
    div[data-testid="stChatInput"] textarea::placeholder {{
        color: rgba(244,246,251,0.55) !important;
    }}
    div[data-testid="stChatInput"] textarea:focus {{
        border-color: {yellow_deep} !important;
        box-shadow: 0 0 0 1px {yellow_deep} !important;
        outline: none !important;
    }}
    /* Send button inside chat input */
    div[data-testid="stChatInput"] button {{
        background-color: {yellow} !important;
        border-radius: 50% !important;
    }}
    div[data-testid="stChatInput"] button svg {{
        fill: {navy} !important;
        color: {navy} !important;
    }}

    /* ---------------- Result panels (replaces raw st.json look) ---------------- */
    .result-panel {{
        background-color: {surface_2};
        border: 1px solid {border};
        border-radius: 12px;
        padding: 1rem 1.25rem;
        margin-top: 0.5rem;
    }}

    div[data-testid="stAlert"] {{
        border-radius: 10px;
    }}

    hr {{
        border-color: {border};
    }}

    div[data-baseweb="select"] > div, input, textarea {{
        border-radius: 8px !important;
        background-color: {surface} !important;
        color: {text} !important;
        border: 1px solid {border} !important;
    }}

    /* File uploader box */
    section[data-testid="stFileUploaderDropzone"] {{
        background-color: {surface};
        border: 1px dashed {border};
        border-radius: 12px;
    }}
</style>
""", unsafe_allow_html=True)


# ---------------- SIDEBAR NAVIGATION ----------------
with st.sidebar:
    st.markdown("## 🤖 RAG Panel")
    page = st.radio(
        "Go to",
        ["💬 Chat", "📤 Upload & Process", "🗂️ Index", "📁 Files", "📊 Metrics"],
        label_visibility="collapsed",
    )

    st.markdown("---")
    project_id = st.number_input("Project ID", min_value=1, value=1, step=1)
    st.caption(f"All requests target project **{project_id}**")

    st.markdown("---")
    dark_toggle = st.toggle("🌙 Dark mode", value=st.session_state.dark_mode)
    if dark_toggle != st.session_state.dark_mode:
        st.session_state.dark_mode = dark_toggle
        st.rerun()

    st.markdown("---")

if page != "💬 Chat":
    st.title("🤖 Agentic RAG Control Panel")
else:
    st.markdown(
        f"<h4 style='text-align:center; margin-top:0.5rem; margin-bottom:1.5rem;'>"
        f"💬 Chat with your documents</h4>",
        unsafe_allow_html=True,
    )


# =================================================================
# PAGE: CHAT  ->  POST /nlp/index/answer/{project_id}
# =================================================================
if page == "💬 Chat":
    if "messages" not in st.session_state:
        st.session_state.messages = []

    with st.sidebar:
        st.markdown("### Chat Settings")
        limit = st.slider("Result limit", 1, 10, 3)
        threshold = st.slider("Relevance threshold", 0.0, 1.0, 0.1, 0.05)
        cache_do_reset = st.checkbox("Reset cache", value=False)
        context_aware = st.checkbox("Context-aware answer", value=False)
        clear_history_flag = st.checkbox("Clear chat history", value=False)

        if st.button("🗑️ Clear conversation (UI only)"):
            st.session_state.messages = []
            st.rerun()

    st.markdown('<div class="chat-wrap">', unsafe_allow_html=True)

    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    st.markdown('</div>', unsafe_allow_html=True)

    user_input = st.chat_input("Ask something about your documents...")

    if user_input:
        st.session_state.messages.append({"role": "user", "content": user_input})
        with st.chat_message("user"):
            st.markdown(user_input)

        payload = {
            "text": user_input,
            "limit": limit,
            "threshold": threshold,
            "cache_do_reset": int(cache_do_reset),
            "context_aware_answer": int(context_aware),
            "clear_chat_history": int(clear_history_flag),
        }

        with st.chat_message("assistant"):
            with st.spinner("Thinking..."):
                try:
                    r = requests.post(
                        f"{FASTAPI_BASE_URL}/nlp/index/answer/{project_id}",
                        json=payload, timeout=60,
                    )
                    if r.status_code == 200:
                        data = r.json()
                        answer = data.get("answer") or data.get("data") or str(data)
                        st.markdown(answer)
                        st.session_state.messages.append({"role": "assistant", "content": answer})
                    else:
                        err = f"⚠️ Error {r.status_code}: {r.text}"
                        st.error(err)
                        st.session_state.messages.append({"role": "assistant", "content": err})
                except requests.exceptions.ConnectionError:
                    st.error("⚠️ Can't reach FastAPI. Is `docker compose up` running?")
                except requests.exceptions.Timeout:
                    st.error("⚠️ Request timed out.")


# =================================================================
# PAGE: UPLOAD & PROCESS
# =================================================================
elif page == "📤 Upload & Process":
    section_header("📤 Upload a document")
    uploaded_file = st.file_uploader("Choose a file", type=None)

    if uploaded_file is not None:
        if st.button("Upload"):
            with st.spinner("Uploading..."):
                if uploaded_file.name.lower().endswith(".pdf"):
                    content_type = "application/pdf"
                else:
                    content_type = "text/plain"
                files = {"files": (uploaded_file.name, uploaded_file.getvalue(), content_type)}
                try:
                    r = requests.post(
                        f"{FASTAPI_BASE_URL}/data/upload/{project_id}",
                        files=files, timeout=60,
                    )
                    if r.status_code == 200:
                        st.success("Upload successful")
                        with st.container(border=True):
                            render_result(r.json())
                    else:
                        st.error(f"Error {r.status_code}: {r.text}")
                except requests.exceptions.ConnectionError:
                    st.error("Can't reach FastAPI.")

    st.divider()

    st.subheader("⚙️ Process document")

    available_files = get_uploaded_file_names(project_id)
    if not available_files:
        st.info("No uploaded files found yet — upload one above, or click refresh below.")
    if st.button("🔄 Refresh file list", key="refresh_for_process"):
        st.rerun()

    col1, col2 = st.columns(2)
    with col1:
        if available_files:
            file_id = st.selectbox("File to process", available_files)
        else:
            file_id = st.text_input("File ID (stored filename)")
        chunk_size = st.number_input("Chunk size", min_value=50, value=300, step=50)
    with col2:
        overlap_size = st.number_input("Overlap size", min_value=0, value=20, step=5)
        delete_old_chunks = st.checkbox("Delete old chunks", value=True)

    if st.button("Process"):
        payload = {
            "file_id": file_id,
            "chunk_size": chunk_size,
            "overlap_size": overlap_size,
            "delete_old_chunks": int(delete_old_chunks),
        }
        with st.spinner("Processing..."):
            try:
                r = requests.post(
                    f"{FASTAPI_BASE_URL}/data/process/{project_id}",
                    json=payload, timeout=120,
                )
                if r.status_code == 200:
                    st.success("Processed")
                    with st.container(border=True):
                        render_result(r.json())
                else:
                    st.error(f"Error {r.status_code}: {r.text}")
            except requests.exceptions.ConnectionError:
                st.error("Can't reach FastAPI.")


# =================================================================
# PAGE: INDEX
# =================================================================
elif page == "🗂️ Index":
    section_header("🚀 Push to vector index")
    do_reset = st.checkbox("Reset index before pushing", value=False)
    if st.button("Push"):
        with st.spinner("Indexing..."):
            try:
                r = requests.post(
                    f"{FASTAPI_BASE_URL}/nlp/index/push/{project_id}",
                    json={"do_reset": int(do_reset)}, timeout=120,
                )
                if r.status_code == 200:
                    st.success("Pushed")
                    with st.container(border=True):
                        render_result(r.json())
                else:
                    st.error(f"Error {r.status_code}: {r.text}")
            except requests.exceptions.ConnectionError:
                st.error("Can't reach FastAPI.")

    st.divider()

    st.subheader("ℹ️ Index info")
    if st.button("Get index info"):
        with st.spinner("Fetching..."):
            try:
                r = requests.get(f"{FASTAPI_BASE_URL}/nlp/index/info/{project_id}", timeout=30)
                if r.status_code == 200:
                    with st.container(border=True):
                        render_result(r.json())
                else:
                    st.error(f"Error {r.status_code}: {r.text}")
            except requests.exceptions.ConnectionError:
                st.error("Can't reach FastAPI.")

    st.divider()

    st.subheader("🔍 Search index")
    search_text = st.text_input("Search query")
    search_limit = st.slider("Limit", 1, 10, 3, key="search_limit")
    search_threshold = st.slider("Threshold", 0.0, 1.0, 0.1, 0.05, key="search_threshold")

    if st.button("Search"):
        with st.spinner("Searching..."):
            try:
                r = requests.post(
                    f"{FASTAPI_BASE_URL}/nlp/index/search/{project_id}",
                    json={"text": search_text, "limit": search_limit, "threshold": search_threshold},
                    timeout=30,
                )
                if r.status_code == 200:
                    with st.container(border=True):
                        render_result(r.json())
                else:
                    st.error(f"Error {r.status_code}: {r.text}")
            except requests.exceptions.ConnectionError:
                st.error("Can't reach FastAPI.")


# =================================================================
# PAGE: FILES
# =================================================================
elif page == "📁 Files":
    section_header("📁 Uploaded files")
    if st.button("Refresh file list"):
        with st.spinner("Fetching..."):
            try:
                r = requests.get(f"{FASTAPI_BASE_URL}/data/get_uploaded_files/{project_id}", timeout=30)
                if r.status_code == 200:
                    with st.container(border=True):
                        render_result(r.json())
                else:
                    st.error(f"Error {r.status_code}: {r.text}")
            except requests.exceptions.ConnectionError:
                st.error("Can't reach FastAPI.")

    st.divider()

    st.subheader("🗑️ Delete document(s)")
    delete_options = get_uploaded_file_names(project_id)
    if delete_options:
        file_ids = st.multiselect("Select file(s) to delete", delete_options)
    else:
        st.info("No files found. Refresh above or upload a file first.")
        file_ids = []

    if st.button("Delete", type="primary"):
        if not file_ids:
            st.warning("Select at least one file first.")
        else:
            with st.spinner("Deleting..."):
                try:
                    r = requests.delete(
                        f"{FASTAPI_BASE_URL}/data/delete_document/{project_id}",
                        json={"file_ids": file_ids}, timeout=30,
                    )
                    if r.status_code == 200:
                        st.success("Deleted")
                        with st.container(border=True):
                            render_result(r.json())
                    else:
                        st.error(f"Error {r.status_code}: {r.text}")
                except requests.exceptions.ConnectionError:
                    st.error("Can't reach FastAPI.")


# =================================================================
# PAGE: METRICS
# =================================================================
elif page == "📊 Metrics":
    section_header("📊 Live System Metrics")
    st.caption("Requires GF_SECURITY_ALLOW_EMBEDDING=true and GF_AUTH_ANONYMOUS_ENABLED=true in docker/env/.env.grafana")

    dashboard_name = st.selectbox("Choose a dashboard", list(DASHBOARDS.keys()))
    base_url = DASHBOARDS[dashboard_name]

    col_a, col_b = st.columns([3, 1])
    with col_a:
        refresh = st.selectbox("Auto-refresh", ["5s", "10s", "30s", "1m", "off"], index=0)
    with col_b:
        grafana_theme = st.selectbox("Grafana theme", ["dark", "light"], index=0 if st.session_state.dark_mode else 1)

    params = f"?orgId=1&theme={grafana_theme}&kiosk"
    if refresh != "off":
        params += f"&refresh={refresh}"

    full_url = base_url + params
    st.components.v1.iframe(full_url, height=800, scrolling=True)
