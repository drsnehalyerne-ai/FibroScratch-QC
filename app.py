import io
import numpy as np
import pandas as pd
import streamlit as st
from PIL import Image

from src.analyzer import analyze_scratch_image, compute_wound_closure

st.set_page_config(page_title="FibroScratch-QC", layout="wide")
st.title("FibroScratch-QC: Fibroblast Scratch-Assay Analyzer")
st.caption("Automated cell-free gap segmentation, wound closure %, and migration velocity.")

with st.sidebar:
    st.header("Calibration & Assay Settings")
    um_per_px = st.number_input("Scale (µm per pixel)", min_value=0.05, max_value=20.0, value=1.0, step=0.05)
    elapsed_h = st.number_input("Elapsed time between T0 and T1 (hours)", min_value=0.5, max_value=168.0, value=24.0, step=0.5)

col_t0, col_t1 = st.columns(2)
with col_t0:
    file_t0 = st.file_uploader("Upload T0 image (0 h)", type=["png", "jpg", "jpeg", "tif", "tiff"])
with col_t1:
    file_t1 = st.file_uploader("Upload T1 image (later timepoint)", type=["png", "jpg", "jpeg", "tif", "tiff"])

if file_t0 is not None:
    img_t0 = np.array(Image.open(file_t0).convert("RGB"))
    res_t0 = analyze_scratch_image(img_t0, pixel_to_um=um_per_px)

    c1, c2 = st.columns(2)
    with c1:
        st.subheader("T0 Segmentation Overlay")
        st.image(res_t0["overlay_rgb"], use_container_width=True)
        st.metric("T0 Gap Area (µm²)", f"{res_t0['area_um2']:,.1f}")

    if file_t1 is not None:
        img_t1 = np.array(Image.open(file_t1).convert("RGB"))
        res_t1 = analyze_scratch_image(img_t1, pixel_to_um=um_per_px)
        metrics = compute_wound_closure(res_t0["area_um2"], res_t1["area_um2"], elapsed_h)

        with c2:
            st.subheader("T1 Segmentation Overlay")
            st.image(res_t1["overlay_rgb"], use_container_width=True)
            st.metric("T1 Gap Area (µm²)", f"{res_t1['area_um2']:,.1f}")

        st.divider()
        m1, m2, m3 = st.columns(3)
        m1.metric("Wound Closure (%)", f"{metrics['closure_pct']:.1f}%")
        m2.metric("Area Closed (µm²/h)", f"{metrics['rate_um2_per_h']:,.1f}")
        m3.metric("Mean Width Δ (µm)", f"{res_t0['mean_width_um'] - res_t1['mean_width_um']:.1f}")

        summary_df = pd.DataFrame([
            {"timepoint": "T0", "gap_pixels": res_t0["gap_pixels"], "area_um2": res_t0["area_um2"], "mean_width_um": res_t0["mean_width_um"]},
            {"timepoint": "T1", "gap_pixels": res_t1["gap_pixels"], "area_um2": res_t1["area_um2"], "mean_width_um": res_t1["mean_width_um"]},
        ])
        csv_bytes = summary_df.to_csv(index=False).encode("utf-8")
        st.download_button("Download Metrics CSV", data=csv_bytes, file_name="fibroscratch_metrics.csv", mime="text/csv")
