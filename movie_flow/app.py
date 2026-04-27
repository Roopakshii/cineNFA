"""
CineNFA — Movie Ticket Booking System
Streamlit Frontend with ε-NFA State Machine Backend

Run: streamlit run app.py
"""

import streamlit as st
import time
from datetime import datetime
import backend as db

# ─── PAGE CONFIG ─────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="CineNFA — Movie Booking",
    page_icon="🎬",
    layout="wide",
    initial_sidebar_state="collapsed",
)

# ─── GLOBAL CSS ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Sora:wght@300;400;500;600;700&family=JetBrains+Mono:wght@400;500;600&display=swap');

html, body, [class*="css"] {
    font-family: 'Sora', sans-serif !important;
}

/* Dark theme overrides */
.stApp { background-color: #0d0d12; color: #f0f0f8; }
section[data-testid="stSidebar"] { background: #11111c; }

/* Hide default streamlit chrome */
#MainMenu, footer, header { visibility: hidden; }
.block-container { padding-top: 1rem; padding-bottom: 2rem; max-width: 1100px; }

/* ── NAV BAR ── */
.cinebar {
    background: rgba(13,13,18,0.97);
    border-bottom: 1px solid #2a2a3d;
    padding: 14px 0 12px;
    margin-bottom: 28px;
    display: flex;
    align-items: center;
    gap: 20px;
    flex-wrap: wrap;
}
.cinebar-logo {
    display: flex; align-items: center; gap: 10px;
    font-size: 1.25rem; font-weight: 700; color: #f0f0f8;
    text-decoration: none;
}
.cinebar-logo-icon {
    width: 36px; height: 36px;
    background: #e8a020;
    border-radius: 9px;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.1rem;
}
.flow-steps {
    display: flex; align-items: center; gap: 6px;
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.68rem;
    flex-wrap: wrap;
}
.fs {
    padding: 5px 12px; border-radius: 100px;
    border: 1px solid #2a2a3d;
    color: #4a4a68; background: #14141e;
    white-space: nowrap;
}
.fs.active  { border-color: #e8a020; color: #e8a020; background: rgba(232,160,32,.1); }
.fs.done    { border-color: #22c55e; color: #22c55e; background: rgba(34,197,94,.08); }
.fs.epsilon { border-color: #ef4444; color: #ef4444; background: rgba(239,68,68,.08); }
.fa { color: #4a4a68; font-size: 0.65rem; }

/* ── TIMER TOP BAR ── */
.timer-bar {
    background: #14141e;
    border: 2px solid #e8a020;
    border-radius: 12px;
    padding: 14px 24px;
    text-align: center;
    margin-bottom: 20px;
}
.timer-bar.danger { border-color: #ef4444; background: rgba(239,68,68,0.05); }
.timer-label {
    font-family: 'JetBrains Mono', monospace;
    font-size: 0.65rem; color: #8888a8;
    letter-spacing: 2px; margin-bottom: 4px;
}
.timer-value {
    font-family: 'JetBrains Mono', monospace;
    font-size: 2.8rem; font-weight: 700;
    color: #e8a020; letter-spacing: 6px; line-height: 1;
}
.timer-value.danger { color: #ef4444; }
.timer-sub { font-family: 'JetBrains Mono', monospace; font-size: 0.62rem; color: #4a4a68; margin-top: 4px; }

/* ── HERO ── */
.hero-wrap { text-align: center; padding: 20px 0 36px; }
.hero-eyebrow {
    display: inline-flex; align-items: center; gap: 6px;
    font-family: 'JetBrains Mono', monospace; font-size: 0.7rem;
    color: #e8a020; background: rgba(232,160,32,.1);
    border: 1px solid rgba(232,160,32,.25);
    padding: 5px 14px; border-radius: 100px; margin-bottom: 18px;
    letter-spacing: 0.5px;
}
.hero-title {
    font-size: 3rem; font-weight: 700; letter-spacing: -1px;
    line-height: 1.1; margin-bottom: 12px; color: #f0f0f8;
}
.hero-title span { color: #e8a020; }
.hero-sub { color: #8888a8; font-size: 0.95rem; line-height: 1.65; max-width: 480px; margin: 0 auto; }

/* ── NFA BANNER ── */
.nfa-banner {
    background: #14141e; border: 1px solid #2a2a3d;
    border-radius: 12px; padding: 16px 24px;
    display: flex; align-items: center; gap: 8px;
    flex-wrap: wrap; margin: 24px 0 40px;
    font-family: 'JetBrains Mono', monospace; font-size: 0.7rem;
}
.nfa-lbl { color: #4a4a68; font-size: 0.62rem; letter-spacing: 1.5px; margin-right: 8px; }
.n0 { padding: 5px 12px; border-radius: 100px; border: 1px solid rgba(59,130,246,.5); color: #3b82f6; background: rgba(59,130,246,.08); }
.n1 { padding: 5px 12px; border-radius: 100px; border: 1px solid rgba(232,160,32,.5); color: #e8a020; background: rgba(232,160,32,.1); }
.n2 { padding: 5px 12px; border-radius: 100px; border: 1px solid rgba(34,197,94,.5); color: #22c55e; background: rgba(34,197,94,.08); }
.n3 { padding: 5px 12px; border-radius: 100px; border: 1px solid rgba(239,68,68,.5); color: #ef4444; background: rgba(239,68,68,.08); }
.narr { color: #4a4a68; }
.neps { color: #ef4444; font-weight: 600; }

/* ── MOVIE CARD ── */
.movie-card {
    background: #14141e;
    border: 1px solid #2a2a3d;
    border-radius: 14px;
    padding: 20px;
    height: 100%;
    transition: border-color 0.2s;
    cursor: pointer;
}
.mc-emoji { font-size: 3rem; margin-bottom: 12px; display: block; }
.mc-tags { display: flex; align-items: center; gap: 6px; margin-bottom: 8px; }
.mc-genre { font-size: 0.65rem; color: #4a4a68; font-family: 'JetBrains Mono', monospace; letter-spacing: 0.3px; }
.mc-rating { font-size: 0.68rem; color: #e8a020; font-family: 'JetBrains Mono', monospace; margin-left: auto; }
.mc-title { font-size: 1.1rem; font-weight: 600; margin-bottom: 14px; color: #f0f0f8; }
.mc-price { font-size: 1rem; font-weight: 700; color: #e8a020; font-family: 'JetBrains Mono', monospace; margin-bottom: 4px; }
.mc-duration { font-size: 0.72rem; color: #8888a8; }

/* ── SECTION HEADER ── */
.sec-hdr { font-size: 1.25rem; font-weight: 600; color: #f0f0f8; margin-bottom: 16px; display: flex; align-items: center; gap: 8px; }

/* ── SEAT GRID ── */
.seat-screen-bar {
    height: 4px; border-radius: 4px; max-width: 500px; margin: 0 auto 6px;
    background: linear-gradient(90deg, transparent, #e8a020, #fff, #e8a020, transparent);
    box-shadow: 0 0 20px rgba(232,160,32,0.4);
}
.seat-screen-lbl {
    text-align: center; font-family: 'JetBrains Mono', monospace;
    font-size: 0.6rem; color: #4a4a68; letter-spacing: 4px; margin-bottom: 24px;
}
.seat-legend { display: flex; gap: 20px; flex-wrap: wrap; margin: 16px 0; }
.sl-item { display: flex; align-items: center; gap: 7px; font-size: 0.78rem; color: #8888a8; }
.sl-box { width: 18px; height: 16px; border-radius: 3px; border: 1.5px solid; }

/* ── SUMMARY BOX ── */
.sum-box {
    background: #14141e; border: 1px solid #2a2a3d;
    border-radius: 12px; padding: 18px 20px; margin: 16px 0;
}
.sum-row {
    display: flex; justify-content: space-between;
    padding: 8px 0; font-size: 0.85rem; color: #8888a8;
    border-bottom: 1px solid #1a1a28;
}
.sum-row:last-child { border: none; color: #f0f0f8; font-weight: 600; }
.sum-row .val { color: #f0f0f8; font-family: 'JetBrains Mono', monospace; }
.sum-row:last-child .val { color: #e8a020; font-size: 1.1rem; }

/* ── TICKET CARD ── */
.ticket-card {
    background: #14141e; border: 1px solid #2a2a3d;
    border-radius: 14px; overflow: hidden; margin-bottom: 16px;
}
.tc-top {
    padding: 18px 20px; border-bottom: 1px solid #1a1a28;
    display: flex; align-items: center; gap: 14px;
}
.tc-emoji { font-size: 2rem; }
.tc-title { font-size: 1rem; font-weight: 600; color: #f0f0f8; }
.tc-genre { font-size: 0.78rem; color: #8888a8; }
.tc-body { padding: 0 20px; }
.tc-row {
    display: flex; justify-content: space-between; align-items: center;
    padding: 10px 0; border-bottom: 1px dashed #1a1a28;
    font-size: 0.82rem;
}
.tc-row:last-child { border: none; }
.tc-key { color: #4a4a68; font-family: 'JetBrains Mono', monospace; font-size: 0.66rem; letter-spacing: 0.3px; }
.tc-val { color: #f0f0f8; font-family: 'JetBrains Mono', monospace; font-weight: 500; }
.tc-val.seats { color: #3b82f6; }
.tc-val.amount { color: #e8a020; font-size: 1.05rem; }
.tc-footer {
    background: #111120; border-top: 1px solid #1a1a28;
    padding: 12px 20px; display: flex; justify-content: space-between; align-items: center;
}
.bk-id { font-family: 'JetBrains Mono', monospace; font-size: 0.7rem; color: #8888a8; }
.bk-id span { color: #e8a020; font-size: 0.78rem; }
.confirmed-badge {
    display: inline-flex; align-items: center; gap: 5px;
    font-family: 'JetBrains Mono', monospace; font-size: 0.7rem;
    color: #22c55e; background: rgba(34,197,94,.1);
    border: 1px solid rgba(34,197,94,.3);
    padding: 3px 10px; border-radius: 100px;
}

/* ── STATE HISTORY ── */
.sh-wrap {
    background: #14141e; border: 1px solid #2a2a3d;
    border-radius: 12px; padding: 18px 20px;
}
.sh-title { font-family: 'JetBrains Mono', monospace; font-size: 0.62rem; color: #4a4a68; letter-spacing: 2px; margin-bottom: 14px; }
.sh-item { display: flex; gap: 10px; padding: 7px 0; border-bottom: 1px solid #1a1a28; }
.sh-item:last-child { border: none; }
.sh-dot { width: 8px; height: 8px; border-radius: 50%; background: #e8a020; margin-top: 4px; flex-shrink: 0; }
.sh-dot.eps { background: #ef4444; }
.sh-text { font-family: 'JetBrains Mono', monospace; font-size: 0.72rem; color: #8888a8; line-height: 1.55; }
.sh-text strong { color: #f0f0f8; }
.sh-eps { font-family: 'JetBrains Mono', monospace; font-size: 0.6rem; background: rgba(239,68,68,.12); border: 1px solid rgba(239,68,68,.3); color: #ef4444; padding: 1px 6px; border-radius: 4px; margin-left: 6px; }
.sh-time { font-size: 0.6rem; color: #4a4a68; }

/* ── EPS EXPLAINER ── */
.eps-box {
    background: rgba(239,68,68,0.05); border: 1px solid rgba(239,68,68,0.2);
    border-radius: 12px; padding: 20px; margin-bottom: 16px;
}
.eps-title { font-family: 'JetBrains Mono', monospace; font-size: 0.62rem; color: #ef4444; letter-spacing: 2px; margin-bottom: 12px; }
.eps-flow { display: flex; align-items: center; gap: 8px; flex-wrap: wrap; margin-bottom: 12px; }
.eps-chip { font-family: 'JetBrains Mono', monospace; font-size: 0.7rem; background: #14141e; border: 1px solid #2a2a3d; padding: 4px 10px; border-radius: 6px; color: #8888a8; }
.eps-arrow { color: #ef4444; font-size: 0.85rem; font-weight: 700; }
.eps-tag { font-family: 'JetBrains Mono', monospace; font-size: 0.66rem; background: rgba(239,68,68,.12); border: 1px solid rgba(239,68,68,.35); color: #ef4444; padding: 3px 8px; border-radius: 6px; }
.eps-desc { font-family: 'JetBrains Mono', monospace; font-size: 0.72rem; color: #4a4a68; line-height: 1.65; }

/* Streamlit overrides */
div[data-testid="stButton"] > button {
    background: #e8a020 !important; color: #000 !important;
    font-weight: 700 !important; border: none !important;
    border-radius: 9px !important; padding: 0.6rem 1.4rem !important;
    font-family: 'Sora', sans-serif !important;
    font-size: 0.9rem !important;
    transition: all 0.2s !important;
}
div[data-testid="stButton"] > button:hover { background: #f5b845 !important; }
div[data-testid="stButton"] > button:disabled { opacity: 0.35 !important; }

div[data-testid="stSelectbox"] label,
div[data-testid="stRadio"] label,
div[data-testid="stTextInput"] label { color: #8888a8 !important; font-size: 0.8rem !important; font-family: 'JetBrains Mono', monospace !important; letter-spacing: 0.5px !important; }

div[data-testid="stSelectbox"] div[data-baseweb="select"] > div,
div[data-testid="stTextInput"] input {
    background: #1a1a28 !important; border-color: #2a2a3d !important;
    color: #f0f0f8 !important; border-radius: 8px !important;
    font-family: 'Sora', sans-serif !important;
}
div[data-testid="stTextInput"] input:focus { border-color: #e8a020 !important; box-shadow: none !important; }

div[data-testid="stRadio"] div[role="radiogroup"] label { color: #f0f0f8 !important; }

div[data-testid="stSuccess"] { background: rgba(34,197,94,.1) !important; border-color: rgba(34,197,94,.3) !important; color: #22c55e !important; }
div[data-testid="stError"]   { background: rgba(239,68,68,.1) !important; border-color: rgba(239,68,68,.3) !important; color: #ef4444 !important; }
div[data-testid="stWarning"] { background: rgba(232,160,32,.08) !important; border-color: rgba(232,160,32,.3) !important; color: #e8a020 !important; }

div[data-testid="stMetric"] {
    background: #14141e !important; border-radius: 10px !important;
    border: 1px solid #2a2a3d !important; padding: 14px 16px !important;
}
div[data-testid="stMetric"] label { color: #8888a8 !important; font-size: 0.72rem !important; }
div[data-testid="stMetric"] [data-testid="stMetricValue"] { color: #f0f0f8 !important; font-size: 1.4rem !important; font-weight: 700 !important; }

div[data-testid="column"] { padding: 0 8px !important; }

hr { border-color: #2a2a3d !important; margin: 24px 0 !important; }
</style>
""", unsafe_allow_html=True)


# ─── SESSION STATE INIT ───────────────────────────────────────────────────────
def _init():
    defaults = {
        "page": "home",           # home | seats | payment | confirmed | failed
        "selected_movie": None,
        "selected_time": None,
        "selected_seats": [],
        "session_id": None,
        "expires_at": None,
        "booking_result": None,
        "last_movie_id": None,
        "last_time": None,
        "failed_history": [],
    }
    for k, v in defaults.items():
        if k not in st.session_state:
            st.session_state[k] = v

_init()


# ─── HELPERS ─────────────────────────────────────────────────────────────────
def nav_to(page):
    st.session_state.page = page
    st.rerun()


def get_step_class(step, current_page):
    order = ["home", "seats", "payment", "confirmed", "failed"]
    step_map = {"home": 0, "seats": 1, "payment": 2, "confirmed": 3, "failed": 4}
    ci = step_map.get(current_page, 0)
    si = step_map.get(step, 0)
    if step == "failed" and current_page == "failed":
        return "epsilon"
    if si < ci:
        return "done"
    if si == ci:
        return "active"
    return ""


def render_nav():
    page = st.session_state.page
    steps = [
        ("home",      "Q0 Browse"),
        ("seats",     "Q1 Select"),
        ("payment",   "Q2 Pay"),
        ("confirmed", "Q3 Confirmed"),
        ("failed",    "Q4 Timeout (ε)"),
    ]
    chips = []
    for i, (s, lbl) in enumerate(steps):
        cls = get_step_class(s, page)
        chips.append(f'<span class="fs {cls}">{lbl}</span>')
        if i < len(steps) - 1:
            chips.append('<span class="fa">→</span>')

    st.markdown(f"""
    <div class="cinebar">
      <div class="cinebar-logo">
        <div class="cinebar-logo-icon">🎬</div>
        <span>CineBook</span>
      </div>
      <div class="flow-steps">{"".join(chips)}</div>
    </div>
    """, unsafe_allow_html=True)


def render_timer():
    if st.session_state.expires_at is None:
        return
    remaining = max(0.0, st.session_state.expires_at - time.time())
    secs = int(remaining)
    m, s = secs // 60, secs % 60
    fmt = f"{m:02d}:{s:02d}"
    danger = remaining < 15
    cls = "timer-bar danger" if danger else "timer-bar"
    val_cls = "timer-value danger" if danger else "timer-value"
    st.markdown(f"""
    <div class="{cls}">
      <div class="timer-label">⏱ PAYMENT WINDOW — SEATS LOCKED</div>
      <div class="{val_cls}">{fmt}</div>
      <div class="timer-sub">ε-TRANSITION FIRES ON TIMEOUT → SEATS AUTO-RELEASED</div>
    </div>
    """, unsafe_allow_html=True)


def render_state_history(history):
    if not history:
        return
    items = []
    for h in history:
        eps_cls = " eps" if h.get("is_epsilon") else ""
        eps_badge = '<span class="sh-eps">ε-TRANSITION</span>' if h.get("is_epsilon") else ""
        note = f" <span style='color:#4a4a68'>— {h['note']}</span>" if h.get("note") else ""
        ts = h.get("timestamp", "")[:19].replace("T", " ")
        items.append(f"""
        <div class="sh-item">
          <div class="sh-dot{eps_cls}"></div>
          <div class="sh-text">
            <strong>{h['from']}</strong> → {h['event']} → <strong>{h['to']}</strong>
            {eps_badge}{note}
            <div class="sh-time">{ts}</div>
          </div>
        </div>""")
    st.markdown(f"""
    <div class="sh-wrap">
      <div class="sh-title">ε-NFA STATE TRANSITION HISTORY</div>
      {"".join(items)}
    </div>
    """, unsafe_allow_html=True)


# ─── PAGE: HOME ──────────────────────────────────────────────────────────────
def page_home():
    render_nav()

    # Hero
    st.markdown("""
    <div class="hero-wrap">
      <div class="hero-eyebrow">🔬 ε-NFA WORKFLOW ENGINE · THEORY OF COMPUTATION</div>
      <div class="hero-title">Book Your<br><span>Perfect Seat</span></div>
      <div class="hero-sub">A state-machine powered cinema booking system. Epsilon transitions model automatic timeout events when payment windows expire.</div>
    </div>
    """, unsafe_allow_html=True)

    # NFA Diagram
    st.markdown("""
    <div class="nfa-banner">
      <span class="nfa-lbl">FINITE AUTOMATA · BOOKING FLOW</span>
      <span class="n0">Q0 Browse</span>
      <span class="narr">→</span>
      <span class="n1">Q1 Seats Locked</span>
      <span class="narr">→</span>
      <span class="n2">Q2 Payment</span>
      <span class="narr">→</span>
      <span class="n2">Q3 Confirmed ✓</span>
      <span style="color:#4a4a68;margin:0 6px">|</span>
      <span class="neps">ε(timeout 60s)</span>
      <span class="narr">→</span>
      <span class="n3">Q4 Seats Released</span>
    </div>
    """, unsafe_allow_html=True)

    # Movies
    st.markdown('<div class="sec-hdr">🎞 Now Showing</div>', unsafe_allow_html=True)
    movies = db.get_movies()
    ratings = [8.9, 8.4, 8.3, 9.0, 7.9, 8.7]

    rows = [movies[i:i+3] for i in range(0, len(movies), 3)]
    for row in rows:
        cols = st.columns(len(row))
        for col, movie, rating in zip(cols, row, ratings[movies.index(row[0]):]):
            with col:
                st.markdown(f"""
                <div class="movie-card">
                  <span class="mc-emoji">{movie['emoji']}</span>
                  <div class="mc-tags">
                    <span class="mc-genre">{movie['genre'].split('/')[0].strip().upper()} · {movie['duration']}</span>
                    <span class="mc-rating">★ {ratings[movies.index(movie)]}</span>
                  </div>
                  <div class="mc-title">{movie['title']}</div>
                  <div class="mc-price">₹{movie['price']}<span style="font-size:.65rem;color:#8888a8"> /seat</span></div>
                  <div class="mc-duration">{movie['rating']}</div>
                </div>
                """, unsafe_allow_html=True)
                st.markdown("")

                time_choice = st.selectbox(
                    "Show Time",
                    movie["times"],
                    key=f"time_{movie['id']}",
                    label_visibility="collapsed"
                )
                if st.button("Book Now →", key=f"book_{movie['id']}"):
                    st.session_state.selected_movie = movie
                    st.session_state.selected_time = time_choice
                    st.session_state.selected_seats = []
                    nav_to("seats")


# ─── PAGE: SEATS ─────────────────────────────────────────────────────────────
def page_seats():
    render_nav()

    movie = st.session_state.selected_movie
    show_time = st.session_state.selected_time

    if not movie:
        nav_to("home")
        return

    # Back
    if st.button("← Back to Movies"):
        nav_to("home")

    # Movie banner
    col1, col2 = st.columns([1, 6])
    with col1:
        st.markdown(f'<div style="font-size:3rem;text-align:center">{movie["emoji"]}</div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f"""
        <div style="padding:8px 0">
          <div style="font-size:1.1rem;font-weight:600;color:#f0f0f8">{movie['title']}</div>
          <div style="font-size:0.8rem;color:#8888a8">{movie['genre']} · {show_time} · ₹{movie['price']}/seat</div>
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    # Screen
    st.markdown("""
    <div class="seat-screen-bar"></div>
    <div class="seat-screen-lbl">S C R E E N</div>
    """, unsafe_allow_html=True)

    # Get seat statuses
    seat_status = db.get_seat_status(movie["id"], show_time)
    booked = set(seat_status["booked"])
    locked = set(seat_status["locked"])
    selected = set(st.session_state.selected_seats)

    ROWS = list("ABCDEFGH")
    COLS = 12

    # Render seat grid using columns
    for row in ROWS:
        seat_cols = st.columns([0.4] + [1]*6 + [0.3] + [1]*6)
        seat_cols[0].markdown(
            f'<div style="text-align:center;font-family:\'JetBrains Mono\',monospace;font-size:0.65rem;color:#4a4a68;padding-top:8px">{row}</div>',
            unsafe_allow_html=True
        )
        for i in range(COLS):
            seat_id = f"{row}{i+1}"
            col_idx = i + 1 if i < 6 else i + 2  # aisle gap

            is_booked = seat_id in booked
            is_locked = seat_id in locked
            is_selected = seat_id in selected

            if is_booked:
                seat_cols[col_idx].markdown(
                    f'<div style="width:100%;height:32px;background:#160d0d;border:1.5px solid #3a1515;border-radius:5px 5px 3px 3px;display:flex;align-items:center;justify-content:center;font-size:0.6rem;color:#3a1515;font-family:\'JetBrains Mono\',monospace;cursor:not-allowed">✕</div>',
                    unsafe_allow_html=True
                )
            elif is_locked:
                seat_cols[col_idx].markdown(
                    f'<div style="width:100%;height:32px;background:#161208;border:1.5px solid #3a3010;border-radius:5px 5px 3px 3px;display:flex;align-items:center;justify-content:center;font-size:0.65rem;cursor:not-allowed">⌛</div>',
                    unsafe_allow_html=True
                )
            else:
                bg = "rgba(59,130,246,0.2)" if is_selected else "#111a11"
                bc = "#3b82f6" if is_selected else "#2a3a2a"
                label = f"✓{i+1}" if is_selected else str(i+1)
                if seat_cols[col_idx].button(
                    label,
                    key=f"seat_{seat_id}",
                    help=f"Seat {seat_id} {'(selected)' if is_selected else ''}",
                ):
                    if seat_id in st.session_state.selected_seats:
                        st.session_state.selected_seats.remove(seat_id)
                    else:
                        if len(st.session_state.selected_seats) < 10:
                            st.session_state.selected_seats.append(seat_id)
                        else:
                            st.warning("Maximum 10 seats allowed")
                    st.rerun()

    # Legend
    st.markdown("""
    <div class="seat-legend">
      <div class="sl-item"><div class="sl-box" style="background:#111a11;border-color:#2a3a2a"></div> Available</div>
      <div class="sl-item"><div class="sl-box" style="background:rgba(59,130,246,0.2);border-color:#3b82f6"></div> Selected</div>
      <div class="sl-item"><div class="sl-box" style="background:#160d0d;border-color:#3a1515"></div> Booked</div>
      <div class="sl-item"><div class="sl-box" style="background:#161208;border-color:#3a3010"></div> Locked</div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("---")

    # Summary
    cnt = len(st.session_state.selected_seats)
    total = cnt * movie["price"]
    conv = round(total * 0.02)

    c1, c2, c3 = st.columns(3)
    c1.metric("Selected Seats", f"{cnt} seat{'s' if cnt != 1 else ''}")
    c2.metric("Seats", ", ".join(st.session_state.selected_seats) if cnt else "—")
    c3.metric("Total", f"₹{total}" if cnt else "₹0")

    st.markdown("")
    if st.button(
        f"🔒  Lock Seats & Proceed to Payment →",
        disabled=(cnt == 0),
    ):
        with st.spinner("Locking seats..."):
            result = db.create_session(
                movie["id"], show_time, st.session_state.selected_seats
            )
        if "error" in result:
            st.error(f"❌ {result['error']}")
            st.rerun()
        else:
            sess = result["session"]
            st.session_state.session_id = sess["session_id"]
            st.session_state.expires_at = sess["expires_at"]
            st.session_state.last_movie_id = movie["id"]
            st.session_state.last_time = show_time
            nav_to("payment")


# ─── PAGE: PAYMENT ───────────────────────────────────────────────────────────
def page_payment():
    render_nav()

    # Check timeout
    session_id = st.session_state.session_id
    if session_id:
        status = db.get_session_status(session_id)
        if status.get("epsilon_fired") or status.get("state") == db.State.SEATS_RELEASED:
            st.session_state.failed_history = status.get("state_history", [])
            st.session_state.expires_at = None
            nav_to("failed")
            return

    movie = st.session_state.selected_movie
    seats = st.session_state.selected_seats
    show_time = st.session_state.selected_time

    if st.button("← Back to Seats"):
        st.session_state.expires_at = None
        st.session_state.session_id = None
        nav_to("seats")

    # Timer
    render_timer()

    st.markdown("")

    # Layout
    left, right = st.columns([1.1, 1])

    with left:
        # Circular timer visual
        remaining = max(0.0, (st.session_state.expires_at or time.time()) - time.time())
        secs = int(remaining)
        m_t, s_t = secs // 60, secs % 60
        pct = remaining / db.EPSILON_TIMEOUT_SECONDS
        danger = remaining < 15
        color = "#ef4444" if danger else "#e8a020"
        circumference = 2 * 3.14159 * 52
        offset = circumference * (1 - pct)

        st.markdown(f"""
        <div style="text-align:center;margin-bottom:20px">
          <svg width="140" height="140" viewBox="0 0 120 120">
            <circle cx="60" cy="60" r="52" fill="none" stroke="#1a1a28" stroke-width="7"/>
            <circle cx="60" cy="60" r="52" fill="none" stroke="{color}" stroke-width="7"
              stroke-linecap="round"
              stroke-dasharray="{circumference:.1f}"
              stroke-dashoffset="{offset:.1f}"
              transform="rotate(-90 60 60)"/>
          </svg>
          <div style="margin-top:-8px">
            <div style="font-family:'JetBrains Mono',monospace;font-size:2rem;font-weight:700;color:{color};letter-spacing:4px">{m_t:02d}:{s_t:02d}</div>
            <div style="font-family:'JetBrains Mono',monospace;font-size:0.62rem;color:#4a4a68;margin-top:4px">ε-transition triggers on timeout → Q4</div>
          </div>
        </div>
        """, unsafe_allow_html=True)

        # Booking summary
        total_base = len(seats) * movie["price"]
        conv = round(total_base * 0.02)
        grand = total_base + conv

        st.markdown(f"""
        <div class="sum-box">
          <div style="font-size:0.95rem;font-weight:600;color:#f0f0f8;margin-bottom:12px">Booking Summary</div>
          <div class="sum-row"><span>Movie</span><span class="val">{movie['title']}</span></div>
          <div class="sum-row"><span>Show</span><span class="val">{show_time}</span></div>
          <div class="sum-row"><span>Seats</span><span class="val">{', '.join(seats)}</span></div>
          <div class="sum-row"><span>Price</span><span class="val">{len(seats)} × ₹{movie['price']}</span></div>
          <div class="sum-row"><span>Convenience Fee</span><span class="val">₹{conv}</span></div>
          <div class="sum-row"><span>Total Payable</span><span class="val">₹{grand}</span></div>
        </div>
        """, unsafe_allow_html=True)

    with right:
        st.markdown('<div style="font-size:0.95rem;font-weight:600;color:#f0f0f8;margin-bottom:16px">Choose Payment Method</div>', unsafe_allow_html=True)

        method = st.radio(
            "Payment Method",
            ["📱 UPI", "📷 UPI QR Scanner", "💳 Credit / Debit Card", "🏦 Net Banking", "👛 Wallet"],
            label_visibility="collapsed"
        )

        st.markdown("")

        # ── UPI ──
        if method == "📱 UPI":
            st.markdown('<div style="font-family:\'JetBrains Mono\',monospace;font-size:0.68rem;color:#8888a8;margin-bottom:6px">YOUR UPI ID</div>', unsafe_allow_html=True)
            upi_id = st.text_input("UPI ID", placeholder="yourname@upi", label_visibility="collapsed")
            pay_btn = st.button("Pay ₹{:,} →".format(grand))
            if pay_btn:
                _do_payment("upi", session_id)

        # ── UPI QR ──
        elif method == "📷 UPI QR Scanner":
            st.markdown(f"""
            <div style="text-align:center;padding:10px 0">
              <div style="background:#fff;display:inline-block;padding:12px;border-radius:12px;margin-bottom:10px">
                <svg width="150" height="150" viewBox="0 0 120 120" xmlns="http://www.w3.org/2000/svg">
                  <rect fill="#fff" width="120" height="120"/>
                  <rect fill="#000" x="6" y="6" width="34" height="34"/>
                  <rect fill="#fff" x="10" y="10" width="26" height="26"/>
                  <rect fill="#000" x="14" y="14" width="18" height="18"/>
                  <rect fill="#000" x="80" y="6" width="34" height="34"/>
                  <rect fill="#fff" x="84" y="10" width="26" height="26"/>
                  <rect fill="#000" x="88" y="14" width="18" height="18"/>
                  <rect fill="#000" x="6" y="80" width="34" height="34"/>
                  <rect fill="#fff" x="10" y="84" width="26" height="26"/>
                  <rect fill="#000" x="14" y="88" width="18" height="18"/>
                  <rect fill="#000" x="48" y="6" width="6" height="6"/><rect fill="#000" x="58" y="6" width="6" height="6"/>
                  <rect fill="#000" x="68" y="6" width="6" height="6"/><rect fill="#000" x="46" y="14" width="6" height="6"/>
                  <rect fill="#000" x="60" y="14" width="6" height="6"/><rect fill="#000" x="70" y="14" width="6" height="6"/>
                  <rect fill="#000" x="50" y="24" width="6" height="6"/><rect fill="#000" x="64" y="24" width="6" height="6"/>
                  <rect fill="#000" x="46" y="46" width="6" height="6"/><rect fill="#000" x="56" y="46" width="6" height="6"/>
                  <rect fill="#000" x="66" y="46" width="6" height="6"/><rect fill="#000" x="76" y="46" width="6" height="6"/>
                  <rect fill="#000" x="86" y="46" width="6" height="6"/><rect fill="#000" x="96" y="46" width="6" height="6"/>
                  <rect fill="#000" x="106" y="46" width="6" height="6"/><rect fill="#000" x="48" y="56" width="6" height="6"/>
                  <rect fill="#000" x="62" y="56" width="6" height="6"/><rect fill="#000" x="76" y="56" width="6" height="6"/>
                  <rect fill="#000" x="90" y="56" width="6" height="6"/><rect fill="#000" x="104" y="56" width="6" height="6"/>
                  <rect fill="#000" x="50" y="66" width="6" height="6"/><rect fill="#000" x="66" y="66" width="6" height="6"/>
                  <rect fill="#000" x="80" y="66" width="6" height="6"/><rect fill="#000" x="94" y="66" width="6" height="6"/>
                  <rect fill="#000" x="108" y="66" width="6" height="6"/><rect fill="#000" x="46" y="76" width="6" height="6"/>
                  <rect fill="#000" x="60" y="76" width="6" height="6"/><rect fill="#000" x="74" y="76" width="6" height="6"/>
                  <rect fill="#000" x="88" y="76" width="6" height="6"/><rect fill="#000" x="102" y="76" width="6" height="6"/>
                  <rect fill="#000" x="48" y="86" width="6" height="6"/><rect fill="#000" x="64" y="86" width="6" height="6"/>
                  <rect fill="#000" x="78" y="86" width="6" height="6"/><rect fill="#000" x="92" y="86" width="6" height="6"/>
                  <rect fill="#000" x="106" y="86" width="6" height="6"/><rect fill="#000" x="46" y="96" width="6" height="6"/>
                  <rect fill="#000" x="60" y="96" width="6" height="6"/><rect fill="#000" x="72" y="96" width="6" height="6"/>
                  <rect fill="#000" x="86" y="96" width="6" height="6"/><rect fill="#000" x="100" y="96" width="6" height="6"/>
                </svg>
              </div>
              <div style="font-family:'JetBrains Mono',monospace;font-size:0.75rem;color:#e8a020;background:rgba(232,160,32,.1);border:1px solid rgba(232,160,32,.25);padding:5px 16px;border-radius:100px;display:inline-block;margin-bottom:6px">₹{grand:,}</div>
              <div style="font-family:'JetBrains Mono',monospace;font-size:0.7rem;color:#8888a8">cinenfa@upi</div>
            </div>
            """, unsafe_allow_html=True)
            if st.button("✅  I've Scanned & Paid →"):
                _do_payment("upi_qr", session_id)

        # ── CARD ──
        elif method == "💳 Credit / Debit Card":
            card_num = st.text_input("Card Number", placeholder="1234 5678 9012 3456", max_chars=19)
            card_name = st.text_input("Name on Card", placeholder="Full name")
            c1, c2 = st.columns(2)
            with c1: expiry = st.text_input("Expiry (MM/YY)", placeholder="MM/YY", max_chars=5)
            with c2: cvv = st.text_input("CVV", placeholder="•••", max_chars=3, type="password")
            if st.button("Pay ₹{:,} →".format(grand)):
                _do_payment("card", session_id)

        # ── NET BANKING ──
        elif method == "🏦 Net Banking":
            bank = st.selectbox("Select Bank", ["State Bank of India", "HDFC Bank", "ICICI Bank", "Axis Bank", "Kotak Mahindra Bank", "Punjab National Bank"])
            if st.button("Proceed to Bank →"):
                _do_payment("netbanking", session_id)

        # ── WALLET ──
        elif method == "👛 Wallet":
            wallet = st.radio("Select Wallet", ["📦 Paytm", "📲 PhonePe", "🌊 Amazon Pay", "🌐 MobiKwik"], label_visibility="collapsed")
            if st.button("Pay via Wallet →"):
                _do_payment("wallet", session_id)

        st.markdown('<div style="font-size:0.7rem;color:#4a4a68;text-align:center;margin-top:10px">⚠ This is a demo — no real transaction occurs</div>', unsafe_allow_html=True)

    # Auto-refresh every second while on payment page
    time.sleep(0.5)
    st.rerun()


def _do_payment(method: str, session_id: str):
    with st.spinner("Processing payment..."):
        time.sleep(1.2)
        result = db.process_payment(session_id, method)

    if result.get("ok"):
        st.session_state.booking_result = result
        st.session_state.expires_at = None
        nav_to("confirmed")
    elif result.get("expired"):
        st.session_state.expires_at = None
        sess = db.get_session(session_id)
        st.session_state.failed_history = sess.get("state_history", []) if sess else []
        nav_to("failed")
    else:
        st.error(f"❌ {result.get('error', 'Payment failed')}")


# ─── PAGE: CONFIRMED ─────────────────────────────────────────────────────────
def page_confirmed():
    render_nav()

    result = st.session_state.booking_result
    movie = st.session_state.selected_movie

    if not result or not movie:
        nav_to("home")
        return

    # Success header
    st.markdown(f"""
    <div style="text-align:center;padding:20px 0 32px">
      <div style="width:80px;height:80px;background:rgba(34,197,94,.1);border:2px solid #22c55e;
          border-radius:50%;display:flex;align-items:center;justify-content:center;
          font-size:2rem;margin:0 auto 16px">✓</div>
      <div style="font-size:2rem;font-weight:700;color:#f0f0f8;margin-bottom:6px">Booking Confirmed!</div>
      <div style="color:#8888a8;font-size:0.9rem">Your tickets are ready</div>
    </div>
    """, unsafe_allow_html=True)

    seats = result.get("seats", [])
    total = result.get("total_amount", 0)
    conv = round(total * 0.02)
    grand = total + conv

    st.markdown(f"""
    <div class="ticket-card">
      <div class="tc-top">
        <div class="tc-emoji">{movie['emoji']}</div>
        <div>
          <div class="tc-title">{result.get('movie_title', movie['title'])}</div>
          <div class="tc-genre">{movie['genre']}</div>
        </div>
      </div>
      <div class="tc-body">
        <div class="tc-row"><span class="tc-key">SHOW TIME</span><span class="tc-val">{result.get('show_time','')}</span></div>
        <div class="tc-row"><span class="tc-key">SEATS</span><span class="tc-val seats">{' · '.join(seats)}</span></div>
        <div class="tc-row"><span class="tc-key">AMOUNT PAID</span><span class="tc-val amount">₹{grand:,}</span></div>
        <div class="tc-row"><span class="tc-key">PAYMENT METHOD</span><span class="tc-val">{result.get('payment_method', 'UPI').upper()}</span></div>
      </div>
      <div class="tc-footer">
        <div class="bk-id">BOOKING ID<br><span>{result.get('transaction_id','')}</span></div>
        <div class="confirmed-badge">● CONFIRMED</div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("")
    if st.button("🏠  Book Another Movie"):
        st.session_state.booking_result = None
        st.session_state.selected_movie = None
        st.session_state.selected_seats = []
        nav_to("home")


# ─── PAGE: FAILED ────────────────────────────────────────────────────────────
def page_failed():
    render_nav()

    st.markdown("""
    <div style="text-align:center;padding:20px 0 28px">
      <div style="width:80px;height:80px;background:rgba(239,68,68,.1);border:2px solid #ef4444;
          border-radius:50%;display:flex;align-items:center;justify-content:center;
          font-size:2rem;margin:0 auto 16px">⏰</div>
      <div style="font-size:2rem;font-weight:700;color:#ef4444;margin-bottom:6px">Session Expired</div>
      <div style="color:#8888a8;font-size:0.88rem;max-width:420px;margin:0 auto;line-height:1.6">
        Your payment window expired. The ε-transition fired automatically, releasing your seats back to the pool.
      </div>
    </div>
    """, unsafe_allow_html=True)

    # Epsilon explainer
    st.markdown("""
    <div class="eps-box">
      <div class="eps-title">ε-NFA TRANSITION LOG</div>
      <div class="eps-flow">
        <span class="eps-chip">SEATS_LOCKED</span>
        <span class="eps-arrow">──ε──▶</span>
        <span class="eps-chip" style="border-color:rgba(239,68,68,.4);color:#ef4444">SEATS_RELEASED</span>
        <span class="eps-tag">ε = timeout (60s)</span>
      </div>
      <div class="eps-desc">
        Epsilon (ε) transitions require NO user input. They fire automatically when the timer expires,
        modelling how ε-NFAs handle spontaneous state changes in DFA conversion via ε-closure computation.
        The ε-closure of SEATS_LOCKED = {SEATS_LOCKED, SEATS_RELEASED} when no payment is received.
      </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("")
    col1, col2 = st.columns(2)
    with col1:
        if st.button("🔄  Try Again"):
            if st.session_state.last_movie_id:
                movie = db.get_movie(st.session_state.last_movie_id)
                if movie:
                    st.session_state.selected_movie = movie
                    st.session_state.selected_time = st.session_state.last_time
                    st.session_state.selected_seats = []
                    st.session_state.session_id = None
                    st.session_state.expires_at = None
                    nav_to("seats")
    with col2:
        if st.button("← Home"):
            st.session_state.session_id = None
            st.session_state.expires_at = None
            nav_to("home")


# ─── ROUTER ──────────────────────────────────────────────────────────────────
PAGE = st.session_state.page

if PAGE == "home":
    page_home()
elif PAGE == "seats":
    page_seats()
elif PAGE == "payment":
    page_payment()
elif PAGE == "confirmed":
    page_confirmed()
elif PAGE == "failed":
    page_failed()
else:
    nav_to("home")


