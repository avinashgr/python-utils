#!/bin/sh

set -eu

SCRIPT_DIR="$(CDPATH= cd "$(dirname "$0")" && pwd)"
VENV_DIR="$SCRIPT_DIR/.venv"

if ! command -v python3 >/dev/null 2>&1; then
    echo "Python 3.9 or newer is required. Install Python, then run this script again." >&2
    exit 1
fi

if ! python3 -c 'import sys; sys.exit(0 if sys.version_info >= (3, 9) else 1)'; then
    echo "Python 3.9 or newer is required." >&2
    exit 1
fi

VENV_PYTHON="$VENV_DIR/bin/python"
if [ ! -x "$VENV_PYTHON" ]; then
    echo "Creating virtual environment in $VENV_DIR ..."
    if ! python3 -m venv "$VENV_DIR"; then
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

echo "Installing UI dependencies ..."
"$VENV_PYTHON" -m pip install -r "$SCRIPT_DIR/requirements-ui.txt"
exec "$VENV_PYTHON" -m streamlit run "$SCRIPT_DIR/photo_enhancer_ui.py" "$@"
