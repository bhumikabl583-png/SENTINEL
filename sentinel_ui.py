
import streamlit as st
import streamlit.components.v1 as components
import plotly.graph_objects as go
import pandas as pd
import json
import os
from datetime import datetime

# ================= PAGE CONFIG =================

st.set_page_config(
    page_title="SENTINEL | Cyber Command",
    page_icon="◈",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ================= THEME =================

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Orbitron:wght@400;500;600;700;800&family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [data-testid="stAppViewContainer"] {
    background: #030605 !important;
    color: #e8fff4 !important;
    font-family: Inter, sans-serif;
}

[data-testid="stHeader"] {
    background: rgba(0,0,0,0);
}

[data-testid="stSidebar"] {
    background: #050907 !important;
    border-right: 1px solid #17372a;
}

[data-testid="stSidebar"] * {
    color: #bce8d2;
}

.block-container {
    padding-top: 1.8rem;
    max-width: 1600px;
}

#MainMenu, footer {
    visibility: hidden;
}

.brand {
    font-family: Orbitron, sans-serif;
    font-size: 25px;
    font-weight: 800;
    letter-spacing: 4px;
    color: #7cffc1;
}

.brand-sub {
    color: #567b68;
    font-size: 9px;
    letter-spacing: 3px;
}

.top-status {
    text-align: right;
    color: #75eab0;
    font-size: 11px;
    letter-spacing: 2px;
    padding-top: 10px;
}

.live-dot {
    display: inline-block;
    width: 8px;
    height: 8px;
    border-radius: 50%;
    background: #45ff9b;
    box-shadow: 0 0 12px #45ff9b;
    margin-right: 8px;
}

.hero {
    background: linear-gradient(110deg, #0b1710, #060a08);
    border: 1px solid #204b35;
    border-radius: 15px;
    padding: 25px 28px;
    margin: 25px 0 20px 0;
    box-shadow: 0 0 35px rgba(0,255,140,.04);
}

.hero-label {
    color: #6fbd91;
    font-size: 10px;
    letter-spacing: 3px;
}

.hero-title {
    font-family: Orbitron, sans-serif;
    font-size: 29px;
    font-weight: 700;
    color: #e5fff0;
    letter-spacing: 2px;
    margin: 8px 0;
}

.hero-description {
    color: #7f9c89;
    font-size: 12px;
}

.panel {
    background: linear-gradient(145deg, #0b110d, #070b08);
    border: 1px solid #1b3828;
    border-radius: 14px;
    padding: 18px;
    margin-bottom: 16px;
    min-height: 100px;
}

.panel-heading {
    color: #8dffbd;
    font-family: Orbitron, sans-serif;
    font-size: 11px;
    letter-spacing: 2px;
    margin-bottom: 12px;
}

.metric-label {
    color: #6c9278;
    font-size: 10px;
    letter-spacing: 2px;
}

.metric-number {
    font-family: Orbitron, sans-serif;
    font-size: 30px;
    color: #e9fff1;
    font-weight: 700;
    margin-top: 7px;
}

.metric-note {
    color: #5ccf91;
    font-size: 10px;
    margin-top: 5px;
}

.event-row {
    border-bottom: 1px solid #17271d;
    padding: 11px 2px;
    font-size: 11px;
}

.event-reason {
    color: #718c79;
    font-size: 10px;
    margin-top: 4px;
}

.block { color: #ff7474; }
.allow { color: #62f5a5; }
.step { color: #f7ce70; }

.section-caption {
    color: #6c9278;
    font-size: 10px;
    letter-spacing: 2px;
    margin: 4px 0 13px;
}

div[data-testid="stMetric"] {
    background: #09110b;
    border: 1px solid #1b3828;
    padding: 15px;
    border-radius: 12px;
}

.stButton button {
    background: #10291a;
    border: 1px solid #397d53;
    color: #9bffc0;
    border-radius: 8px;
}

.stButton button:hover {
    background: #17452a;
    border-color: #70ffad;
    color: white;
}

[data-testid="stRadio"] label {
    color: #bce8d2 !important;
}
</style>
""", unsafe_allow_html=True)

# ================= AUDIT DATA =================

AUDIT_FILE = "audit.jsonl"

def load_events():
    result = []

    if not os.path.exists(AUDIT_FILE):
        return result

    try:
        with open(AUDIT_FILE, "r", encoding="utf-8") as file:
            for line in file:
                try:
                    item = json.loads(line)
                    result.append(item.get("event", item))
                except json.JSONDecodeError:
                    continue
    except OSError:
        return []

    return result

events = load_events()
df = pd.DataFrame(events)

def count_decision(decision):
    if df.empty or "decision" not in df.columns:
        return 0
    return int(
        (df["decision"].astype(str).str.upper() == decision).sum()
    )

total = len(events)
blocked = count_decision("BLOCK")
allowed = count_decision("ALLOW")
step_up = count_decision("STEP_UP")

# ================= SIDEBAR =================

st.sidebar.markdown("""
<div style="padding:12px 0 25px;">
    <div class="brand">◈ SENTINEL</div>
    <div class="brand-sub">ZERO TRUST INTELLIGENCE</div>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("### COMMAND MENU")

page = st.sidebar.radio(
    "Navigation",
    [
        "Command Center",
        "Threat Intelligence",
        "Agent Monitoring",
        "Threat Investigation",
        "Audit Integrity"
    ],
    label_visibility="collapsed"
)

st.sidebar.markdown("---")
st.sidebar.markdown("""
<div style="font-size:10px;line-height:2.3;color:#78a48a;">
<span class="live-dot"></span> SYSTEM ONLINE<br>
ZERO TRUST ENGINE : ACTIVE<br>
AUDIT MONITORING : ACTIVE<br>
AGENT PROTECTION : ENABLED
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("---")
st.sidebar.caption("SENTINEL SANDBOX V1.1")

# ================= TOP BAR =================

left, right = st.columns([3, 1])

with left:
    st.markdown("""
    <div class="brand">◈ SENTINEL</div>
    <div class="brand-sub">AI SECURITY OPERATIONS PLATFORM</div>
    """, unsafe_allow_html=True)

with right:
    st.markdown("""
    <div class="top-status">
    <span class="live-dot"></span> PROTECTION ACTIVE
    </div>
    """, unsafe_allow_html=True)

# ================= HERO =================

st.markdown("""
<div class="hero">
    <div class="hero-label">SECURITY OPERATIONS CENTER / 001</div>
    <div class="hero-title">CYBER COMMAND CENTER</div>
    <div class="hero-description">
    Centralized visibility into AI agent activity, tool access,
    security decisions and Zero Trust enforcement.
    </div>
</div>
""", unsafe_allow_html=True)

# ================= METRIC COMPONENT =================

def metric_panel(label, value, note):
    st.markdown(f"""
    <div class="panel">
        <div class="metric-label">{label}</div>
        <div class="metric-number">{value}</div>
        <div class="metric-note">{note}</div>
    </div>
    """, unsafe_allow_html=True)

def panel_heading(title):
    st.markdown(
        f'<div class="panel-heading">{title}</div>',
        unsafe_allow_html=True
    )

# ================= RADAR =================

def create_radar():
    fig = go.Figure()

    fig.add_trace(go.Scatterpolar(
        r=[1, 1, 1, 1, 1],
        theta=[0, 90, 180, 270, 360],
        mode="lines",
        line=dict(color="#245a3c", width=1),
        hoverinfo="skip"
    ))

    fig.add_trace(go.Scatterpolar(
        r=[0.25, 0.25, 0.25, 0.25, 0.25],
        theta=[0, 90, 180, 270, 360],
        mode="lines",
        line=dict(color="#245a3c", width=1),
        hoverinfo="skip"
    ))

    # Show actual blocked events as radar markers.
    marker_r = []
    marker_theta = []
    marker_text = []

    for i, event in enumerate(events):
        if str(event.get("decision", "")).upper() == "BLOCK":
            marker_r.append(0.35 + (i % 5) * 0.12)
            marker_theta.append((i * 47) % 360)
            marker_text.append(
                f"{event.get('tool', 'Unknown tool')} | BLOCK"
            )

    if marker_r:
        fig.add_trace(go.Scatterpolar(
            r=marker_r,
            theta=marker_theta,
            mode="markers",
            marker=dict(
                size=10,
                color="#ff6666",
                line=dict(color="#ffffff", width=1)
            ),
            text=marker_text,
            hovertemplate="%{text}<extra></extra>"
        ))

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="#8cb69a"),
        polar=dict(
            bgcolor="#07100a",
            radialaxis=dict(
                visible=False,
                range=[0, 1]
            ),
            angularaxis=dict(
                color="#416e50",
                gridcolor="#1d3c29"
            )
        ),
        showlegend=False,
        margin=dict(l=30, r=30, t=25, b=25),
        height=340
    )
    return fig

# ================= GAUGE =================

def create_gauge(value, title, color):
    fig = go.Figure(go.Indicator(
        mode="gauge+number",
        value=value,
        number=dict(
            font=dict(color="#eafff0", size=29),
            suffix="%"
        ),
        title=dict(
            text=title,
            font=dict(color="#8cb69a", size=12)
        ),
        gauge=dict(
            axis=dict(
                range=[0, 100],
                tickcolor="#547b61",
                tickfont=dict(color="#72917b")
            ),
            bar=dict(color=color),
            bgcolor="#0b140d",
            borderwidth=1,
            bordercolor="#244b32",
            steps=[
                dict(range=[0, 100], color="#101d13")
            ]
        )
    ))

    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)",
        height=210,
        margin=dict(l=20, r=20, t=40, b=10)
    )
    return fig

# ================= EVENT FEED =================

def render_feed(limit=8):
    if not events:
        st.info("No audit events yet. Run the sandbox tests to generate activity.")
        return

    for event in reversed(events[-limit:]):
        decision = str(event.get("decision", "UNKNOWN")).upper()

        css_class = (
            "block" if decision == "BLOCK"
            else "step" if decision == "STEP_UP"
            else "allow" if decision == "ALLOW"
            else ""
        )

        tool = event.get("tool", "Unknown tool")
        agent = event.get("agent", "Unknown agent")
        reason = event.get("reason", "No reason provided")

        st.markdown(f"""
        <div class="event-row">
            <b class="{css_class}">● {decision}</b>
            &nbsp; {tool}
            <span style="color:#668575;"> | {agent}</span>
            <div class="event-reason">{reason}</div>
        </div>
        """, unsafe_allow_html=True)

# ================= COMMAND CENTER =================

if page == "Command Center":

    c1, c2, c3, c4 = st.columns(4)

    with c1:
        metric_panel("TOTAL EVENTS", total, "Audit records")
    with c2:
        metric_panel("BLOCKED", blocked, "Denied by Zero Trust")
    with c3:
        metric_panel("ALLOWED", allowed, "Authorized actions")
    with c4:
        metric_panel("STEP-UP", step_up, "Additional approval required")

    left, right = st.columns([1.15, 1])

    with left:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        panel_heading("◉ THREAT RADAR")
        st.caption("Actual blocked audit events are shown as markers.")
        st.plotly_chart(
            create_radar(),
            use_container_width=True,
            config={"displayModeBar": False}
        )
        st.markdown('</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        panel_heading("◉ SECURITY POSTURE")

        protection_rate = (
            blocked / total * 100 if total else 0
        )

        st.plotly_chart(
            create_gauge(
                round(protection_rate, 1),
                "BLOCKED EVENT SHARE",
                "#55f59a"
            ),
            use_container_width=True,
            config={"displayModeBar": False}
        )

        st.caption(
            "Percentage of recorded decisions that were BLOCK. "
            "This is not a measure of overall security effectiveness."
        )
        st.markdown('</div>', unsafe_allow_html=True)

    left, right = st.columns([1, 1])

    with left:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        panel_heading("◈ AI AGENT NETWORK")

        components.html("""
        <html>
        <body style="margin:0;background:#080f0a;">
        <svg viewBox="0 0 500 310" width="100%"
             xmlns="http://www.w3.org/2000/svg">
          <defs>
            <filter id="glow">
              <feGaussianBlur stdDeviation="4" result="blur"/>
              <feMerge>
                <feMergeNode in="blur"/>
                <feMergeNode in="SourceGraphic"/>
              </feMerge>
            </filter>
          </defs>

          <g stroke="#286d45" stroke-width="2" fill="none">
            <path d="M250 150 L90 65"/>
            <path d="M250 150 L410 65"/>
            <path d="M250 150 L90 250"/>
            <path d="M250 150 L410 250"/>
            <path d="M90 65 L90 250" stroke-dasharray="4 7"/>
            <path d="M410 65 L410 250" stroke-dasharray="4 7"/>
          </g>

          <g filter="url(#glow)">
            <circle cx="250" cy="150" r="49"
                    fill="#102d1b" stroke="#67ffab" stroke-width="2"/>
            <circle cx="90" cy="65" r="30"
                    fill="#0c2114" stroke="#42d889" stroke-width="2"/>
            <circle cx="410" cy="65" r="30"
                    fill="#0c2114" stroke="#42d889" stroke-width="2"/>
            <circle cx="90" cy="250" r="30"
                    fill="#0c2114" stroke="#42d889" stroke-width="2"/>
            <circle cx="410" cy="250" r="30"
                    fill="#0c2114" stroke="#42d889" stroke-width="2"/>
          </g>

          <g fill="#caffdd" font-family="Arial"
             font-size="12" text-anchor="middle">
            <text x="250" y="154">BROKER</text>
            <text x="90" y="69">AGENT 1</text>
            <text x="410" y="69">AGENT 2</text>
            <text x="90" y="254">AGENT 3</text>
            <text x="410" y="254">AGENT 4</text>
          </g>

          <g fill="#6c9c7b" font-family="Arial"
             font-size="10" text-anchor="middle">
            <text x="250" y="220">ZERO TRUST GATEWAY</text>
            <text x="90" y="112">TOOL ACCESS</text>
            <text x="410" y="112">TOOL ACCESS</text>
          </g>
        </svg>
        </body>
        </html>
        """, height=320)

        st.caption(
            "Conceptual broker architecture. The diagram does not "
            "represent live connection telemetry."
        )
        st.markdown('</div>', unsafe_allow_html=True)

    with right:
        st.markdown('<div class="panel">', unsafe_allow_html=True)
        panel_heading("◈ LIVE SECURITY ACTIVITY")
        render_feed(8)
        st.markdown('</div>', unsafe_allow_html=True)

# ================= THREAT INTELLIGENCE =================

elif page == "Threat Intelligence":

    st.markdown("## THREAT INTELLIGENCE")
    st.caption("Security decision analysis")

    c1, c2, c3 = st.columns(3)
    c1.metric("Blocked", blocked)
    c2.metric("Allowed", allowed)
    c3.metric("Step-up", step_up)

    if total:
        chart = pd.DataFrame({
            "Decision": ["BLOCK", "ALLOW", "STEP_UP"],
            "Events": [blocked, allowed, step_up]
        })

        st.plotly_chart(
            go.Figure(go.Bar(
                x=chart["Decision"],
                y=chart["Events"],
                marker_color=["#ff6868", "#53e99b", "#f4cb68"]
            )).update_layout(
                paper_bgcolor="#030605",
                plot_bgcolor="#030605",
                font_color="#caffdd"
            ),
            use_container_width=True
        )

    render_feed(25)

# ================= AGENT MONITORING =================

elif page == "Agent Monitoring":

    st.markdown("## AGENT MONITORING")
    st.caption("Agent and tool activity from the audit log")

    if df.empty:
        st.info("No agent activity available.")
    else:
        if "agent" in df.columns:
            st.subheader("Agent activity")
            st.bar_chart(df["agent"].fillna("Unknown").value_counts())

        if "tool" in df.columns:
            st.subheader("Tool usage")
            st.bar_chart(df["tool"].fillna("Unknown").value_counts())

        st.subheader("Recorded events")
        st.dataframe(df, use_container_width=True, hide_index=True)

# ================= INVESTIGATION =================

elif page == "Threat Investigation":

    st.markdown("## THREAT INVESTIGATION")
    st.caption("Inspect recorded security decisions")

    if events:
        selection = st.selectbox(
            "Select event",
            range(len(events)),
            format_func=lambda i: (
                f"{i + 1} | {events[i].get('decision', 'Unknown')} | "
                f"{events[i].get('tool', 'Unknown')}"
            )
        )

        st.json(events[selection])
    else:
        st.info("No events available for investigation.")

# ================= AUDIT INTEGRITY =================

elif page == "Audit Integrity":

    st.markdown("## AUDIT INTEGRITY")
    st.caption("Tamper-evident audit verification")

    if os.path.exists(AUDIT_FILE):
        st.success("Audit log file found.")
        st.write(f"Records available: {total}")

        if st.button("VERIFY AUDIT LOG"):
            import subprocess
            import sys

            result = subprocess.run(
                [sys.executable, "verify_audit.py"],
                capture_output=True,
                text=True
            )

            output = result.stdout + result.stderr

            if result.returncode == 0:
                st.success(output or "Verification completed.")
            else:
                st.error(output or "Verification failed.")
    else:
        st.warning("Audit log not found.")

# ================= FOOTER =================

st.markdown("---")
st.markdown(
    "<div style='text-align:center;color:#456b51;"
    "font-size:10px;letter-spacing:3px;'>"
    "SENTINEL • SECURE • MONITOR • DETECT • PROTECT"
    "</div>",
    unsafe_allow_html=True
)
