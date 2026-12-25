#!/bin/sh

set -eu

SCRIPT_DIR="$(CDPATH= cd "$(dirname "$0")" && pwd)"
PYTHON_SCRIPT="$SCRIPT_DIR/photo_enhancer.py"
VENV_DIR="$SCRIPT_DIR/.venv"

if [ ! -f "$PYTHON_SCRIPT" ]; then
    echo "Could not find photo_enhancer.py beside this script." >&2
    exit 1
fi

PYTHON_BIN=""
if command -v python3 >/dev/null 2>&1; then
    PYTHON_BIN="$(command -v python3)"
elif command -v python >/dev/null 2>&1; then
    PYTHON_BIN="$(command -v python)"
else
    echo "Python 3.9 or newer is required. Install Python, then run this script again." >&2
    exit 1
fi

PYTHON_VERSION="$($PYTHON_BIN -c 'import sys; print("%d.%d" % sys.version_info[:2])')"
if ! "$PYTHON_BIN" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)'; then
    echo "Found Python $PYTHON_VERSION; Python 3.9 or newer is required." >&2
    exit 1
fi

VENV_PYTHON="$VENV_DIR/bin/python"
if [ ! -x "$VENV_PYTHON" ]; then
    echo "Creating virtual environment in $VENV_DIR ..."
    if ! "$PYTHON_BIN" -m venv "$VENV_DIR"; then
        echo "Could not create the virtual environment. Check that Python venv support is installed." >&2
        exit 1
    fi
fi

if [ ! -x "$VENV_PYTHON" ]; then
    VENV_PYTHON="$VENV_DIR/bin/python3"
fi

if [ ! -x "$VENV_PYTHON" ]; then
    echo "Python did not create a usable interpreter in $VENV_DIR/bin." >&2
    exit 1
fi

echo "Installing/updating Pillow in the virtual environment ..."
"$VENV_PYTHON" -m pip install --upgrade pip Pillow

while :; do
    printf 'Source folder: '
    IFS= read -r SOURCE || exit 1
    case "$SOURCE" in
        '~') SOURCE=$HOME ;;
        '~/'*) SOURCE=$HOME/${SOURCE#~/} ;;
    esac
    if [ -d "$SOURCE" ]; then
        break
    fi
    echo "That source folder does not exist. Please enter a valid folder path."
done

printf 'Destination folder for enhanced photos: '
IFS= read -r DESTINATION || exit 1
case "$DESTINATION" in
    '~') DESTINATION=$HOME ;;
    '~/'*) DESTINATION=$HOME/${DESTINATION#~/} ;;
esac
if [ -z "$DESTINATION" ]; then
    echo "Destination folder cannot be empty." >&2
    exit 1
fi

SOURCE_ABS="$(CDPATH= cd "$SOURCE" && pwd -P)"
mkdir -p "$DESTINATION"
DESTINATION_ABS="$(CDPATH= cd "$DESTINATION" && pwd -P)"
if [ "$SOURCE_ABS" = "$DESTINATION_ABS" ]; then
    echo "Source and destination must be different folders." >&2
    exit 1
fi

set --
printf 'Include images in subfolders? [y/N]: '
IFS= read -r RECURSIVE || exit 1
case "$RECURSIVE" in
    y|Y|yes|YES|Yes) set -- "$@" --recursive ;;
esac

printf 'Overwrite existing enhanced files? [y/N]: '
IFS= read -r OVERWRITE || exit 1
case "$OVERWRITE" in
    y|Y|yes|YES|Yes) set -- "$@" --overwrite ;;
esac

printf '\n'
"$VENV_PYTHON" "$PYTHON_SCRIPT" "$SOURCE_ABS" "$DESTINATION_ABS" "$@"
