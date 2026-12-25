#!/usr/bin/env python3

import argparse
import configparser
from pathlib import Path
from PIL import Image, ImageEnhance, ImageOps
import sys

SUPPORTED_FORMATS = {
    ".jpg", ".jpeg", ".png", ".tif",
    ".tiff", ".webp", ".bmp"
}


CONFIG_FILE = Path(__file__).resolve().with_name("config.ini")


def load_settings():
    config = configparser.ConfigParser()
    if not CONFIG_FILE.is_file():
        raise FileNotFoundError(f"Configuration file not found: {CONFIG_FILE}")

    config.read(CONFIG_FILE)
    if not config.has_section("enhancement"):
        raise ValueError("config.ini must contain an [enhancement] section")

    section = config["enhancement"]
    settings = {
        "autocontrast_cutoff": section.getfloat("autocontrast_cutoff"),
        "color_saturation": section.getfloat("color_saturation") / 100,
        "contrast": section.getfloat("contrast") / 100,
        "brightness": section.getfloat("brightness") / 100,
        "sharpness": section.getfloat("sharpness") / 100,
        "jpeg_quality": section.getint("jpeg_quality"),
    }

    if not 0 <= settings["autocontrast_cutoff"] <= 100:
        raise ValueError("autocontrast_cutoff must be between 0 and 100")
    for name in ("color_saturation", "contrast", "brightness", "sharpness"):
        if settings[name] <= 0:
            raise ValueError(f"{name} must be greater than 0")
    if not 1 <= settings["jpeg_quality"] <= 100:
        raise ValueError("jpeg_quality must be between 1 and 100")

    return settings


def save_settings(settings):
    config_values = {
        "autocontrast_cutoff": settings["autocontrast_cutoff"],
        "color_saturation": settings["color_saturation"] * 100,
        "contrast": settings["contrast"] * 100,
        "brightness": settings["brightness"] * 100,
        "sharpness": settings["sharpness"] * 100,
        "jpeg_quality": settings["jpeg_quality"],
    }
    config_text = (
        "[enhancement]\n"
        "# Percent of pixels clipped at each end by automatic contrast (0 to 100).\n"
        f"autocontrast_cutoff = {config_values['autocontrast_cutoff']:g}\n\n"
        "# Enhancement amounts are percentages; 100 means no change.\n"
        f"color_saturation = {config_values['color_saturation']:g}\n"
        f"contrast = {config_values['contrast']:g}\n"
        f"brightness = {config_values['brightness']:g}\n"
        f"sharpness = {config_values['sharpness']:g}\n\n"
        "# JPEG and WebP output quality (1 to 100).\n"
        f"jpeg_quality = {config_values['jpeg_quality']}\n"
    )
    CONFIG_FILE.write_text(config_text, encoding="utf-8")


def enhance_image(original, settings):
    image = ImageOps.exif_transpose(original)

    alpha = None
    if "A" in image.getbands():
        alpha = image.getchannel("A")

    image = image.convert("RGB")
    image = ImageOps.autocontrast(
        image,
        cutoff=settings["autocontrast_cutoff"]
    )
    image = ImageEnhance.Color(image).enhance(settings["color_saturation"])
    image = ImageEnhance.Contrast(image).enhance(settings["contrast"])
    image = ImageEnhance.Brightness(image).enhance(settings["brightness"])
    image = ImageEnhance.Sharpness(image).enhance(settings["sharpness"])

    if alpha is not None:
        image.putalpha(alpha)

    return image


def save_enhanced_photo(input_file, output_file, settings):
    with Image.open(input_file) as original:
        exif = original.info.get("exif")
        icc = original.info.get("icc_profile")
        image = enhance_image(original, settings)

        extension = input_file.suffix.lower()

        if extension in {".jpg", ".jpeg"}:
            image = image.convert("RGB")
            image.save(
                output_file,
                "JPEG",
                quality=settings["jpeg_quality"],
                optimize=True,
                exif=exif,
                icc_profile=icc
            )
        elif extension == ".png":
            image.save(
                output_file,
                "PNG",
                optimize=True,
                exif=exif,
                icc_profile=icc
            )
        elif extension == ".webp":
            image.save(
                output_file,
                "WEBP",
                quality=settings["jpeg_quality"],
                exif=exif,
                icc_profile=icc
            )
        else:
            image.save(
                output_file,
                exif=exif,
                icc_profile=icc
            )


def enhance_photo(input_file, output_file, settings):
    try:
        save_enhanced_photo(input_file, output_file, settings)
        print(f"Enhanced: {input_file.name}")
        return True
    except Exception as error:
        print(f"ERROR: {input_file.name}: {error}")
        return False



def main():

    try:
        settings = load_settings()
    except (configparser.Error, OSError, ValueError) as error:
        print(f"Configuration error: {error}", file=sys.stderr)
        sys.exit(1)

    parser = argparse.ArgumentParser(
        description="Batch automatic photo enhancement"
    )

    parser.add_argument("source", help="Source photo folder")
    parser.add_argument("destination", help="Enhanced photo folder")

    parser.add_argument(
        "--recursive",
        action="store_true",
        help="Include photos in subfolders"
    )

    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Overwrite existing enhanced photos"
    )

    args = parser.parse_args()

    source = Path(args.source).expanduser().resolve()
    destination = Path(args.destination).expanduser().resolve()

    if not source.is_dir():
        print("Source folder does not exist.")
        sys.exit(1)

    if source == destination:
        print("Source and destination must be different folders.")
        sys.exit(1)

    destination.mkdir(parents=True, exist_ok=True)

    # Find supported images
    if args.recursive:
        files = source.rglob("*")
    else:
        files = source.iterdir()

    photos = [
        f for f in files
        if f.is_file()
        and f.suffix.lower() in SUPPORTED_FORMATS
        and destination not in f.resolve().parents
    ]

    total = len(photos)
    successful = 0
    skipped = 0

    print(f"\nFound {total} photos.")
    print("Starting enhancement...\n")

    for photo in photos:

        # Preserve subfolder structure when recursive
        if args.recursive:
            relative = photo.relative_to(source)
            output_file = destination / relative
        else:
            output_file = destination / photo.name

        output_file.parent.mkdir(parents=True, exist_ok=True)

        if output_file.exists() and not args.overwrite:
            print(f"Skipped existing: {photo.name}")
            skipped += 1
            continue

        if enhance_photo(photo, output_file, settings):
            successful += 1

    print("\n----------------------------")
    print("ENHANCEMENT COMPLETE")
    print("----------------------------")
    print(f"Total photos: {total}")
    print(f"Successfully enhanced: {successful}")
    print(f"Skipped: {skipped}")
    print(f"Failed: {total - successful - skipped}")
    print(f"Output folder: {destination}")


if __name__ == "__main__":
    main()
