export PATH="$HOME/.local/bin:$PATH"

if ! command -v uv >/dev/null 2>&1; then
  curl -LsSf https://astral.sh/uv/install.sh | sh
  export PATH="$HOME/.local/bin:$PATH"
fi

uv python install 3.9
uv venv --python 3.9 .venv
source .venv/bin/activate
uv pip install -r requirements.txt

echo "Python 3.9 virtual environment ready and activated"
