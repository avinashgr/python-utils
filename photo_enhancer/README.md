# Photo Enhancer

Photo Enhancer is a command-line Python program that batch-processes photos in a source folder and saves enhanced copies to a separate destination folder. It automatically corrects orientation using EXIF data, adjusts contrast, color, brightness, and sharpness, and preserves transparency and available EXIF/ICC metadata where supported by the output format.

Supported file extensions are `.jpg`, `.jpeg`, `.png`, `.tif`, `.tiff`, `.webp`, and `.bmp` (matching is case-insensitive). The program keeps each image's format based on its input extension. It does not resize or rename images.

## Enhancement settings

The program reads its settings from `config.ini` beside `photo_enhancer.py`. The supplied file contains the defaults below. Values can be edited before running the program:

| Setting | Config key | Default |
| --- | --- | ---: |
| Auto contrast cutoff | `autocontrast_cutoff` | 1% |
| Color saturation | `color_saturation` | 90% |
| Contrast | `contrast` | 112% |
| Brightness | `brightness` | 120% |
| Sharpness | `sharpness` | 120% |
| JPEG/WebP quality | `jpeg_quality` | 95 |

The file uses an `[enhancement]` section. Percentage adjustment values use `100` for no change; for example, set `contrast = 100` for unchanged contrast. JPEG/WebP quality must be from 1 to 100. The config file must remain beside the Python program, including when launching it with `run_photo_enhancer.sh`.

## Prerequisites

- Python 3.9 or newer
- `pip` (included with most Python installations)
- Photos in one of the supported formats

The command-line program uses [Pillow](https://python-pillow.org/), the Python Imaging Library fork. The optional UI also uses [Streamlit](https://streamlit.io/). No external image-processing executable is required.

## Install

Open a terminal in the project directory, then create and activate a virtual environment.

### macOS or Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install Pillow
```

### Windows (PowerShell)

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install Pillow
```

If PowerShell blocks activation, you can use Command Prompt instead:

```bat
.venv\Scripts\activate.bat
```

## Run

### Streamlit UI (macOS or Linux)

Run the UI from the project directory:

```bash
sh ./run_photo_enhancer_ui.sh
```

The script creates or reuses the `.venv` environment, installs the UI dependencies, and opens the local Streamlit app in your browser. Enter source and destination folder paths in the UI, choose a photo to preview, and adjust enhancement settings in the sidebar. Select **Update preview** to compare the original and enhanced images side by side, or **Enhance all photos** to process the folder. **Save settings as defaults** writes the current controls to `config.ini`. The app processes local files on your machine.

You can also launch it from an activated environment after installing the dependencies:

```bash
python -m pip install -r requirements-ui.txt
python -m streamlit run photo_enhancer_ui.py
```

### Interactive shell script (macOS or Linux)

From the project directory, run the script with `sh`:

```bash
sh ./run_photo_enhancer.sh
```

The script creates a `.venv` virtual environment beside itself if needed, installs or updates Pillow, then prompts for the source and destination folders. It also asks whether to include images in subfolders and whether to overwrite existing output files. Enter folder paths as plain paths; paths containing spaces are supported. You can start it from another directory by providing the path to the script, for example `sh /path/to/photo_enhancer/run_photo_enhancer.sh`.

Run the script with the source and destination folder paths:

```bash
python photo_enhancer.py path/to/source path/to/enhanced
```

For example, on macOS or Linux:

```bash
python photo_enhancer.py ~/Pictures/originals ~/Pictures/enhanced
```

The destination folder is created if it does not exist. Existing output files are skipped by default. Source and destination must be different folders.

### Options

- `--recursive`: include supported images in subfolders and recreate the folder structure in the destination.
- `--overwrite`: replace output files that already exist.

Example:

```bash
python photo_enhancer.py ./photos ./enhanced --recursive --overwrite
```

Run `python photo_enhancer.py --help` to see the command-line usage. The program prints a summary of found, enhanced, skipped, and failed files when it finishes.

## Deactivate the virtual environment

When finished, run:

```bash
deactivate
```
