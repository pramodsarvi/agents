import json
import ast
import re
from datetime import datetime
from typing import Any, Dict, List, Optional

import httpx
import pandas as pd
import streamlit as st

API_URL = "http://localhost:8000"


def auth_headers() -> Dict[str, str]:
    token = st.session_state.get("access_token")
    return {"Authorization": f"Bearer {token}"} if token else {}


def api_request(method: str, path: str, json_body: Optional[Dict[str, Any]] = None, timeout: float = 30.0) -> Any:
    response = httpx.request(
        method,
        f"{API_URL}{path}",
        json=json_body,
        headers=auth_headers(),
        timeout=timeout,
    )
    response.raise_for_status()
    return response.json()


def ensure_state() -> None:
    defaults = {
        "access_token": None,
        "current_user": None,
        "sessions": [],
        "active_session_id": None,
        "messages": [],
        "pending_prompt": None,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value


def load_session_history(session_id: str) -> None:
    history = api_request("GET", f"/api/session/{session_id}/history")
    st.session_state.messages = [
        {"role": "user" if turn["role"] == "user" else "assistant", "content": turn["content"]}
        for turn in history["turns"]
    ]


def format_session_label(session: Dict[str, Any]) -> str:
    updated_at = datetime.fromtimestamp(session["updated_at"]).strftime("%b %d, %I:%M %p")
    return f"{session['title']}  •  {updated_at}"


def refresh_sessions(select_latest: bool = False) -> None:
    sessions = api_request("GET", "/api/sessions")
    st.session_state.sessions = sessions
    if not sessions:
        st.session_state.active_session_id = None
        st.session_state.messages = []
        return

    if select_latest or st.session_state.active_session_id not in {item["session_id"] for item in sessions}:
        st.session_state.active_session_id = sessions[0]["session_id"]
        load_session_history(st.session_state.active_session_id)


def create_session(select_new: bool = True) -> None:
    session = api_request("POST", "/api/sessions")
    refresh_sessions(select_latest=False)
    if select_new:
        st.session_state.active_session_id = session["session_id"]
        st.session_state.messages = []


def login_or_register(mode: str, username: str, password: str) -> None:
    username = username.strip()
    if len(username) < 3:
        raise ValueError("Username must be at least 3 characters long.")
    if len(password) < 8:
        raise ValueError("Password must be at least 8 characters long.")

    data = api_request("POST", f"/api/auth/{mode}", {"username": username, "password": password})
    st.session_state.access_token = data["access_token"]
    st.session_state.current_user = data["user"]
    refresh_sessions(select_latest=True)
    if not st.session_state.sessions:
        create_session(select_new=True)


def logout() -> None:
    st.session_state.access_token = None
    st.session_state.current_user = None
    st.session_state.sessions = []
    st.session_state.active_session_id = None
    st.session_state.messages = []


def render_sidebar() -> Dict[str, bool]:
    with st.sidebar:
        st.header("PostgreSQL Chat")
        st.caption("Interactive client over authenticated REST + SSE.")

        include_analysis = st.toggle("Include Analysis", value=False)
        include_visualization = st.toggle("Include Visualization", value=False)
        st.divider()

        try:
            if httpx.get(f"{API_URL}/health", timeout=2.0).status_code == 200:
                st.success("API online")
            else:
                st.error("API unhealthy")
        except Exception:
            st.error("API unavailable")

        st.divider()

        if not st.session_state.access_token:
            st.subheader("Account")
            username = st.text_input("Username")
            password = st.text_input("Password", type="password")
            st.caption("Use one account to keep chats available across logins and devices.")
            login_clicked = st.button("Login", use_container_width=True)
            register_clicked = st.button("Register", use_container_width=True)
            if login_clicked:
                try:
                    login_or_register("login", username, password)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
                except httpx.HTTPStatusError as exc:
                    try:
                        detail = exc.response.json().get("detail", exc.response.text)
                    except Exception:
                        detail = exc.response.text
                    st.error(f"Login failed: {detail}")
            if register_clicked:
                try:
                    login_or_register("register", username, password)
                    st.rerun()
                except ValueError as exc:
                    st.error(str(exc))
                except httpx.HTTPStatusError as exc:
                    try:
                        detail = exc.response.json().get("detail", exc.response.text)
                    except Exception:
                        detail = exc.response.text
                    st.error(f"Registration failed: {detail}")
        else:
            st.subheader(f"Signed in as `{st.session_state.current_user['username']}`")
            if st.button("Logout", use_container_width=True):
                logout()
                st.rerun()

            st.divider()
            st.subheader("Chats")
            if st.button("New Chat", use_container_width=True):
                create_session(select_new=True)
                st.rerun()

            sessions = st.session_state.sessions
            if sessions:
                selected_session_id = st.radio(
                    "Select chat",
                    options=[item["session_id"] for item in sessions],
                    index=next(
                        (idx for idx, item in enumerate(sessions) if item["session_id"] == st.session_state.active_session_id),
                        0,
                    ),
                    format_func=lambda value: format_session_label(next(item for item in sessions if item["session_id"] == value)),
                    label_visibility="collapsed",
                )
                if selected_session_id != st.session_state.active_session_id:
                    st.session_state.active_session_id = selected_session_id
                    load_session_history(selected_session_id)
                    st.rerun()
            else:
                st.caption("No chat sessions yet.")

        return {
            "include_analysis": include_analysis,
            "include_visualization": include_visualization,
        }


def render_empty_state() -> None:
    st.markdown("### Ask questions in plain English")
    st.caption("The assistant inspects your PostgreSQL schema, generates SQL, validates it, and streams progress back live.")

    cols = st.columns(3)
    suggestions = [
        "Show me the first 10 rows from customers",
        "How many orders were created this month?",
        "List the top 5 products by revenue",
    ]
    for idx, suggestion in enumerate(suggestions):
        with cols[idx]:
            if st.button(suggestion, use_container_width=True):
                st.session_state.pending_prompt = suggestion
                st.rerun()


def render_messages() -> None:
    for message in st.session_state.messages:
        with st.chat_message(message["role"]):
            if message["role"] == "assistant":
                render_assistant_message(message["content"], message.get("chart_json", ""))
            else:
                st.markdown(message["content"])


def extract_result_rows(text: str) -> List[Dict[str, Any]]:
    rows: List[Dict[str, Any]] = []

    single_match = re.search(r"^Result:\s*(\{.*\})$", text.strip(), flags=re.DOTALL)
    if single_match:
        try:
            parsed = ast.literal_eval(single_match.group(1))
            if isinstance(parsed, dict):
                return [parsed]
        except Exception:
            return []

    for match in re.finditer(r"Row\s+\d+:\s*(\{.*?\})(?=\nRow\s+\d+:|\n\.\.\.|$)", text, flags=re.DOTALL):
        try:
            parsed = ast.literal_eval(match.group(1))
            if isinstance(parsed, dict):
                rows.append(parsed)
        except Exception:
            continue

    return rows


def strip_raw_rows(text: str) -> str:
    text = re.sub(r"^Result:\s*\{.*\}\s*$", "", text.strip(), flags=re.DOTALL)
    text = re.sub(r"Found\s+\d+\s+results:\n?", "", text, flags=re.IGNORECASE)
    text = re.sub(r"Row\s+\d+:\s*\{.*?\}(?=\nRow\s+\d+:|\n\.\.\.|$)", "", text, flags=re.DOTALL)
    text = re.sub(r"\n\.\.\.\s+and\s+\d+\s+more\s+rows", "", text, flags=re.IGNORECASE)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    return text


def render_assistant_message(content: str, chart_json: str = "") -> None:
    rows = extract_result_rows(content)
    narrative = strip_raw_rows(content) if rows else content

    if narrative:
        st.markdown(narrative)

    if rows:
        df = pd.DataFrame(rows)
        if not df.empty:
            st.dataframe(df, use_container_width=True)

    if chart_json:
        try:
            import plotly.io as pio
            fig = pio.from_json(chart_json)
            st.plotly_chart(fig, use_container_width=True)
        except Exception:
            pass


def render_pipeline(stages_status: Dict[str, str]) -> None:
    cols = st.columns(len(stages_status))
    for idx, (name, status) in enumerate(stages_status.items()):
        with cols[idx]:
            if status == "waiting":
                st.caption(f"⚪ {name}")
                st.progress(0)
            elif status == "in_progress":
                st.caption(f"🔄 {name}")
                st.progress(50)
            elif status == "complete":
                st.caption(f"✅ {name}")
                st.progress(100)


def stream_query(prompt: str, include_analysis: bool, include_visualization: bool) -> None:
    with st.chat_message("assistant"):
        stage_text = st.empty()
        message_placeholder = st.container()
        pipeline_container = st.empty()

        stages = {
            "Understanding": "waiting",
            "Schema Mapping": "waiting",
            "SQL Generation": "waiting",
            "Validation": "waiting",
            "Execution": "waiting",
        }
        if include_analysis:
            stages["Analysis"] = "waiting"
        if include_visualization:
            stages["Visualization"] = "waiting"
        stages["Response"] = "waiting"

        with pipeline_container:
            render_pipeline(stages)
        with message_placeholder:
            st.markdown("_Working on it..._")

        full_response = ""
        chart_json = ""
        with httpx.stream(
            "POST",
            f"{API_URL}/api/query/stream",
            json={
                "question": prompt,
                "include_analysis": include_analysis,
                "include_visualization": include_visualization,
                "session_id": st.session_state.active_session_id,
            },
            headers=auth_headers(),
            timeout=120.0,
        ) as response:
            response.raise_for_status()
            for line in response.iter_lines():
                if not line or not line.startswith("data: "):
                    continue
                event = json.loads(line[6:])
                if event.get("stage") == "final":
                    full_response = event.get("answer", "")
                    chart_json = event.get("chart_json", "")
                    stage_text.empty()
                    message_placeholder.empty()
                    with message_placeholder:
                        render_assistant_message(full_response, chart_json)
                    for key in stages:
                        stages[key] = "complete"
                    with pipeline_container:
                        render_pipeline(stages)
                elif event.get("stage") == "error":
                    stage_text.empty()
                    message_placeholder.empty()
                    with message_placeholder:
                        st.error(event.get("message", "Unknown error"))
                    break
                elif isinstance(event.get("stage"), int):
                    stage_name = event.get("name")
                    if stage_name in stages:
                        stages[stage_name] = event.get("status")
                        status = event.get("status", "in_progress").replace("_", " ")
                        stage_text.caption(f"{stage_name} • {status}")
                        with pipeline_container:
                            render_pipeline(stages)

        if full_response:
            st.session_state.messages.append({"role": "assistant", "content": full_response, "chart_json": chart_json})


st.set_page_config(
    page_title="PostgreSQL Chat",
    page_icon="🗄️",
    layout="wide",
    initial_sidebar_state="expanded",
)

ensure_state()

st.title("PostgreSQL NL-to-SQL")
st.caption("Conversational querying for PostgreSQL with live execution stages")

settings = render_sidebar()

if st.session_state.access_token and not st.session_state.sessions:
    create_session(select_new=True)
    refresh_sessions(select_latest=True)

if st.session_state.active_session_id and st.session_state.sessions:
    active_session = next(
        (item for item in st.session_state.sessions if item["session_id"] == st.session_state.active_session_id),
        None,
    )
    if active_session:
        st.markdown(f"#### {active_session['title']}")
        st.caption(f"Session updated {datetime.fromtimestamp(active_session['updated_at']).strftime('%b %d, %I:%M %p')}")

if not st.session_state.messages and st.session_state.access_token and st.session_state.active_session_id:
    render_empty_state()
else:
    render_messages()

prompt = st.session_state.pending_prompt
if prompt:
    st.session_state.pending_prompt = None

if not st.session_state.access_token:
    st.info("Login or register to create persistent chats.")
elif not st.session_state.active_session_id:
    st.info("Create a new chat to begin.")
elif not prompt:
    prompt = st.chat_input("Ask a question about your PostgreSQL data")

if st.session_state.access_token and st.session_state.active_session_id and prompt:
    st.session_state.messages.append({"role": "user", "content": prompt})
    with st.chat_message("user"):
        st.markdown(prompt)

    try:
        stream_query(prompt, settings["include_analysis"], settings["include_visualization"])
        refresh_sessions(select_latest=False)
    except httpx.HTTPStatusError as exc:
        st.error(f"API error: {exc.response.text}")
    except httpx.ConnectError:
        st.error("Could not connect to the API server.")
    except Exception as exc:
        st.error(f"Unexpected error: {exc}")
