"""Starts the HeartSafe dashboard online.

The dashboard reads its data from a folder called data, which is not stored in GitHub.
This file unpacks demo_data.zip into that folder the first time, then opens the dashboard.
"""
import runpy
import sys
import zipfile
from pathlib import Path

import streamlit as st

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))


@st.cache_resource(show_spinner="Loading the simulated patients...")
def unpack_data():
    if not (HERE / "data" / "heartsafe.db").exists():
        with zipfile.ZipFile(HERE / "demo_data.zip") as z:
            z.extractall(HERE / "data")
    return True


unpack_data()
runpy.run_path(str(HERE / "app.py"), run_name="__main__")

st.sidebar.caption(
    "All patients are simulated. Not a medical device. "
    "Team: Yassmin Abdelaziz, Ana Karen Luque Flores and Vertika Chaudhary, "
    "Women in AI Canada Hackathon 2026."
)
