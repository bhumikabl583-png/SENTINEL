
import json
import hashlib
from pathlib import Path
from datetime import datetime

import pandas as pd
import streamlit as st
import plotly.graph_objects as go


# =====================================================
# CONFIGURATION
# =====================================================

st.set_page_config(
    page_title="SENTINEL | Security Center",
    page_icon="🛡️",
    layout="wide",
    initial_sidebar_state="expanded"
)

BASE_DIR = Path(__file__).resolve().parent
AUDIT_FILE = BASE_DIR / "audit.jsonl"


# =====================================================
# SIMPLE DARK THEME
# =====================================================

st.markdown("""
<style>
:root {
  --bg:#080e1d; --bg2:#0d1730; --panel:#111d38; --panel2:#152342;
  --line:#26385f; --text:#edf3ff; --muted:#9aacca;
  --blue:#4d8dff; --cyan:#2bd4df; --violet:#a78bfa; --teal:#35d6b0;
}
.stApp {
  background:
    radial-gradient(ellipse at 12% 0%, rgba(55,102,210,.22), transparent 34%),
    radial-gradient(ellipse at 88% 10%, rgba(139,92,246,.18), transparent 31%),
    radial-gradient(ellipse at 50% 100%, rgba(25,190,190,.09), transparent 38%),
    linear-gradient(135deg,#080e1d 0%,#0b1429 48%,#101a35 100%);
  color:var(--text);
}
.block-container { max-width:1540px; padding-top:1.45rem; padding-bottom:2.4rem; }
section[data-testid="stSidebar"] {
  background:linear-gradient(180deg,#080f21 0%,#101d3b 58%,#172b50 100%);
  border-right:1px solid #26385f;
}
section[data-testid="stSidebar"] * { color:#eaf1ff; }
section[data-testid="stSidebar"] [data-testid="stRadio"] label {
  border:1px solid transparent; border-radius:12px; padding:7px 10px;
}
section[data-testid="stSidebar"] [data-testid="stRadio"] label:hover {
  background:rgba(75,130,245,.15); border-color:rgba(100,150,255,.2);
}
h1,h2,h3,h4 { color:#f1f5ff !important; letter-spacing:-.025em; }
p,label,.stCaption,small { color:#a4b4d2; }
hr { border-color:#26385f; }
.topline {
  display:flex; justify-content:space-between; align-items:center;
  padding:14px 18px; margin-bottom:22px;
  border:1px solid rgba(104,145,220,.25); border-radius:18px;
  background:linear-gradient(110deg,rgba(20,37,72,.94),rgba(30,39,82,.88));
  box-shadow:0 10px 30px rgba(0,0,0,.22), inset 0 1px 0 rgba(255,255,255,.04);
}
.brand { color:#79a9ff; font-size:13px; font-weight:850; letter-spacing:2px; }
.live { color:#47dfbd; font-size:11px; font-weight:800; }
.metric {
  position:relative; overflow:hidden;
  background:linear-gradient(145deg,rgba(24,42,78,.98),rgba(16,29,57,.98));
  border:1px solid rgba(104,145,220,.25); border-radius:18px;
  padding:19px; min-height:124px;
  box-shadow:0 10px 28px rgba(0,0,0,.22), inset 0 1px 0 rgba(255,255,255,.035);
}
.metric:after {
  content:""; position:absolute; width:100px; height:100px; right:-32px; top:-38px;
  border:13px solid rgba(83,139,255,.13); border-radius:50%;
  box-shadow:0 0 28px rgba(70,120,255,.08);
}
.metric-label { color:#9fb2d5; font-size:11px; font-weight:800; letter-spacing:1.1px; }
.metric-value { color:#f3f7ff; font-size:31px; font-weight:850; margin-top:12px; }
.metric-foot { color:#4de0bd; font-size:11px; margin-top:5px; font-weight:700; }
.panel {
  background:linear-gradient(145deg,rgba(20,36,69,.97),rgba(14,27,53,.98));
  border:1px solid rgba(104,145,220,.23); border-radius:19px;
  padding:19px; margin-bottom:17px;
  box-shadow:0 10px 30px rgba(0,0,0,.20), inset 0 1px 0 rgba(255,255,255,.035);
}
.panel-heading { color:#eff4ff; font-size:15px; font-weight:800; margin-bottom:5px; }
.panel-sub { color:#91a5c9; font-size:11px; margin-bottom:15px; }
.kicker { color:#82aaff; font-size:11px; font-weight:850; letter-spacing:2px; margin-bottom:5px; }
.status-row { display:flex; justify-content:space-between; padding:12px 0; border-bottom:1px solid #26385f; }
div[data-testid="stDataFrame"], div[data-testid="stTable"] {
  border:1px solid #2a3c63; border-radius:14px; overflow:hidden;
  background:#111d38;
}
.stButton button, .stDownloadButton button {
  border-radius:11px; border:1px solid rgba(116,154,255,.28);
  background:linear-gradient(100deg,#326fe8,#7654dc);
  color:#fff; font-weight:750; box-shadow:0 6px 18px rgba(54,91,190,.25);
}
.stButton button:hover, .stDownloadButton button:hover {
  border:1px solid rgba(155,183,255,.55); color:#fff; filter:brightness(1.12);
}
div[data-baseweb="select"] > div, .stTextInput input, .stTextArea textarea {
  border-radius:11px; border:1px solid #30456f; background:#101d39; color:#eef4ff;
}
div[data-baseweb="popover"], div[role="listbox"] { background:#152342; }
div[data-testid="stAlert"] { border-radius:13px; }
div[data-testid="stPlotlyChart"] {
  border-radius:14px; background:rgba(12,24,48,.35);
  border:1px solid rgba(104,145,220,.14); padding:5px;
}
div[data-testid="stMetric"] {
  background:linear-gradient(145deg,rgba(24,42,78,.98),rgba(16,29,57,.98));
  border:1px solid rgba(104,145,220,.23); border-radius:16px; padding:12px;
}
[data-testid="stExpander"] { background:rgba(18,33,64,.82); border:1px solid #2a3d66; border-radius:13px; }
[data-testid="stTabs"] button { color:#aabbd8; }
[data-testid="stTabs"] button[aria-selected="true"] { color:#8bb3ff; border-bottom-color:#568cff; }
</style>
""", unsafe_allow_html=True)


# =====================================================
# LOAD AUDIT DATA
# =====================================================

def load_events():
    records = []

    if not AUDIT_FILE.exists():
        return records

    with open(AUDIT_FILE, "r", encoding="utf-8") as file:
        for line in file:
            if not line.strip():
                continue

            try:
                item = json.loads(line)
                event = item.get("event", item)

                event["event_hash"] = item.get("event_hash", "")
                event["previous_hash"] = item.get("previous_hash", "")

                records.append(event)

            except (json.JSONDecodeError, TypeError):
                continue

    return records


def verify_audit():
    if not AUDIT_FILE.exists():
        return False, "Audit file not found", 0

    previous_hash = "0" * 64
    count = 0

    try:
        with open(AUDIT_FILE, "r", encoding="utf-8") as file:

            for line_number, line in enumerate(file, 1):

                if not line.strip():
                    continue

                record = json.loads(line)

                if record.get("previous_hash") != previous_hash:
                    return False, f"Previous hash mismatch at line {line_number}", count

                supplied_hash = record.get("event_hash")

                hash_data = {
                    key: value
                    for key, value in record.items()
                    if key != "event_hash"
                }

                canonical = json.dumps(
                    hash_data,
                    sort_keys=True,
                    separators=(",", ":")
                )

                calculated = hashlib.sha256(
                    canonical.encode("utf-8")
                ).hexdigest()

                if calculated != supplied_hash:
                    return False, f"Hash mismatch at line {line_number}", count

                previous_hash = supplied_hash
                count += 1

        return True, "No tampering detected", count

    except Exception as error:
        return False, str(error), count


# =====================================================
# PREPARE DATA
# =====================================================

events = load_events()
df = pd.DataFrame(events)

if not df.empty:

    defaults = {
        "decision": "UNKNOWN",
        "agent": "Unknown",
        "tool": "Unknown",
        "resource": "Unknown",
        "action": "Unknown",
        "reason": "No reason recorded",
        "executed": False,
        "approved": False,
        "is_error": False,
        "flag": "",
        "run_id": "",
        "session_id": ""
    }

    for key, value in defaults.items():
        if key not in df.columns:
            df[key] = value

    df["decision"] = (
        df["decision"]
        .fillna("UNKNOWN")
        .astype(str)
        .str.upper()
    )

    df["agent"] = df["agent"].fillna("Unknown").astype(str)
    df["tool"] = df["tool"].fillna("Unknown").astype(str)


total = len(df)

if total:
    blocked = int((df["decision"] == "BLOCK").sum())
    allowed = int((df["decision"] == "ALLOW").sum())
    step_up = int((df["decision"] == "STEP_UP").sum())
    monitored = int((df["decision"] == "MONITOR").sum())

    errors = int(
        df["is_error"]
        .astype(str)
        .str.lower()
        .isin(["true", "1"])
        .sum()
    )
else:
    blocked = allowed = step_up = monitored = errors = 0


verified, audit_message, verified_count = verify_audit()


# =====================================================
# HELPER FUNCTIONS
# =====================================================

def heading(label, title, description):
    st.markdown(f"""
    <div class="kicker">{label}</div>
    <h2 style="margin-top:0;">{title}</h2>
    <p>{description}</p>
    """, unsafe_allow_html=True)


def metric(label, value, foot):
    st.markdown(f"""
    <div class="metric">
        <div class="metric-label">{label}</div>
        <div class="metric-value">{value}</div>
        <div class="metric-foot">{foot}</div>
    </div>
    """, unsafe_allow_html=True)


def panel_start(title, subtitle=""):
    st.markdown(f"""
    <div class="panel">
        <div class="panel-heading">{title}</div>
        <div class="panel-sub">{subtitle}</div>
    """, unsafe_allow_html=True)


def panel_end():
    st.markdown("</div>", unsafe_allow_html=True)


def event_table(data):

    if data.empty:
        st.info("No events available. Run your sandbox tests to generate activity.")
        return

    columns = [
        column for column in [
            "decision",
            "agent",
            "tool",
            "resource",
            "action",
            "reason",
            "executed",
            "is_error"
        ]
        if column in data.columns
    ]

    st.dataframe(
        data[columns].tail(100),
        use_container_width=True,
        hide_index=True
    )


def decision_chart(data):

    if data.empty:
        st.info("No decision data available.")
        return

    counts = data["decision"].value_counts().reindex(
        ["ALLOW", "BLOCK", "STEP_UP", "MONITOR"],
        fill_value=0
    )

    chart_data = counts.rename_axis("Decision").reset_index(name="Requests")
    donut_chart(counts, "Requests by decision")


def donut_chart(series, center_label="TOTAL"):
    """Render the supplied categorical counts as a premium donut chart."""
    if series is None or len(series) == 0:
        st.info("No chart data available.")
        return
    values = pd.to_numeric(series, errors="coerce").fillna(0)
    values = values[values > 0]
    if values.empty:
        st.info("No chart data available.")
        return
    palette = ["#3978f6", "#8b5cf6", "#20b9c5", "#18b89a",
               "#f59e0b", "#ef6484", "#64748b", "#36a3e6"]
    fig = go.Figure(data=[go.Pie(
        labels=[str(x) for x in values.index],
        values=values.values,
        hole=0.68,
        sort=False,
        marker=dict(colors=palette[:len(values)], line=dict(color="#ffffff", width=3)),
        textinfo="percent",
        textposition="inside",
        hovertemplate="<b>%{label}</b><br>Count: %{value}<br>%{percent}<extra></extra>"
    )])
    fig.update_layout(
        height=285,
        margin=dict(l=8, r=8, t=8, b=8),
        showlegend=True,
        legend=dict(orientation="h", yanchor="bottom", y=-0.12,
                    xanchor="center", x=0.5, font=dict(size=10, color="#64738e")),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#34415e"),
        annotations=[dict(text=f"<b>{int(values.sum())}</b><br><span style='font-size:10px'>{center_label}</span>",
                          x=0.5, y=0.5, showarrow=False,
                          font=dict(size=20, color="#1a294a"))]
    )
    st.plotly_chart(fig, use_container_width=True, config={"displayModeBar": False})


def donut_from_column(data, column, limit=None, center_label="TOTAL"):
    if data.empty or column not in data.columns:
        st.info("No chart data available.")
        return
    counts = data[column].fillna("Unknown").value_counts()
    if limit:
        counts = counts.head(limit)
    donut_chart(counts, center_label)


# =====================================================
# LEFT NAVIGATION
# =====================================================

with st.sidebar:

    st.markdown("""
    <div style="padding:10px 4px 20px;">
        <div style="color:#00dfb0;font-size:13px;letter-spacing:3px;">
            ◈ SENTINEL
        </div>
        <div style="font-size:24px;font-weight:850;color:#effff9;">
            SECURITY
        </div>
        <div style="font-size:24px;font-weight:850;color:#effff9;">
            OPERATIONS
        </div>
        <div style="font-size:10px;color:#72948a;letter-spacing:2px;">
            ZERO TRUST CONTROL CENTER
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown('<div class="kicker">WORKSPACE</div>', unsafe_allow_html=True)

    page = st.radio(
        "Navigation",
        [
            "◈  Command Center",
            "◎  Threat Intelligence",
            "⌘  Agent Monitoring",
            "⌕  Threat Investigation",
            "⬡  Audit Integrity",
            "▤  Reports & Downloads"
        ],
        label_visibility="collapsed"
    )

    st.markdown("---")
    st.markdown('<div class="kicker">ENVIRONMENT</div>', unsafe_allow_html=True)

    st.markdown("""
    <div class="status-row">
        <span>Broker</span>
        <span class="pill green">ACTIVE</span>
    </div>
    <div class="status-row">
        <span>Audit logging</span>
        <span class="pill green">ENABLED</span>
    </div>
    <div class="status-row">
        <span>Zero Trust</span>
        <span class="pill green">ON</span>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)
    st.caption("SENTINEL SANDBOX v1.1")


# =====================================================
# TOP HEADER
# =====================================================

st.markdown(f"""
<div class="topline">
    <div class="brand">◈ SENTINEL / SECURITY OPERATIONS CENTER</div>
    <div class="live">
        ● DASHBOARD &nbsp; | &nbsp;
        {datetime.now().strftime("%d %b %Y · %H:%M:%S")}
    </div>
</div>
""", unsafe_allow_html=True)


# =====================================================
# 1. COMMAND CENTER
# =====================================================

if page == "◈  Command Center":

    heading(
        "OVERVIEW",
        "Command Center",
        "Monitor security activity and Zero Trust decisions across your AI agents."
    )

    st.markdown("### Security Overview")

    cols = st.columns(4)

    values = [
        ("TOTAL REQUESTS", total, "All recorded activities"),
        ("ALLOWED", allowed, "Permitted requests"),
        ("BLOCKED", blocked, "Blocked by security policy"),
        ("STEP-UP", step_up, "Approval required")
    ]

    for col, item in zip(cols, values):
        with col:
            metric(*item)

    st.markdown("<br>", unsafe_allow_html=True)

    left, right = st.columns([1.3, 1])

    with left:
        panel_start(
            "Security Decisions",
            "Number of requests allowed, blocked or requiring approval"
        )
        decision_chart(df)
        panel_end()

    with right:
        panel_start(
            "System Health",
            "Current security system status"
        )

        status_items = [
            (
                "Broker",
                "ACTIVE",
                "green"
            ),
            (
                "Audit file",
                "AVAILABLE" if AUDIT_FILE.exists() else "MISSING",
                "green" if AUDIT_FILE.exists() else "red"
            ),
            (
                "Audit integrity",
                "VERIFIED" if verified else "FAILED",
                "green" if verified else "red"
            ),
            (
                "Total security events",
                str(total),
                "blue"
            )
        ]

        for name, value, color in status_items:
            st.markdown(
                f"""
                <div class="status-row">
                    <span>{name}</span>
                    <span class="pill {color}">{value}</span>
                </div>
                """,
                unsafe_allow_html=True
            )

        panel_end()

    panel_start(
        "Recent Security Activity",
        "Latest events recorded by the broker"
    )

    if not df.empty:
        event_table(df.tail(10))
    else:
        st.info("No activity yet. Run your sandbox tests to generate events.")

    panel_end()


# =====================================================
# 2. THREAT INTELLIGENCE
# =====================================================

elif page == "◎  Threat Intelligence":

    heading(
        "THREAT ANALYTICS",
        "Threat Intelligence",
        "Understand security decisions and identify suspicious activity."
    )

    cols = st.columns(4)

    values = [
        ("BLOCKED", blocked, "Policy enforcement"),
        ("STEP-UP", step_up, "Approval actions"),
        ("MONITORED", monitored, "Observed requests"),
        ("ERRORS", errors, "Recorded errors")
    ]

    for col, item in zip(cols, values):
        with col:
            metric(*item)

    st.markdown("<br>", unsafe_allow_html=True)

    left, right = st.columns(2)

    with left:
        panel_start(
            "Security Decision Distribution",
            "Requests grouped by security decision"
        )
        decision_chart(df)
        panel_end()

    with right:
        panel_start(
            "Most Used Tools",
            "Tools requested by AI agents"
        )

        if not df.empty:
            tool_counts = df["tool"].value_counts().head(8)
            donut_chart(tool_counts, "TOOLS")
        else:
            st.info("No tool data available.")

        panel_end()

    left, right = st.columns(2)

    with left:
        panel_start(
            "Agent Activity",
            "Number of requests made by each agent"
        )

        if not df.empty:
            donut_chart(df["agent"].value_counts().head(8), "AGENTS")
        else:
            st.info("No agent data available.")

        panel_end()

    with right:
        panel_start(
            "Threat Summary",
            "Overview of blocked and suspicious requests"
        )

        st.markdown(f"""
        <div class="status-row">
            <span>Blocked requests</span>
            <span class="pill red">{blocked}</span>
        </div>
        <div class="status-row">
            <span>Approval required</span>
            <span class="pill yellow">{step_up}</span>
        </div>
        <div class="status-row">
            <span>Monitored requests</span>
            <span class="pill blue">{monitored}</span>
        </div>
        <div class="status-row">
            <span>Error events</span>
            <span class="pill red">{errors}</span>
        </div>
        """, unsafe_allow_html=True)

        panel_end()

    panel_start(
        "Security Event Details",
        "Recorded security decisions"
    )
    event_table(df)
    panel_end()


# =====================================================
# 3. AGENT MONITORING
# =====================================================

elif page == "⌘  Agent Monitoring":

    heading(
        "AGENT VISIBILITY",
        "Agent Monitoring",
        "Monitor which AI agents are using enterprise tools."
    )

    if df.empty:
        st.info("No agent activity yet. Start the broker and run sandbox tests.")

    else:

        agent_counts = df["agent"].value_counts()

        st.markdown("### Registered Agent Activity")

        cols = st.columns(3)

        for i, (agent_name, count) in enumerate(agent_counts.items()):

            with cols[i % 3]:

                agent_events = df[df["agent"] == agent_name]

                agent_blocked = int(
                    (agent_events["decision"] == "BLOCK").sum()
                )

                agent_allowed = int(
                    (agent_events["decision"] == "ALLOW").sum()
                )

                st.markdown(f"""
                <div class="agent-card">
                    <div class="agent-name">◈ {agent_name}</div>
                    <div class="agent-meta">TOTAL REQUESTS: {count}</div>
                    <div class="agent-meta">ALLOWED: {agent_allowed}</div>
                    <div class="agent-meta">BLOCKED: {agent_blocked}</div>
                </div>
                """, unsafe_allow_html=True)

        st.markdown("<br>", unsafe_allow_html=True)

        left, right = st.columns(2)

        with left:
            panel_start(
                "Agent Request Distribution",
                "Requests made by each agent"
            )
            donut_chart(agent_counts, "REQUESTS")
            panel_end()

        with right:
            panel_start(
                "Select an Agent",
                "View the activity of an individual agent"
            )

            selected_agent = st.selectbox(
                "Choose agent",
                sorted(df["agent"].unique().tolist())
            )

            selected_data = df[df["agent"] == selected_agent]

            st.metric("Total Requests", len(selected_data))
            st.metric(
                "Allowed Requests",
                int((selected_data["decision"] == "ALLOW").sum())
            )
            st.metric(
                "Blocked Requests",
                int((selected_data["decision"] == "BLOCK").sum())
            )

            panel_end()

        panel_start(
            "Agent Event History",
            "Detailed activity of the selected agent"
        )

        event_table(selected_data)

        panel_end()


# =====================================================
# 4. THREAT INVESTIGATION
# =====================================================

elif page == "⌕  Threat Investigation":

    heading(
        "INCIDENT RESPONSE",
        "Threat Investigation",
        "Search and investigate security events recorded by the broker."
    )

    if df.empty:
        st.info("No events available for investigation.")

    else:

        col1, col2 = st.columns(2)

        with col1:
            decision_filter = st.selectbox(
                "Filter by decision",
                ["All", "BLOCK", "STEP_UP", "MONITOR", "ALLOW"]
            )

        with col2:
            search = st.text_input(
                "Search events",
                placeholder="Search agent, tool, resource or reason..."
            )

        filtered = df.copy()

        if decision_filter != "All":
            filtered = filtered[
                filtered["decision"] == decision_filter
            ]

        if search.strip():

            mask = filtered.astype(str).apply(
                lambda row: row.str.contains(
                    search,
                    case=False,
                    na=False
                ).any(),
                axis=1
            )

            filtered = filtered[mask]

        st.markdown(f"**{len(filtered)} matching events found**")

        panel_start(
            "Investigation Results",
            "Events matching your search"
        )

        event_table(filtered)

        panel_end()

        if not filtered.empty:

            selected_index = st.selectbox(
                "Select an event",
                filtered.index.tolist(),
                format_func=lambda x:
                    f"{filtered.loc[x, 'decision']} | "
                    f"{filtered.loc[x, 'agent']} | "
                    f"{filtered.loc[x, 'tool']}"
            )

            selected = filtered.loc[selected_index]

            panel_start(
                "Selected Event Details",
                "Information about the selected security event"
            )

            fields = [
                "decision",
                "agent",
                "tool",
                "resource",
                "action",
                "reason",
                "run_id",
                "session_id",
                "executed",
                "approved",
                "is_error",
                "flag"
            ]

            for field in fields:

                if field in selected.index:

                    st.markdown(
                        f"""
                        <div class="status-row">
                            <span>{field.replace("_", " ").title()}</span>
                            <span style="color:#e7f7f2;">
                                {selected[field]}
                            </span>
                        </div>
                        """,
                        unsafe_allow_html=True
                    )

            panel_end()


# =====================================================
# 5. AUDIT INTEGRITY
# =====================================================

elif page == "⬡  Audit Integrity":

    heading(
        "TAMPER-EVIDENT LOGGING",
        "Audit Integrity",
        "Check whether the audit records have been modified."
    )

    if verified:
        st.success("✓ Audit verification successful. No tampering detected.")
    else:
        st.error("⚠ Audit verification failed.")
        st.warning(audit_message)

    cols = st.columns(3)

    with cols[0]:
        metric(
            "RECORDS CHECKED",
            verified_count,
            "Audit records verified"
        )

    with cols[1]:
        metric(
            "HASH ALGORITHM",
            "SHA-256",
            "Cryptographic hashing"
        )

    with cols[2]:
        metric(
            "CHAIN STATUS",
            "VALID" if verified else "FAILED",
            "Verification result"
        )

    st.markdown("<br>", unsafe_allow_html=True)

    panel_start(
        "How Hash Chaining Works",
        "Four simple stages of audit protection"
    )

    stages = [
        (
            "01. Event Creation",
            "A security event is recorded in the audit log."
        ),
        (
            "02. Hash Generation",
            "SHA-256 generates a unique hash for the record."
        ),
        (
            "03. Chain Connection",
            "Each new record stores the previous record's hash."
        ),
        (
            "04. Verification",
            "The verifier recalculates and compares the hashes."
        )
    ]

    for title, description in stages:
        st.markdown(f"**{title}**")
        st.write(description)
        st.divider()

    panel_end()

    if AUDIT_FILE.exists():

        st.download_button(
            "⬇ Download Original Audit Log",
            data=AUDIT_FILE.read_bytes(),
            file_name="audit.jsonl",
            mime="application/json"
        )

    else:
        st.warning("Audit file not found.")


# =====================================================
# 6. REPORTS AND DOWNLOADS
# =====================================================

elif page == "▤  Reports & Downloads":

    heading(
        "SECURITY REPORTING",
        "Reports & Downloads",
        "View security statistics and download your sandbox reports."
    )

    cols = st.columns(4)

    values = [
        ("TOTAL EVENTS", total, "All recorded events"),
        ("BLOCKED", blocked, "Policy enforcement"),
        ("ALLOWED", allowed, "Permitted requests"),
        ("STEP-UP", step_up, "Approval actions")
    ]

    for col, item in zip(cols, values):
        with col:
            metric(*item)

    st.markdown("<br>", unsafe_allow_html=True)

    left, right = st.columns(2)

    with left:
        panel_start(
            "Decision Summary",
            "Distribution of security decisions"
        )
        decision_chart(df)
        panel_end()

    with right:
        panel_start(
            "Audit Verification",
            "Current audit chain status"
        )

        if verified:
            st.success("Audit integrity verified.")
        else:
            st.error("Audit verification failed.")

        st.write(f"Records checked: {verified_count}")
        st.write(audit_message)

        panel_end()

    st.markdown("### Export Center")

    if not df.empty:

        col1, col2 = st.columns(2)

        with col1:
            st.download_button(
                "⬇ Download CSV Report",
                data=df.to_csv(index=False).encode("utf-8"),
                file_name="sentinel_security_report.csv",
                mime="text/csv",
                use_container_width=True
            )

        with col2:
            st.download_button(
                "⬇ Download JSON Report",
                data=json.dumps(
                    events,
                    indent=4,
                    default=str
                ).encode("utf-8"),
                file_name="sentinel_security_report.json",
                mime="application/json",
                use_container_width=True
            )

    else:
        st.info("Run your sandbox tests to generate downloadable reports.")

    panel_start(
        "Report Summary",
        "Current security environment statistics"
    )

    summary = pd.DataFrame([
        ["Total events", total],
        ["Allowed requests", allowed],
        ["Blocked requests", blocked],
        ["Step-up requests", step_up],
        ["Monitor decisions", monitored],
        ["Error events", errors],
        ["Audit integrity", "Verified" if verified else "Failed"],
        [
            "Generated",
            datetime.now().strftime("%d-%m-%Y %H:%M:%S")
        ]
    ], columns=["Metric", "Value"])

    st.dataframe(
        summary,
        use_container_width=True,
        hide_index=True
    )

    panel_end()


# =====================================================
# FOOTER
# =====================================================

st.markdown("""
<div class="footer">
    ◈ SENTINEL SECURITY CENTER
    &nbsp; • &nbsp; ZERO TRUST
    &nbsp; • &nbsp; AI PROTECTION
</div>
""", unsafe_allow_html=True)
