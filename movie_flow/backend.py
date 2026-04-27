"""
CineNFA Backend — ε-NFA State Machine Engine
=============================================
Demonstrates ε-NFA to DFA conversion where epsilon transitions
represent automated timeout events (seat auto-release).

State Diagram:
  IDLE ──(select)──► SEATS_SELECTED ──(lock)──► SEATS_LOCKED
                                                      │
                                           ┌──────────┴──────────┐
                                           │                      │
                                    (payment_success)      ε(timeout=60s)
                                           │                      │
                                           ▼                      ▼
                                  PAYMENT_COMPLETED        SEATS_RELEASED
                                           │                (PAYMENT_FAILED)
                                      (confirm)
                                           │
                                           ▼
                                  BOOKING_CONFIRMED ✓
"""

import uuid
import time
import threading
from datetime import datetime
from typing import Optional


# ─── CONSTANTS ──────────────────────────────────────────────────────────────

EPSILON_TIMEOUT_SECONDS = 60  # ε-transition fires after this many seconds

# NFA States
class State:
    IDLE               = "IDLE"
    SEATS_SELECTED     = "SEATS_SELECTED"
    SEATS_LOCKED       = "SEATS_LOCKED"
    PAYMENT_COMPLETED  = "PAYMENT_COMPLETED"
    BOOKING_CONFIRMED  = "BOOKING_CONFIRMED"
    SEATS_RELEASED     = "SEATS_RELEASED"    # ε-transition target
    PAYMENT_FAILED     = "PAYMENT_FAILED"

# NFA Transition Table  { current_state: { event: next_state } }
TRANSITION_TABLE = {
    State.IDLE:               { "SELECT_SEATS":      State.SEATS_SELECTED },
    State.SEATS_SELECTED:     { "LOCK_SEATS":        State.SEATS_LOCKED   },
    State.SEATS_LOCKED:       { "PAYMENT_SUCCESS":   State.PAYMENT_COMPLETED,
                                "EPSILON_TIMEOUT":   State.SEATS_RELEASED },   # ε-edge
    State.PAYMENT_COMPLETED:  { "CONFIRM":           State.BOOKING_CONFIRMED },
    State.SEATS_RELEASED:     { "RESET":             State.IDLE },
    State.BOOKING_CONFIRMED:  { "RESET":             State.IDLE },
    State.PAYMENT_FAILED:     { "RESET":             State.IDLE },
}


# ─── MOVIE CATALOG ──────────────────────────────────────────────────────────

MOVIES = [
    {
        "id": "M001",
        "title": "Interstellar",
        "genre": "Sci-Fi / Adventure",
        "duration": "169 min",
        "rating": "PG-13",
        "emoji": "🚀",
        "price": 350,
        "times": ["10:00 AM", "1:30 PM", "5:00 PM", "9:00 PM"],
        "color": "#6366f1",
    },
    {
        "id": "M002",
        "title": "Dune: Part Two",
        "genre": "Sci-Fi / Epic",
        "duration": "166 min",
        "rating": "PG-13",
        "emoji": "🏜️",
        "price": 400,
        "times": ["11:00 AM", "2:30 PM", "6:00 PM", "10:00 PM"],
        "color": "#d97706",
    },
    {
        "id": "M003",
        "title": "Oppenheimer",
        "genre": "Drama / History",
        "duration": "180 min",
        "rating": "R",
        "emoji": "⚛️",
        "price": 380,
        "times": ["10:30 AM", "2:00 PM", "5:30 PM", "9:30 PM"],
        "color": "#ef4444",
    },
    {
        "id": "M004",
        "title": "The Dark Knight",
        "genre": "Action / Thriller",
        "duration": "152 min",
        "rating": "PG-13",
        "emoji": "🦇",
        "price": 320,
        "times": ["12:00 PM", "3:30 PM", "7:00 PM", "10:30 PM"],
        "color": "#1d4ed8",
    },
    {
        "id": "M005",
        "title": "Avatar: Remastered",
        "genre": "Sci-Fi / Fantasy",
        "duration": "162 min",
        "rating": "PG-13",
        "emoji": "🌊",
        "price": 420,
        "times": ["9:00 AM", "12:30 PM", "4:00 PM", "8:00 PM"],
        "color": "#0891b2",
    },
    {
        "id": "M006",
        "title": "Inception",
        "genre": "Thriller / Mystery",
        "duration": "148 min",
        "rating": "PG-13",
        "emoji": "🌀",
        "price": 340,
        "times": ["11:30 AM", "3:00 PM", "6:30 PM", "10:00 PM"],
        "color": "#7c3aed",
    },
]


# ─── DATABASE (IN-MEMORY) ────────────────────────────────────────────────────

# { movie_id: { show_time: set(seat_ids) } }
_booked_seats: dict[str, dict[str, set]] = {}
for m in MOVIES:
    _booked_seats[m["id"]] = {t: set() for t in m["times"]}

# { session_id: session_dict }
_sessions: dict[str, dict] = {}

# Thread lock for safety
_lock = threading.Lock()


# ─── NFA ENGINE ─────────────────────────────────────────────────────────────

def apply_transition(current_state: str, event: str) -> Optional[str]:
    """Apply NFA transition. Returns next state or None if invalid."""
    return TRANSITION_TABLE.get(current_state, {}).get(event)


def _epsilon_transition(session_id: str):
    """
    ε-transition: fires automatically after EPSILON_TIMEOUT_SECONDS.
    No user input required — this IS the epsilon transition.
    SEATS_LOCKED ──ε──► SEATS_RELEASED
    """
    time.sleep(EPSILON_TIMEOUT_SECONDS)
    with _lock:
        session = _sessions.get(session_id)
        if not session or session["state"] != State.SEATS_LOCKED:
            return  # Payment already received; epsilon cancelled
        
        # Fire ε-transition
        next_state = apply_transition(State.SEATS_LOCKED, "EPSILON_TIMEOUT")
        session["state"] = next_state
        session["epsilon_fired"] = True
        session["epsilon_fired_at"] = datetime.now().isoformat()
        session["state_history"].append({
            "from": State.SEATS_LOCKED,
            "event": "EPSILON_TIMEOUT",
            "to": next_state,
            "timestamp": datetime.now().isoformat(),
            "is_epsilon": True,
            "note": "ε-transition: automatic, no user input"
        })
        print(f"[ε-NFA] Epsilon fired: {session_id} → {next_state}")


def start_epsilon_timer(session_id: str) -> threading.Thread:
    """Schedule the ε-transition (background thread)."""
    t = threading.Thread(target=_epsilon_transition, args=(session_id,), daemon=True)
    t.start()
    return t


# ─── PUBLIC API ─────────────────────────────────────────────────────────────

def get_movies() -> list:
    return MOVIES


def get_movie(movie_id: str) -> Optional[dict]:
    return next((m for m in MOVIES if m["id"] == movie_id), None)


def get_seat_status(movie_id: str, show_time: str) -> dict:
    """Returns permanently booked + currently locked seats."""
    with _lock:
        booked = list(_booked_seats.get(movie_id, {}).get(show_time, set()))
        locked = []
        for s in _sessions.values():
            if (s["movie_id"] == movie_id and
                s["show_time"] == show_time and
                s["state"] == State.SEATS_LOCKED):
                locked.extend(s["seats"])
        return {"booked": booked, "locked": locked}


def create_session(movie_id: str, show_time: str, seats: list) -> dict:
    """
    Transition: IDLE → SEATS_SELECTED → SEATS_LOCKED
    Starts ε-timer immediately.
    Returns session dict or error dict.
    """
    with _lock:
        movie = get_movie(movie_id)
        if not movie:
            return {"error": "Movie not found"}

        booked = _booked_seats.get(movie_id, {}).get(show_time, set())
        already_booked = [s for s in seats if s in booked]
        if already_booked:
            return {"error": f"Seats already booked: {', '.join(already_booked)}"}

        # Check locked by other sessions
        locked_elsewhere = []
        for sess in _sessions.values():
            if (sess["movie_id"] == movie_id and
                sess["show_time"] == show_time and
                sess["state"] == State.SEATS_LOCKED):
                locked_elsewhere.extend([s for s in seats if s in sess["seats"]])
        if locked_elsewhere:
            return {"error": f"Seats locked by another user: {', '.join(set(locked_elsewhere))}"}

        session_id = str(uuid.uuid4())
        now = datetime.now().isoformat()
        locked_at = time.time()

        session = {
            "session_id": session_id,
            "state": State.SEATS_LOCKED,
            "movie_id": movie_id,
            "show_time": show_time,
            "seats": seats,
            "locked_at": locked_at,
            "expires_at": locked_at + EPSILON_TIMEOUT_SECONDS,
            "epsilon_fired": False,
            "epsilon_fired_at": None,
            "transaction_id": None,
            "payment_method": None,
            "state_history": [
                {"from": State.IDLE, "event": "SELECT_SEATS",
                 "to": State.SEATS_SELECTED, "timestamp": now, "is_epsilon": False},
                {"from": State.SEATS_SELECTED, "event": "LOCK_SEATS",
                 "to": State.SEATS_LOCKED, "timestamp": now, "is_epsilon": False,
                 "note": "ε-timer started"},
            ]
        }
        _sessions[session_id] = session
        start_epsilon_timer(session_id)
        return {"ok": True, "session": session}


def get_session(session_id: str) -> Optional[dict]:
    with _lock:
        return _sessions.get(session_id)


def get_session_status(session_id: str) -> dict:
    with _lock:
        s = _sessions.get(session_id)
        if not s:
            return {"error": "Session not found"}
        remaining = max(0.0, s["expires_at"] - time.time())
        return {
            "state": s["state"],
            "remaining_seconds": remaining,
            "epsilon_fired": s["epsilon_fired"],
            "state_history": s["state_history"],
        }


def process_payment(session_id: str, payment_method: str) -> dict:
    """
    Transition: SEATS_LOCKED → PAYMENT_COMPLETED → BOOKING_CONFIRMED
    Cancels the ε-timer by advancing state before it fires.
    """
    with _lock:
        s = _sessions.get(session_id)
        if not s:
            return {"error": "Session not found"}
        if s["epsilon_fired"] or s["state"] == State.SEATS_RELEASED:
            return {"error": "Session expired — seats auto-released via ε-transition", "expired": True}
        if s["state"] != State.SEATS_LOCKED:
            return {"error": f"Cannot pay in state: {s['state']}"}

        now = datetime.now().isoformat()
        txn_id = "TXN" + str(int(time.time() * 1000))[-8:]

        # SEATS_LOCKED → PAYMENT_COMPLETED
        s["state"] = State.PAYMENT_COMPLETED
        s["payment_method"] = payment_method
        s["transaction_id"] = txn_id
        s["state_history"].append({
            "from": State.SEATS_LOCKED, "event": "PAYMENT_SUCCESS",
            "to": State.PAYMENT_COMPLETED, "timestamp": now, "is_epsilon": False,
            "note": "ε-timer cancelled — payment received"
        })

        # PAYMENT_COMPLETED → BOOKING_CONFIRMED
        s["state"] = State.BOOKING_CONFIRMED
        s["state_history"].append({
            "from": State.PAYMENT_COMPLETED, "event": "CONFIRM",
            "to": State.BOOKING_CONFIRMED, "timestamp": now, "is_epsilon": False
        })

        # Permanently mark seats as booked
        mid, st = s["movie_id"], s["show_time"]
        if st not in _booked_seats.get(mid, {}):
            _booked_seats.setdefault(mid, {})[st] = set()
        for seat in s["seats"]:
            _booked_seats[mid][st].add(seat)

        movie = get_movie(mid)
        total = len(s["seats"]) * movie["price"]
        return {
            "ok": True,
            "transaction_id": txn_id,
            "state": s["state"],
            "seats": s["seats"],
            "movie_title": movie["title"],
            "show_time": st,
            "total_amount": total,
            "state_history": s["state_history"],
        }


def generate_seat_grid(rows="ABCDEFGH", cols=12):
    """Generate all seat IDs."""
    return [f"{r}{c}" for r in rows for c in range(1, cols + 1)]


def seats_per_row(rows="ABCDEFGH", cols=12):
    return {r: [f"{r}{c}" for c in range(1, cols + 1)] for r in rows}

