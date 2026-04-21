from __future__ import annotations

import json
import random
from pathlib import Path

import streamlit as st

from src.config import DATA_DIR
from src.models import TileSpec
from src.notepad import render_notepad
from src.renderer import render_mascot_svg
from src.round_builder import build_round_block
from src.scoring import difficulty_score, is_correct
from src.state import ensure_state
from src.ui_components import render_character_row, render_grid
from src.validators import validate_guess


def load_json(path: Path) -> dict:
    return json.loads(path.read_text(encoding="utf-8"))


def _reset_block(difficulty: str, characters: list[dict], lexicon: dict):
    st.session_state.rounds = build_round_block(difficulty, characters, lexicon)
    st.session_state.round_idx = 0
    st.session_state.active_clue_index = None
    st.session_state.selected_clue_tile = [0, 0]
    if not st.session_state.lock_mascot_pose:
        st.session_state.mascot_pose = random.choice(["perch", "charge", "pounce"])
    st.session_state.mascot_reaction = "idle"
    st.session_state.last_feedback = "none"
    st.session_state.demo_mode = False
    st.session_state.demo_name = ""
    st.session_state.demo_force_hatch_peek = False
    st.session_state.demo_transition_peek_pending = False


def _start_demo_script(characters: list[dict], lexicon: dict):
    easy_intro = build_round_block("easy", characters, lexicon, seed=11)
    hard_plus_twist = build_round_block("hard_plus", characters, lexicon, seed=29)
    st.session_state.rounds = easy_intro + hard_plus_twist
    st.session_state.round_idx = 0
    st.session_state.active_clue_index = None
    st.session_state.selected_clue_tile = [0, 0]
    st.session_state.demo_mode = True
    st.session_state.demo_name = "Showcase Path: Warmup -> Silent Twist"
    st.session_state.mascot_pose = "perch" if not st.session_state.lock_mascot_pose else st.session_state.mascot_pose
    st.session_state.mascot_mood = "sly"
    st.session_state.mascot_reaction = "idle"
    st.session_state.last_feedback = "none"
    st.session_state.demo_force_hatch_peek = False
    st.session_state.demo_transition_peek_pending = False


def _inject_theme():
    st.markdown(
        """
        <style>
            .stApp {
                background: radial-gradient(circle at 20% 20%, #2c3144 0%, #161922 45%, #0f1117 100%);
                color: #f7f3e9;
            }
            .mascot-card {
                border: 1px solid #3f475f;
                border-radius: 14px;
                padding: 10px 12px;
                background: #1d2230;
                margin-bottom: 10px;
            }
            .mascot-name {
                font-size: 1.0rem;
                font-weight: 700;
                color: #ffd978;
            }
            .mascot-note {
                font-size: 0.9rem;
                color: #d5deff;
            }
            .suspicion-banner {
                border: 1px dashed #ffd978;
                border-radius: 12px;
                padding: 10px 12px;
                background: #242b3d;
                color: #fff7d7;
                margin: 8px 0 12px 0;
                animation: pulseGlow 1.8s ease-in-out infinite;
            }
            .title-card {
                border: 1px solid #465071;
                border-radius: 14px;
                padding: 10px 14px;
                margin-bottom: 8px;
                background: linear-gradient(120deg, rgba(255,217,120,0.1), rgba(182,209,255,0.12));
                box-shadow: 0 0 0 1px rgba(255,255,255,0.03) inset;
            }
            .title-card h1 {
                margin: 0;
                font-size: 2rem;
                letter-spacing: 0.02em;
            }
            .title-card p {
                margin: 4px 0 0;
                color: #d5deff;
            }
            @keyframes pulseGlow {
                0% { box-shadow: 0 0 0 rgba(255,217,120,0.0); }
                50% { box-shadow: 0 0 16px rgba(255,217,120,0.25); }
                100% { box-shadow: 0 0 0 rgba(255,217,120,0.0); }
            }
            .reaction-flash {
                border-radius: 12px;
                padding: 8px 12px;
                margin: 8px 0 10px 0;
                font-weight: 700;
                animation: flashPop 260ms ease-out;
            }
            .presentation .title-card h1 {
                font-size: 2.35rem;
            }
            .presentation .title-card p {
                font-size: 1.05rem;
            }
            .presentation .mascot-card {
                padding: 14px 16px;
            }
            .presentation .reaction-flash {
                font-size: 1.06rem;
            }
            .reaction-flash.success {
                background: rgba(137, 247, 161, 0.2);
                border: 1px solid #89f7a1;
                color: #d8ffe4;
            }
            .reaction-flash.fail {
                background: rgba(255, 173, 173, 0.16);
                border: 1px solid #ffadad;
                color: #ffe3e3;
            }
            @keyframes flashPop {
                0% { transform: translateY(-3px); opacity: 0.4; }
                100% { transform: translateY(0); opacity: 1; }
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def _render_mascots():
    st.markdown("### Mascots")
    st.markdown(
        render_mascot_svg(
            st.session_state.mascot_mood,
            st.session_state.mascot_pose,
            st.session_state.mascot_reaction,
            st.session_state.demo_force_hatch_peek,
        ),
        unsafe_allow_html=True,
    )

    m1, m2, m3 = st.columns(3)
    if m1.button("Raven Mood: Sly", use_container_width=True):
        st.session_state.mascot_mood = "sly"
    if m2.button("Raven Mood: Suspicious", use_container_width=True):
        st.session_state.mascot_mood = "suspicious"
    if m3.button("Lion Mood: Thinking", use_container_width=True):
        st.session_state.mascot_mood = "thinking"

    mood_text = {
        "sly": "Inspector Raven squints: \"Heh... one of these clues smells fishy.\"",
        "suspicious": "Inspector Raven caws: \"Track patterns, not gossip. That's how we catch red herrings.\"",
        "thinking": "Professor Lionel adjusts his glasses: \"Carry forward prior rules, even when a witness goes silent.\"",
    }
    st.markdown(
        f"<div class='mascot-card'><div class='mascot-name'>Mascot Dialogue</div>"
        f"<div class='mascot-note'>{mood_text.get(st.session_state.mascot_mood, mood_text['sly'])}</div></div>",
        unsafe_allow_html=True,
    )


def main():
    st.set_page_config(page_title="Raven's Suspicions", page_icon="🪶", layout="wide")
    ensure_state()
    _inject_theme()
    st.markdown(
        """
        <div class="title-card">
            <h1>Raven's Suspicions</h1>
            <p>Whimsical noir logic mysteries with goofy witnesses and comic clue balloons.</p>
        </div>
        """,
        unsafe_allow_html=True,
    )
    _render_mascots()
    characters_data = load_json(DATA_DIR / "characters.json")
    lexicon = load_json(DATA_DIR / "clue_lexicon.json")
    characters = characters_data["characters"]
    character_lookup = {c["id"]: c for c in characters}

    with st.sidebar:
        st.header("Settings")
        st.session_state.presentation_mode = st.checkbox(
            "Presentation Mode",
            value=st.session_state.presentation_mode,
            help="Cleaner demo view with larger visuals and less technical text.",
        )
        if st.session_state.presentation_mode:
            st.session_state.lock_mascot_pose = True
        difficulty = st.selectbox(
            "Difficulty",
            options=["easy", "medium", "hard", "hard_plus"],
            format_func=lambda x: x.replace("_", "+").title() if x == "hard_plus" else x.title(),
        )
        if st.button("New 3-Round Block"):
            _reset_block(difficulty, characters, lexicon)
        if st.button("Start Demo Script"):
            _start_demo_script(characters, lexicon)
        st.session_state.demo_peek_every = st.selectbox(
            "Demo raven hatch cadence",
            options=[1, 2, 3],
            index=[1, 2, 3].index(st.session_state.demo_peek_every),
            help="When Demo Script is active, raven pops from the hat every N rounds.",
        )
        st.session_state.demo_transition_peek_only = st.checkbox(
            "Peek on transition only",
            value=st.session_state.demo_transition_peek_only,
            help="During Demo Script, only peek once right after advancing to a new round.",
        )
        st.session_state.lock_mascot_pose = st.checkbox(
            "Lock mascot pose",
            value=st.session_state.lock_mascot_pose,
            help="Keep mascot pose stable across rounds for screenshots/recordings.",
        )
        if st.session_state.lock_mascot_pose:
            st.session_state.mascot_pose = st.selectbox(
                "Locked pose",
                options=["perch", "charge", "pounce"],
                index=["perch", "charge", "pounce"].index(st.session_state.mascot_pose),
            )
        st.metric("Total Score", st.session_state.score_total)
        render_notepad()

    if st.session_state.presentation_mode:
        st.markdown("<div class='presentation'>", unsafe_allow_html=True)

    if not st.session_state.rounds:
        _reset_block(difficulty, characters, lexicon)

    round_state = st.session_state.rounds[st.session_state.round_idx]
    total_rounds = len(st.session_state.rounds)
    mood_cycle = ["sly", "thinking", "suspicious"]
    if st.session_state.demo_mode:
        st.session_state.mascot_mood = mood_cycle[st.session_state.round_idx % len(mood_cycle)]
        if st.session_state.demo_transition_peek_only:
            st.session_state.demo_force_hatch_peek = st.session_state.demo_transition_peek_pending
            st.session_state.demo_transition_peek_pending = False
        else:
            cadence = max(1, int(st.session_state.demo_peek_every))
            st.session_state.demo_force_hatch_peek = ((st.session_state.round_idx + 1) % cadence) == 0
        st.info(f"Demo Script Active - {st.session_state.demo_name}")
        if st.session_state.demo_transition_peek_only:
            st.caption(
                "Hat hatch mode: transition-only "
                f"({'peek now' if st.session_state.demo_force_hatch_peek else 'closed this round'})"
            )
        else:
            cadence = max(1, int(st.session_state.demo_peek_every))
            st.caption(
                f"Hat hatch peek cadence: every {cadence} round(s) "
                f"({'peek now' if st.session_state.demo_force_hatch_peek else 'closed this round'})"
            )
    else:
        st.session_state.demo_force_hatch_peek = False
        st.session_state.demo_transition_peek_pending = False
    if st.session_state.presentation_mode:
        st.markdown(f"### Round {st.session_state.round_idx + 1} of {total_rounds}")
    else:
        st.write(
            f"Round {st.session_state.round_idx + 1}/{total_rounds} "
            f"- Difficulty: `{round_state.difficulty}`"
        )
        st.caption(f"Pattern debug: {round_state.pattern_debug_label}")
    if st.session_state.last_feedback == "success":
        st.markdown(
            "<div class='reaction-flash success'>Inspector Raven approves: clean deduction!</div>",
            unsafe_allow_html=True,
        )
    elif st.session_state.last_feedback == "fail":
        st.markdown(
            "<div class='reaction-flash fail'>Professor Lionel frowns: a witness detail was missed.</div>",
            unsafe_allow_html=True,
        )
    if round_state.silent_character:
        silent_label = character_lookup[round_state.silent_character]["label"]
        st.markdown(
            f"<div class='suspicion-banner'>The Raven grows suspicious... {silent_label} has gone quiet. "
            "Do you remember their established rule?</div>",
            unsafe_allow_html=True,
        )

    left, right = st.columns([2, 1])
    with left:
        render_grid(round_state)
        render_character_row(round_state, character_lookup)
    with right:
        st.subheader("Your Guess")
        guess = TileSpec(
            count=st.selectbox("Count", [1, 2, 3], index=0),
            line_style=st.selectbox("Line Style", ["straight", "wavy"], index=0),
            border=st.selectbox("Border", ["none", "square", "circle"], index=0),
            shape=st.selectbox("Shape", ["line", "dot", "triangle"], index=0),
        )
        if not st.session_state.presentation_mode:
            st.caption(f"Quantified difficulty score: {difficulty_score(round_state)} / 100")
        if st.button("Submit Guess"):
            if not validate_guess(guess):
                st.error("Guess failed validation.")
            else:
                ok = is_correct(guess, round_state.expected_answer)
                if ok:
                    st.success("Correct! You cracked it.")
                    st.session_state.score_total += difficulty_score(round_state)
                    st.session_state.mascot_reaction = "success"
                    st.session_state.last_feedback = "success"
                else:
                    if st.session_state.presentation_mode:
                        st.error("Not quite. Recheck witness clues and try again.")
                    else:
                        st.error(
                            "Not quite. Expected: "
                            f"{round_state.expected_answer.model_dump()}"
                        )
                    st.session_state.mascot_reaction = "fail"
                    st.session_state.last_feedback = "fail"

                if st.session_state.round_idx < (total_rounds - 1):
                    st.session_state.round_idx += 1
                    st.session_state.active_clue_index = None
                    st.session_state.selected_clue_tile = [0, 0]
                    if not st.session_state.lock_mascot_pose:
                        st.session_state.mascot_pose = random.choice(["perch", "charge", "pounce"])
                    if st.session_state.demo_mode and st.session_state.demo_transition_peek_only:
                        st.session_state.demo_transition_peek_pending = True
                    st.session_state.clear_reaction_next_run = True
                else:
                    if st.session_state.demo_mode:
                        st.success("Demo complete. You can replay Demo Script or start a new 3-round block.")
                    else:
                        st.info("Block complete. Generate a new 3-round block.")

    if st.session_state.clear_reaction_next_run:
        st.session_state.mascot_reaction = "idle"
        st.session_state.clear_reaction_next_run = False
        st.session_state.last_feedback = "none"

    if st.session_state.presentation_mode:
        st.markdown("</div>", unsafe_allow_html=True)


if __name__ == "__main__":
    main()
