#!/usr/bin/env python3

import configparser
from pathlib import Path

import streamlit as st
from PIL import Image, ImageOps

from photo_enhancer import (
    CONFIG_FILE,
    SUPPORTED_FORMATS,
    enhance_image,
    load_settings,
    save_enhanced_photo,
    save_settings,
)


st.set_page_config(page_title="Photo Enhancer", layout="wide")
st.title("Photo Enhancer")
st.write("Preview enhancement settings, compare the result, and process a folder.")

try:
    default_settings = load_settings()
except (configparser.Error, OSError, ValueError) as error:
    st.error(f"Could not load settings from {CONFIG_FILE}: {error}")
    st.stop()

with st.sidebar:
    st.header("Enhancement settings")
    with st.form("enhancement_settings"):
        autocontrast_cutoff = st.slider(
            "Auto contrast cutoff (%)",
            min_value=0.0,
            max_value=100.0,
            value=float(default_settings["autocontrast_cutoff"]),
            step=0.1,
        )
        color_saturation = st.slider(
            "Color saturation (%)",
            min_value=1,
            max_value=300,
            value=round(default_settings["color_saturation"] * 100),
        )
        contrast = st.slider(
            "Contrast (%)",
            min_value=1,
            max_value=300,
            value=round(default_settings["contrast"] * 100),
        )
        brightness = st.slider(
            "Brightness (%)",
            min_value=1,
            max_value=300,
            value=round(default_settings["brightness"] * 100),
        )
        sharpness = st.slider(
            "Sharpness (%)",
            min_value=1,
            max_value=300,
            value=round(default_settings["sharpness"] * 100),
        )
        jpeg_quality = st.slider(
            "JPEG/WebP quality",
            min_value=1,
            max_value=100,
            value=default_settings["jpeg_quality"],
        )

        preview_button = st.form_submit_button("Update preview")
        batch_button = st.form_submit_button(
            "Enhance all photos",
            type="primary",
        )
        save_button = st.form_submit_button("Save settings as defaults")

settings = {
    "autocontrast_cutoff": autocontrast_cutoff,
    "color_saturation": color_saturation / 100,
    "contrast": contrast / 100,
    "brightness": brightness / 100,
    "sharpness": sharpness / 100,
    "jpeg_quality": jpeg_quality,
}

if preview_button or batch_button or save_button:
    st.session_state["preview_settings"] = settings

if save_button:
    try:
        save_settings(settings)
        st.sidebar.success("Saved settings to config.ini.")
    except OSError as error:
        st.sidebar.error(f"Could not save config.ini: {error}")

source_input = st.text_input("Source folder")
destination_input = st.text_input("Destination folder")
recursive = st.checkbox("Include images in subfolders")
overwrite = st.checkbox("Overwrite existing enhanced files")

if not source_input.strip():
    st.info("Enter the path to a folder containing photos to get started.")
    st.stop()

source = Path(source_input).expanduser().resolve()
if not source.is_dir():
    st.error(f"Source folder does not exist: {source}")
    st.stop()

if not destination_input.strip():
    st.info("Enter a destination folder for enhanced photos.")
    st.stop()

destination = Path(destination_input).expanduser().resolve()
if source == destination:
    st.error("Source and destination must be different folders.")
    st.stop()

search = source.rglob("*") if recursive else source.iterdir()
photos = sorted(
    (
        photo for photo in search
        if photo.is_file()
        and photo.suffix.lower() in SUPPORTED_FORMATS
        and destination not in photo.resolve().parents
    ),
    key=lambda photo: photo.as_posix().casefold(),
)

if not photos:
    st.warning("No supported photos were found in the source folder.")
    st.stop()

selected_photo = st.selectbox(
    "Photo to preview",
    photos,
    format_func=lambda photo: photo.relative_to(source).as_posix(),
)

preview_settings = st.session_state.get("preview_settings", settings)
st.subheader("Before and after")
before, after = st.columns(2)
try:
    with Image.open(selected_photo) as original:
        oriented = ImageOps.exif_transpose(original).copy()
        enhanced = enhance_image(original, preview_settings)
    before.image(
        oriented,
        caption=f"Original - {selected_photo.relative_to(source)}",
        width="stretch",
    )
    after.image(
        enhanced,
        caption="Enhanced preview",
        width="stretch",
    )
except (Image.DecompressionBombError, OSError, ValueError) as error:
    st.error(f"Could not preview {selected_photo.name}: {error}")

if batch_button:
    try:
        destination.mkdir(parents=True, exist_ok=True)
    except OSError as error:
        st.error(f"Could not create destination folder {destination}: {error}")
        st.stop()

    progress = st.progress(0)
    status = st.empty()
    successful = 0
    skipped = 0
    failed = []

    for index, photo in enumerate(photos, start=1):
        relative = photo.relative_to(source) if recursive else Path(photo.name)
        output_file = destination / relative
        try:
            if output_file.exists() and not overwrite:
                skipped += 1
            else:
                output_file.parent.mkdir(parents=True, exist_ok=True)
                save_enhanced_photo(photo, output_file, settings)
                successful += 1
        except (Image.DecompressionBombError, OSError, ValueError) as error:
            failed.append(f"{photo.relative_to(source)}: {error}")

        progress.progress(index / len(photos))
        status.text(f"Processed {index} of {len(photos)} photos")

    st.session_state["batch_result"] = {
        "total": len(photos),
        "successful": successful,
        "skipped": skipped,
        "failed": failed,
        "destination": destination,
    }

result = st.session_state.get("batch_result")
if result:
    st.subheader("Batch result")
    st.write(
        f"Found {result['total']} | Enhanced {result['successful']} | "
        f"Skipped {result['skipped']} | Failed {len(result['failed'])}"
    )
    st.write(f"Output folder: `{result['destination']}`")
    if result["failed"]:
        with st.expander("Show failed photos"):
            for failure in result["failed"]:
                st.error(failure)
