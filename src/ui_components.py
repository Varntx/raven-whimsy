from __future__ import annotations

import html

import streamlit as st

from src.models import RoundState
from src.renderer import render_grid_svg


def render_grid(round_state: RoundState):
    st.subheader("Matrix")
    st.markdown(render_grid_svg(round_state), unsafe_allow_html=True)
    st.caption("Click a tile row/column below to inspect witness clues.")
    # Tile selector buttons underneath the SVG grid
    for row_idx, row in enumerate(round_state.grid):
        cols = st.columns(3)
        for col_idx, tile in enumerate(row):
            if tile is not None:
                if cols[col_idx].button(
                    f"Tile ({row_idx+1},{col_idx+1})",
                    key=f"tile_inspect_{round_state.round_index}_{row_idx}_{col_idx}",
                    use_container_width=True,
                ):
                    st.session_state.selected_clue_tile = [row_idx, col_idx]
            else:
                cols[col_idx].caption("? — deduce this one")


def render_character_row(round_state: RoundState, character_lookup: dict[str, dict]):
    st.subheader("Witness Crew (click to hear full clue)")
    presentation_mode = st.session_state.presentation_mode
    row_idx, col_idx = st.session_state.selected_clue_tile
    selected_tile_clues = round_state.tile_clues[row_idx][col_idx]
    if selected_tile_clues is None:
        st.info("This tile has no direct witness clues. Deduce it from the matrix pattern.")
        return

    st.caption(f"Showing witness clues for tile ({row_idx + 1}, {col_idx + 1})")
    cols = st.columns(len(selected_tile_clues))
    for idx, clue in enumerate(selected_tile_clues):
        ch = character_lookup[clue.character_id]
        selected = st.session_state.active_clue_index == idx
        label = f"{ch['emoji']} {ch['label']}"
        if cols[idx].button(label, key=f"clue_btn_{idx}", use_container_width=True):
            st.session_state.active_clue_index = idx
        tip = html.escape(clue.text)
        border_color = "#ffd978" if selected else "#596180"
        category_line = "" if presentation_mode else f"<small>{clue.category}</small>"
        pad = "12px" if presentation_mode else "8px"
        cols[idx].markdown(
            f"<div title='{tip}' style='padding:{pad};border:1px solid {border_color};border-radius:12px;text-align:center;background:#21283a;'>"
            f"{category_line}</div>",
            unsafe_allow_html=True,
        )

    active_index = st.session_state.active_clue_index
    if active_index is None:
        st.info("Click a witness card to reveal their comic speech bubble.")
    else:
        active_clue = selected_tile_clues[active_index]
        speaker = character_lookup[active_clue.character_id]["label"]
        bubble_text = html.escape(active_clue.text)
        bubble_font = "1.08rem" if presentation_mode else "1rem"
        bubble_padding = "16px" if presentation_mode else "12px"
        st.markdown(
            f"<div style='position:relative;margin-top:8px;padding:{bubble_padding};font-size:{bubble_font};background:#fef6d9;color:#1f1f1f;"
            "border:2px solid #232323;border-radius:18px;font-weight:600;transform:translateY(0);"
            "animation: bubblePop 180ms ease-out;'>"
            f"{speaker}: {bubble_text}"
            "<span style='position:absolute;left:22px;bottom:-14px;width:0;height:0;border-left:12px solid transparent;"
            "border-right:12px solid transparent;border-top:14px solid #232323;'></span>"
            "<span style='position:absolute;left:23px;bottom:-12px;width:0;height:0;border-left:11px solid transparent;"
            "border-right:11px solid transparent;border-top:13px solid #fef6d9;'></span>"
            "</div>",
            unsafe_allow_html=True,
        )
        st.markdown(
            """
            <style>
                @keyframes bubblePop {
                    0% { transform: scale(0.96); opacity: 0.4; }
                    100% { transform: scale(1); opacity: 1; }
                }
            </style>
            """,
            unsafe_allow_html=True,
        )
