import streamlit as st
import streamlit.components.v1 as components
import random
import plotly.graph_objects as go
import pandas as pd
from datetime import datetime

st.set_page_config(
    page_title="ER Command Center",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="collapsed"
)

try:
    from streamlit_autorefresh import st_autorefresh
    st_autorefresh(interval=10000, key="er_refresh")
except ImportError:
    pass

# ── Constants ─────────────────────────────────────────────────────────────────
DEPARTMENTS    = ["Emergency", "Trauma", "Cardiology", "Pediatrics", "Orthopedics", "Neurology"]
TRACKED_CITIES = ["Mumbai", "Delhi", "Bangalore", "Chennai", "Hyderabad"]
TRIAGE_LABELS  = {1: "Critical", 2: "Emergent", 3: "Urgent", 4: "Less Urgent", 5: "Non-Urgent"}
TRIAGE_COLORS  = {1: "#ff3b5c", 2: "#ff9f0a", 3: "#ffd60a", 4: "#34d399", 5: "#64748b"}
TRIAGE_WEIGHTS = [5, 15, 35, 30, 15]
DEPT_COLORS    = {
    "Emergency":   "#00d4ff",
    "Trauma":      "#a78bfa",
    "Cardiology":  "#34d399",
    "Pediatrics":  "#fbbf24",
    "Orthopedics": "#fb923c",
    "Neurology":   "#f472b6",
}
WEATHER_ICONS = {
    "Clear Sky":    "☀️",
    "Partly Cloudy":"⛅",
    "Heavy Rain":   "🌧️",
    "Thunderstorm": "⛈️",
    "Extreme Heat": "🌡️",
    "Dust Storm":   "🌪️",
}

# ── Data helpers ──────────────────────────────────────────────────────────────
def make_patient(counter, city=None):
    triage   = random.choices([1, 2, 3, 4, 5], weights=TRIAGE_WEIGHTS)[0]
    wait_min = 0 if triage == 1 else max(5, int(random.gauss(28, 12)))
    return {
        "id"          : f"P{counter}",
        "triage"      : triage,
        "triage_label": TRIAGE_LABELS[triage],
        "wait_time"   : wait_min,
        "department"  : random.choice(DEPARTMENTS),
        "city"        : city or random.choice(TRACKED_CITIES),
        "arrival_time": datetime.now().strftime("%H:%M:%S"),
        "status"      : "In Treatment" if triage == 1 else "Waiting",
    }

def simulated_weather(city):
    random.seed(city + datetime.now().strftime("%Y%m%d%H"))
    conditions = [
        ("Clear Sky",    28), ("Partly Cloudy", 25), ("Heavy Rain",   22),
        ("Thunderstorm", 20), ("Extreme Heat",  42), ("Dust Storm",   35),
    ]
    desc, base_temp = random.choice(conditions)
    return {
        "city"       : city,
        "temp_c"     : base_temp + random.randint(-2, 2),
        "humidity"   : random.randint(40, 95),
        "description": desc,
        "wind_kmh"   : round(random.uniform(5, 60), 1),
    }

def is_extreme(info):
    desc = info.get("description", "").lower()
    temp = info.get("temp_c", 0)
    wind = info.get("wind_kmh", 0)
    return (
        temp >= 40 or wind >= 50
        or any(kw in desc for kw in ["thunderstorm", "heavy rain", "extreme", "dust", "storm"])
    )

# ── Session state ─────────────────────────────────────────────────────────────
if "patients" not in st.session_state:
    st.session_state.patients = []
    st.session_state.counter  = 1000
    st.session_state.last_sim = datetime.now()
    st.session_state.weather  = {c: simulated_weather(c) for c in TRACKED_CITIES}
    st.session_state.last_wx  = datetime.now()
    for _ in range(12):
        st.session_state.counter += 1
        st.session_state.patients.append(make_patient(st.session_state.counter))

now = datetime.now()
if (now - st.session_state.last_sim).total_seconds() >= 30:
    st.session_state.counter += 1
    st.session_state.patients.append(make_patient(st.session_state.counter))
    for city in TRACKED_CITIES:
        if is_extreme(st.session_state.weather.get(city, {})) and random.random() < 0.4:
            st.session_state.counter += 1
            st.session_state.patients.append(make_patient(st.session_state.counter, city))
    st.session_state.last_sim = now
    if len(st.session_state.patients) > 60:
        st.session_state.patients = st.session_state.patients[-60:]

if (now - st.session_state.last_wx).total_seconds() >= 300:
    st.session_state.weather = {c: simulated_weather(c) for c in TRACKED_CITIES}
    st.session_state.last_wx = now

# ── Metrics ───────────────────────────────────────────────────────────────────
pts         = st.session_state.patients
critical    = [p for p in pts if p["triage"] == 1]
waiting     = [p for p in pts if p["status"] == "Waiting"]
avg_wait    = round(sum(p["wait_time"] for p in waiting) / len(waiting), 1) if waiting else 0
total_today = st.session_state.counter - 1000
by_dept     = {}
for p in pts:
    by_dept[p["department"]] = by_dept.get(p["department"], 0) + 1
by_triage = {t: 0 for t in range(1, 6)}
for p in pts:
    by_triage[p["triage"]] += 1
occ_pct = round((len(pts) / 60) * 100)

# ════════════════════════════════════════════════════════════════
#  GLOBAL CSS
# ════════════════════════════════════════════════════════════════
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800;900&family=JetBrains+Mono:wght@400;600&display=swap');

/* ── Strip Streamlit chrome ── */
#MainMenu, footer, header { visibility: hidden; height: 0; }
.stAppDeployButton { display: none; }
.block-container {
    padding: 0 !important;
    max-width: 100% !important;
}
[data-testid="stAppViewContainer"] {
    background: #070b14;
    background-image:
        linear-gradient(rgba(0,212,255,.018) 1px, transparent 1px),
        linear-gradient(90deg, rgba(0,212,255,.018) 1px, transparent 1px);
    background-size: 44px 44px;
    font-family: 'Inter', sans-serif;
}
[data-testid="stVerticalBlock"] { gap: 0 !important; }
div[data-testid="column"] { padding: 0 6px !important; }

/* ── Plotly chart containers ── */
[data-testid="stPlotlyChart"] { background: transparent !important; }
.js-plotly-plot { border-radius: 12px; }

/* ── Scrollbar ── */
::-webkit-scrollbar { width: 5px; height: 5px; }
::-webkit-scrollbar-track { background: transparent; }
::-webkit-scrollbar-thumb { background: rgba(255,255,255,.1); border-radius: 3px; }

/* ── Animations ── */
@keyframes pulse-red {
    0%,100% { box-shadow: 0 0 0 0 rgba(255,59,92,.5); }
    50%      { box-shadow: 0 0 20px 4px rgba(255,59,92,.25); }
}
@keyframes blink {
    0%,100% { opacity: 1; }
    50%      { opacity: 0; }
}
@keyframes slide-in {
    from { opacity: 0; transform: translateY(-8px); }
    to   { opacity: 1; transform: translateY(0); }
}
@keyframes glow-cyan {
    0%,100% { text-shadow: 0 0 10px rgba(0,212,255,.4); }
    50%      { text-shadow: 0 0 24px rgba(0,212,255,.9); }
}
</style>
""", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════
#  HEADER
# ════════════════════════════════════════════════════════════════
st.markdown(f"""
<div style="
    background: linear-gradient(90deg,#060a14 0%,#0a1120 50%,#060a14 100%);
    border-bottom: 1px solid rgba(0,212,255,.15);
    padding: 0 36px;
    height: 68px;
    display: flex;
    align-items: center;
    justify-content: space-between;
    position: relative;
">
  <div style="position:absolute;bottom:0;left:0;right:0;height:1px;
              background:linear-gradient(90deg,transparent,rgba(0,212,255,.5),transparent)"></div>

  <div style="display:flex;align-items:center;gap:16px;">
    <div style="width:40px;height:40px;border-radius:12px;
                background:linear-gradient(135deg,rgba(0,212,255,.2),rgba(0,212,255,.05));
                border:1px solid rgba(0,212,255,.3);
                display:flex;align-items:center;justify-content:center;font-size:1.2rem;">🏥</div>
    <div>
      <div style="font-family:'Inter',sans-serif;font-size:1.15rem;font-weight:800;letter-spacing:.3px;
                  background:linear-gradient(90deg,#fff 40%,#00d4ff);
                  -webkit-background-clip:text;-webkit-text-fill-color:transparent;
                  animation:glow-cyan 3s infinite;">ER Command Center</div>
      <div style="font-size:.62rem;color:#475569;letter-spacing:2px;text-transform:uppercase;margin-top:1px;">
          Live Hospital Operations Dashboard</div>
    </div>
  </div>

  <div style="display:flex;align-items:center;gap:12px;">
    <div style="display:flex;align-items:center;gap:6px;
                background:rgba(52,211,153,.1);border:1px solid rgba(52,211,153,.3);
                border-radius:20px;padding:5px 14px;">
      <div style="width:7px;height:7px;border-radius:50%;background:#34d399;
                  animation:blink 1.5s step-end infinite;"></div>
      <span style="font-size:.68rem;font-weight:700;color:#34d399;letter-spacing:1px;">LIVE</span>
    </div>
    <div style="display:flex;align-items:center;gap:6px;
                background:rgba(0,212,255,.07);border:1px solid rgba(0,212,255,.2);
                border-radius:20px;padding:5px 14px;">
      <span style="font-size:.68rem;font-weight:600;color:#00d4ff;letter-spacing:.8px;">AUTO-REFRESH 10s</span>
    </div>
  </div>

  <div style="text-align:right;">
    <div style="font-family:'JetBrains Mono',monospace;font-size:1.5rem;font-weight:600;
                color:#00d4ff;letter-spacing:2px;line-height:1;">
        {datetime.now().strftime('%H:%M:%S')}</div>
    <div style="font-size:.65rem;color:#475569;margin-top:3px;">
        {datetime.now().strftime('%A, %d %B %Y')}</div>
    <div style="font-size:.62rem;color:#334155;">Updated {datetime.now().strftime('%H:%M:%S')}</div>
  </div>
</div>
""", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════
#  CRITICAL ALERT BANNER
# ════════════════════════════════════════════════════════════════
if critical:
    st.markdown(f"""
    <div style="
        margin: 16px 36px 0;
        background: linear-gradient(90deg,rgba(255,59,92,.12),rgba(255,59,92,.06));
        border: 1px solid rgba(255,59,92,.5);
        border-radius: 12px;
        padding: 14px 24px;
        display: flex;
        align-items: center;
        gap: 14px;
        animation: pulse-red 1.6s infinite, slide-in .4s ease;
    ">
      <div style="width:10px;height:10px;border-radius:50%;background:#ff3b5c;flex-shrink:0;
                  animation:blink 1s step-end infinite;"></div>
      <span style="font-family:'Inter',sans-serif;font-weight:700;font-size:.9rem;
                   color:#ff3b5c;letter-spacing:.5px;flex:1;">
          ⚠️ &nbsp; CRITICAL PATIENTS REQUIRE IMMEDIATE ATTENTION — DISPATCH STAFF NOW
      </span>
      <div style="background:rgba(255,59,92,.15);border:1px solid rgba(255,59,92,.4);
                  border-radius:8px;padding:4px 14px;
                  font-family:'JetBrains Mono',monospace;font-size:.8rem;
                  font-weight:700;color:#ff3b5c;white-space:nowrap;">
          {len(critical)} CRITICAL
      </div>
    </div>
    """, unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════
#  KPI CARDS
# ════════════════════════════════════════════════════════════════
st.markdown(f"""
<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:16px;padding:20px 36px 0;">

  <!-- Occupancy -->
  <div style="background:#0d1426;border:1px solid rgba(0,212,255,.15);border-radius:16px;
              padding:22px 24px;position:relative;overflow:hidden;
              transition:all .3s;">
    <div style="position:absolute;top:0;left:0;right:0;height:2px;
                background:linear-gradient(90deg,transparent,#00d4ff,transparent);"></div>
    <div style="position:absolute;top:-20px;right:-20px;width:80px;height:80px;border-radius:50%;
                background:radial-gradient(circle,rgba(0,212,255,.08),transparent 70%);"></div>
    <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:12px;">
      <span style="font-size:.65rem;text-transform:uppercase;letter-spacing:1.5px;
                   color:#475569;font-weight:700;">ER Occupancy</span>
      <div style="width:34px;height:34px;border-radius:9px;
                  background:rgba(0,212,255,.1);border:1px solid rgba(0,212,255,.25);
                  display:flex;align-items:center;justify-content:center;font-size:1rem;">🛏️</div>
    </div>
    <div style="font-family:'JetBrains Mono',monospace;font-size:2.8rem;font-weight:700;
                color:#00d4ff;line-height:1;letter-spacing:-1px;">{len(pts)}</div>
    <div style="height:3px;background:rgba(255,255,255,.06);border-radius:2px;margin:12px 0 6px;">
      <div style="height:100%;width:{occ_pct}%;background:linear-gradient(90deg,rgba(0,212,255,.4),#00d4ff);
                  border-radius:2px;transition:width .6s;"></div>
    </div>
    <div style="display:flex;justify-content:space-between;">
      <span style="font-size:.67rem;color:#475569;">patients on floor</span>
      <span style="font-size:.67rem;color:#00d4ff;">{occ_pct}% capacity</span>
    </div>
  </div>

  <!-- Avg Wait -->
  <div style="background:#0d1426;border:1px solid rgba(0,212,255,.15);border-radius:16px;
              padding:22px 24px;position:relative;overflow:hidden;">
    <div style="position:absolute;top:0;left:0;right:0;height:2px;
                background:linear-gradient(90deg,transparent,#a78bfa,transparent);"></div>
    <div style="position:absolute;top:-20px;right:-20px;width:80px;height:80px;border-radius:50%;
                background:radial-gradient(circle,rgba(167,139,250,.08),transparent 70%);"></div>
    <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:12px;">
      <span style="font-size:.65rem;text-transform:uppercase;letter-spacing:1.5px;
                   color:#475569;font-weight:700;">Avg Wait Time</span>
      <div style="width:34px;height:34px;border-radius:9px;
                  background:rgba(167,139,250,.1);border:1px solid rgba(167,139,250,.25);
                  display:flex;align-items:center;justify-content:center;font-size:1rem;">⏱️</div>
    </div>
    <div style="font-family:'JetBrains Mono',monospace;font-size:2.8rem;font-weight:700;
                color:#a78bfa;line-height:1;letter-spacing:-1px;">{avg_wait}</div>
    <div style="height:3px;background:rgba(255,255,255,.06);border-radius:2px;margin:12px 0 6px;">
      <div style="height:100%;width:{min(100,round(avg_wait/60*100))}%;
                  background:linear-gradient(90deg,rgba(167,139,250,.4),#a78bfa);
                  border-radius:2px;"></div>
    </div>
    <div style="font-size:.67rem;color:#475569;">minutes average</div>
  </div>

  <!-- Critical -->
  <div style="background:{'rgba(255,59,92,.07)' if critical else '#0d1426'};
              border:1px solid {'rgba(255,59,92,.5)' if critical else 'rgba(255,59,92,.2)'};
              border-radius:16px;padding:22px 24px;position:relative;overflow:hidden;
              {'animation:pulse-red 1.6s infinite;' if critical else ''}">
    <div style="position:absolute;top:0;left:0;right:0;height:2px;
                background:linear-gradient(90deg,transparent,#ff3b5c,transparent);"></div>
    <div style="position:absolute;top:-20px;right:-20px;width:80px;height:80px;border-radius:50%;
                background:radial-gradient(circle,rgba(255,59,92,.1),transparent 70%);"></div>
    <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:12px;">
      <span style="font-size:.65rem;text-transform:uppercase;letter-spacing:1.5px;
                   color:#475569;font-weight:700;">Critical Patients</span>
      <div style="width:34px;height:34px;border-radius:9px;
                  background:rgba(255,59,92,.12);border:1px solid rgba(255,59,92,.3);
                  display:flex;align-items:center;justify-content:center;font-size:1rem;">🚨</div>
    </div>
    <div style="font-family:'JetBrains Mono',monospace;font-size:2.8rem;font-weight:700;
                color:#ff3b5c;line-height:1;letter-spacing:-1px;">{len(critical)}</div>
    <div style="height:3px;background:rgba(255,255,255,.06);border-radius:2px;margin:12px 0 6px;">
      <div style="height:100%;width:{min(100,len(critical)*10)}%;
                  background:linear-gradient(90deg,rgba(255,59,92,.4),#ff3b5c);border-radius:2px;"></div>
    </div>
    <div style="font-size:.67rem;color:#475569;">triage level 1</div>
  </div>

  <!-- Total -->
  <div style="background:#0d1426;border:1px solid rgba(52,211,153,.15);border-radius:16px;
              padding:22px 24px;position:relative;overflow:hidden;">
    <div style="position:absolute;top:0;left:0;right:0;height:2px;
                background:linear-gradient(90deg,transparent,#34d399,transparent);"></div>
    <div style="position:absolute;top:-20px;right:-20px;width:80px;height:80px;border-radius:50%;
                background:radial-gradient(circle,rgba(52,211,153,.08),transparent 70%);"></div>
    <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:12px;">
      <span style="font-size:.65rem;text-transform:uppercase;letter-spacing:1.5px;
                   color:#475569;font-weight:700;">Total Admissions</span>
      <div style="width:34px;height:34px;border-radius:9px;
                  background:rgba(52,211,153,.1);border:1px solid rgba(52,211,153,.25);
                  display:flex;align-items:center;justify-content:center;font-size:1rem;">📋</div>
    </div>
    <div style="font-family:'JetBrains Mono',monospace;font-size:2.8rem;font-weight:700;
                color:#34d399;line-height:1;letter-spacing:-1px;">{total_today}</div>
    <div style="height:3px;background:rgba(255,255,255,.06);border-radius:2px;margin:12px 0 6px;">
      <div style="height:100%;width:{min(100,round(total_today))}%;
                  background:linear-gradient(90deg,rgba(52,211,153,.4),#34d399);border-radius:2px;"></div>
    </div>
    <div style="font-size:.67rem;color:#475569;">since session start</div>
  </div>

</div>
""", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════
#  SECTION LABEL helper
# ════════════════════════════════════════════════════════════════
def section_label(icon, title):
    st.markdown(f"""
    <div style="display:flex;align-items:center;gap:10px;padding:24px 36px 12px;">
      <div style="width:28px;height:28px;border-radius:7px;
                  background:rgba(0,212,255,.1);border:1px solid rgba(0,212,255,.25);
                  display:flex;align-items:center;justify-content:center;font-size:.85rem;">{icon}</div>
      <span style="font-size:.68rem;text-transform:uppercase;letter-spacing:2px;
                   color:#00d4ff;font-weight:700;">{title}</span>
      <div style="flex:1;height:1px;background:linear-gradient(90deg,rgba(0,212,255,.2),transparent);"></div>
    </div>
    """, unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════
#  CHARTS
# ════════════════════════════════════════════════════════════════
section_label("📊", "Analytics Overview")

chart_pad_l, chart_col1, gap, chart_col2, chart_pad_r = st.columns([0.04, 1, 0.02, 0.75, 0.04])

with chart_col1:
    st.markdown("""
    <div style="background:#0d1426;border:1px solid rgba(255,255,255,.07);border-radius:16px;
                padding:20px 20px 8px;margin-bottom:4px;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;">
        <span style="font-size:.7rem;text-transform:uppercase;letter-spacing:1.5px;
                     color:#94a3b8;font-weight:600;">Patients by Department</span>
        <span style="font-size:.62rem;color:#334155;border:1px solid rgba(255,255,255,.06);
                     border-radius:5px;padding:2px 8px;">current floor count</span>
      </div>
    """, unsafe_allow_html=True)

    dept_colors = [DEPT_COLORS.get(d, "#00d4ff") for d in by_dept.keys()]
    fig_dept = go.Figure(go.Bar(
        x=list(by_dept.values()),
        y=list(by_dept.keys()),
        orientation="h",
        marker=dict(
            color=dept_colors,
            opacity=0.85,
            line=dict(color=dept_colors, width=1)
        ),
        text=list(by_dept.values()),
        textposition="outside",
        textfont=dict(color="#94a3b8", size=11),
    ))
    fig_dept.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        height=290,
        margin=dict(l=10, r=40, t=10, b=10),
        xaxis=dict(
            showgrid=True, gridcolor="rgba(255,255,255,.04)",
            tickfont=dict(color="#475569", size=11),
            zeroline=False,
        ),
        yaxis=dict(
            showgrid=False,
            tickfont=dict(color="#94a3b8", size=12, family="Inter"),
        ),
        font=dict(family="Inter", color="#ffffff"),
        hoverlabel=dict(bgcolor="#0d1426", bordercolor="rgba(0,212,255,.4)",
                        font=dict(color="#fff", size=12)),
    )
    st.plotly_chart(fig_dept, use_container_width=True, config={"displayModeBar": False})
    st.markdown("</div>", unsafe_allow_html=True)

with chart_col2:
    st.markdown("""
    <div style="background:#0d1426;border:1px solid rgba(255,255,255,.07);border-radius:16px;
                padding:20px 20px 8px;margin-bottom:4px;">
      <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:4px;">
        <span style="font-size:.7rem;text-transform:uppercase;letter-spacing:1.5px;
                     color:#94a3b8;font-weight:600;">Triage Breakdown</span>
        <span style="font-size:.62rem;color:#334155;border:1px solid rgba(255,255,255,.06);
                     border-radius:5px;padding:2px 8px;">by severity</span>
      </div>
    """, unsafe_allow_html=True)

    triage_labels = [f"L{t} {TRIAGE_LABELS[t]}" for t in range(1, 6)]
    triage_values = [by_triage[t] for t in range(1, 6)]
    triage_colors = [TRIAGE_COLORS[t] for t in range(1, 6)]
    fig_triage = go.Figure(go.Pie(
        labels=triage_labels,
        values=triage_values,
        hole=0.62,
        marker=dict(colors=triage_colors, line=dict(color="#0d1426", width=3)),
        textfont=dict(color="#ffffff", size=11),
        hovertemplate="<b>%{label}</b><br>%{value} patients<extra></extra>",
    ))
    fig_triage.update_layout(
        plot_bgcolor="rgba(0,0,0,0)",
        paper_bgcolor="rgba(0,0,0,0)",
        height=290,
        margin=dict(l=10, r=10, t=10, b=10),
        font=dict(family="Inter", color="#ffffff"),
        legend=dict(
            font=dict(color="#94a3b8", size=11),
            bgcolor="rgba(0,0,0,0)",
            orientation="v",
            x=1.02, y=0.5,
        ),
        hoverlabel=dict(bgcolor="#0d1426", bordercolor="rgba(0,212,255,.4)",
                        font=dict(color="#fff", size=12)),
    )
    st.plotly_chart(fig_triage, use_container_width=True, config={"displayModeBar": False})
    st.markdown("</div>", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════
#  WEATHER PANEL
# ════════════════════════════════════════════════════════════════
section_label("🌦️", "Weather & Admission Spike Monitor")

st.markdown("<div style='padding:0 36px;'>", unsafe_allow_html=True)
wx_cols = st.columns(5)
for i, city in enumerate(TRACKED_CITIES):
    info  = st.session_state.weather.get(city, simulated_weather(city))
    spike = is_extreme(info)
    icon  = WEATHER_ICONS.get(info["description"], "🌤️")
    bc    = "rgba(255,59,92,.5)"  if spike else "rgba(255,255,255,.07)"
    bg    = "rgba(255,59,92,.06)" if spike else "#0d1426"
    tc    = "#ff3b5c" if spike else "#00d4ff"
    badge = "⚠ ADMISSION SPIKE" if spike else "✓ Normal"
    bdg_bg= "rgba(255,59,92,.15)" if spike else "rgba(52,211,153,.1)"
    bdg_c = "#ff3b5c" if spike else "#34d399"
    bdg_b = "rgba(255,59,92,.35)" if spike else "rgba(52,211,153,.3)"

    wx_cols[i].markdown(f"""
    <div style="background:{bg};border:1px solid {bc};border-radius:14px;
                padding:18px 16px;position:relative;overflow:hidden;
                {'animation:pulse-red 2s infinite;' if spike else ''}">
      <div style="position:absolute;top:0;left:0;right:0;height:2px;
                  background:linear-gradient(90deg,transparent,{tc},transparent);"></div>
      <div style="position:absolute;right:10px;bottom:6px;font-size:3.2rem;
                  opacity:.07;line-height:1;pointer-events:none;">{icon[0] if len(icon)>0 else '☀'}</div>
      <div style="display:flex;justify-content:space-between;align-items:flex-start;margin-bottom:8px;">
        <div style="font-weight:700;font-size:.88rem;color:{tc};letter-spacing:.3px;">{city}</div>
        <div style="font-size:1.3rem;line-height:1;">{icon}</div>
      </div>
      <div style="font-family:'JetBrains Mono',monospace;font-size:2rem;font-weight:700;
                  color:{'#ff9f0a' if spike else '#00d4ff'};line-height:1;margin-bottom:4px;">
          {info['temp_c']}°C</div>
      <div style="font-size:.72rem;color:#64748b;margin-bottom:10px;">{info['description']}</div>
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:5px;margin-bottom:10px;">
        <div style="background:rgba(255,255,255,.04);border-radius:6px;padding:5px 8px;">
          <div style="font-size:.55rem;color:#475569;text-transform:uppercase;letter-spacing:.8px;">Humidity</div>
          <div style="font-family:'JetBrains Mono',monospace;font-size:.78rem;
                      font-weight:600;color:#94a3b8;">{info['humidity']}%</div>
        </div>
        <div style="background:rgba(255,255,255,.04);border-radius:6px;padding:5px 8px;">
          <div style="font-size:.55rem;color:#475569;text-transform:uppercase;letter-spacing:.8px;">Wind</div>
          <div style="font-family:'JetBrains Mono',monospace;font-size:.78rem;
                      font-weight:600;color:#94a3b8;">{info['wind_kmh']} km/h</div>
        </div>
      </div>
      <div style="background:{bdg_bg};border:1px solid {bdg_b};border-radius:7px;
                  padding:5px 8px;text-align:center;
                  font-size:.65rem;font-weight:700;color:{bdg_c};letter-spacing:.5px;">{badge}</div>
      <div style="font-size:.55rem;color:#1e293b;text-align:right;margin-top:4px;
                  letter-spacing:.5px;">SIMULATED</div>
    </div>
    """, unsafe_allow_html=True)
st.markdown("</div>", unsafe_allow_html=True)

# ════════════════════════════════════════════════════════════════
#  PATIENT TABLE
# ════════════════════════════════════════════════════════════════
section_label("🩺", "Recent Patient Arrivals")

recent = sorted(pts, key=lambda x: x["arrival_time"], reverse=True)[:20]

TRIAGE_BG = {
    1: ("rgba(255,59,92,.15)",  "#ff6b7f",  "rgba(255,59,92,.3)"),
    2: ("rgba(255,159,10,.14)", "#ffb733",  "rgba(255,159,10,.3)"),
    3: ("rgba(255,214,10,.12)", "#ffe033",  "rgba(255,214,10,.3)"),
    4: ("rgba(52,211,153,.12)", "#5eead4",  "rgba(52,211,153,.3)"),
    5: ("rgba(100,116,139,.14)","#94a3b8",  "rgba(100,116,139,.25)"),
}

rows_html = ""
for p in recent:
    bg, fg, br = TRIAGE_BG[p["triage"]]
    border_left = "3px solid #ff3b5c" if p["triage"] == 1 else "3px solid transparent"
    status_bg   = "rgba(52,211,153,.12)"  if p["status"] == "In Treatment" else "rgba(255,214,10,.1)"
    status_fg   = "#5eead4"               if p["status"] == "In Treatment" else "#ffe033"
    status_br   = "rgba(52,211,153,.3)"   if p["status"] == "In Treatment" else "rgba(255,214,10,.25)"
    wait_str    = '<span style="color:#ff3b5c;font-weight:700;font-family:\'JetBrains Mono\',monospace;">STAT</span>' \
                  if p["triage"] == 1 else \
                  f'<span style="font-family:\'JetBrains Mono\',monospace;color:#94a3b8;">{p["wait_time"]} min</span>'
    rows_html += f"""
    <tr style="border-bottom:1px solid rgba(255,255,255,.04);
               border-left:{border_left};
               {'background:rgba(255,59,92,.04);' if p['triage']==1 else ''}">
      <td style="padding:11px 16px;font-family:'JetBrains Mono',monospace;
                 font-size:.8rem;font-weight:600;color:#00d4ff;">{p['id']}</td>
      <td style="padding:11px 16px;">
        <span style="background:{bg};color:{fg};border:1px solid {br};border-radius:6px;
                     padding:3px 9px;font-size:.65rem;font-weight:700;letter-spacing:.4px;
                     display:inline-flex;align-items:center;gap:4px;">
          <span style="width:5px;height:5px;border-radius:50%;background:{fg};display:inline-block;"></span>
          L{p['triage']} {p['triage_label']}
        </span>
      </td>
      <td style="padding:11px 16px;">{wait_str}</td>
      <td style="padding:11px 16px;color:#94a3b8;font-size:.82rem;">{p['department']}</td>
      <td style="padding:11px 16px;color:#64748b;font-size:.8rem;">{p['city']}</td>
      <td style="padding:11px 16px;font-family:'JetBrains Mono',monospace;
                 font-size:.75rem;color:#475569;">{p['arrival_time']}</td>
      <td style="padding:11px 16px;">
        <span style="background:{status_bg};color:{status_fg};border:1px solid {status_br};
                     border-radius:6px;padding:3px 9px;font-size:.65rem;font-weight:700;
                     letter-spacing:.4px;display:inline-flex;align-items:center;gap:4px;">
          <span style="width:5px;height:5px;border-radius:50%;background:{status_fg};
                       display:inline-block;"></span>
          {p['status']}
        </span>
      </td>
    </tr>"""

components.html(f"""
<!DOCTYPE html>
<html>
<head>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap" rel="stylesheet"/>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{ background: transparent; font-family: 'Inter', sans-serif; padding: 0 0 16px 0; }}
  ::-webkit-scrollbar {{ width: 5px; }}
  ::-webkit-scrollbar-track {{ background: transparent; }}
  ::-webkit-scrollbar-thumb {{ background: rgba(255,255,255,.1); border-radius: 3px; }}
  .wrap {{
    border: 1px solid rgba(255,255,255,.07);
    border-radius: 14px;
    overflow: hidden;
    background: #0d1426;
  }}
  .scroll {{ max-height: 420px; overflow-y: auto; }}
  table {{ width: 100%; border-collapse: collapse; font-size: .82rem; }}
  thead tr {{
    background: #080c18;
    border-bottom: 1px solid rgba(255,255,255,.07);
    position: sticky; top: 0;
  }}
  th {{
    padding: 12px 16px;
    text-align: left;
    font-size: .6rem;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    color: #475569;
    font-weight: 700;
    white-space: nowrap;
  }}
  tbody tr {{ border-bottom: 1px solid rgba(255,255,255,.04); }}
  tbody tr:hover {{ background: rgba(0,212,255,.03); }}
  td {{ padding: 11px 16px; color: #e2e8f0; vertical-align: middle; }}
</style>
</head>
<body>
<div class="wrap">
  <div class="scroll">
    <table>
      <thead>
        <tr>
          <th>Patient ID</th>
          <th>Triage Level</th>
          <th>Wait Time</th>
          <th>Department</th>
          <th>City</th>
          <th>Arrival</th>
          <th>Status</th>
        </tr>
      </thead>
      <tbody>
        {rows_html}
      </tbody>
    </table>
  </div>
</div>
</body>
</html>
""", height=440, scrolling=False)

# ════════════════════════════════════════════════════════════════
#  FOOTER
# ════════════════════════════════════════════════════════════════
st.markdown(f"""
<div style="border-top:1px solid rgba(255,255,255,.06);padding:14px 36px;
            display:flex;justify-content:space-between;align-items:center;
            background:rgba(6,10,20,.8);">
  <div style="display:flex;gap:12px;">
    <span style="background:rgba(52,211,153,.08);border:1px solid rgba(52,211,153,.2);
                 border-radius:6px;padding:3px 10px;font-size:.62rem;
                 color:#34d399;font-weight:600;">● System Operational</span>
    <span style="background:rgba(0,212,255,.06);border:1px solid rgba(0,212,255,.15);
                 border-radius:6px;padding:3px 10px;font-size:.62rem;
                 color:#00d4ff;font-weight:600;">● Simulated Data</span>
    <span style="background:rgba(167,139,250,.06);border:1px solid rgba(167,139,250,.15);
                 border-radius:6px;padding:3px 10px;font-size:.62rem;
                 color:#a78bfa;font-weight:600;">● Streamlit + Plotly</span>
  </div>
  <span style="font-size:.62rem;color:#1e293b;letter-spacing:.5px;">
      ER Command Center &nbsp;|&nbsp; Auto-refresh every 10s &nbsp;|&nbsp;
      {datetime.now().strftime('%d %b %Y, %H:%M:%S')}
  </span>
</div>
""", unsafe_allow_html=True)
