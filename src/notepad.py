from __future__ import annotations

import streamlit as st


def render_notepad():
    st.subheader("Suspicion Ledger")
    left = st.selectbox("Left icon", ["bear", "dog", "cat", "horse", "capybara", "male_human", "female_human"], key="note_l")
    right = st.selectbox("Right icon", ["count", "line_style", "border", "shape"], key="note_r")
    if st.button("Add entry"):
        st.session_state.notepad_entries.append(f"{left} = {right}")
    if st.button("Clear ledger"):
        st.session_state.notepad_entries = []
    if st.session_state.notepad_entries:
        for note in st.session_state.notepad_entries:
            st.write(f"- {note}")
