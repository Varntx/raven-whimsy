from __future__ import annotations

import streamlit as st


def ensure_state():
    defaults = {
        "rounds": [],
        "round_idx": 0,
        "score_total": 0,
        "notepad_entries": [],
        "active_clue_index": None,
        "selected_clue_tile": [0, 0],
        "mascot_mood": "sly",
        "mascot_pose": "perch",
        "mascot_reaction": "idle",
        "lock_mascot_pose": False,
        "last_feedback": "none",
        "clear_reaction_next_run": False,
        "presentation_mode": False,
        "demo_mode": False,
        "demo_name": "",
        "demo_peek_every": 2,
        "demo_force_hatch_peek": False,
        "demo_transition_peek_only": False,
        "demo_transition_peek_pending": False,
    }
    for key, value in defaults.items():
        if key not in st.session_state:
            st.session_state[key] = value
