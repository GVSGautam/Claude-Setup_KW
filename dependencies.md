# Dependencies

Command-line tools the skills and scripts assume. Missing these is the most common reason a
restored skill fails on day one with a confusing error.

## Install everything (macOS)

```sh
# Package manager
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"

# Python package runner — used by MCP servers and several skills
curl -LsSf https://astral.sh/uv/install.sh | sh

# Document and media tooling
brew install pandoc poppler libreoffice ffmpeg jq gh

# Python helpers
pip3 install markitdown openpyxl
```

## What needs what

| Tool | Provides | Needed by |
|---|---|---|
| `uv` / `uvx` | Runs Python tools without installing them | MCP servers, several skills |
| `pdftotext` | PDF → text (from `poppler`) | `pdf`, document extraction |
| `pdftoppm` | PDF → images (from `poppler`) | Deck thumbnails, visual checks |
| `soffice` | Office → PDF (from `libreoffice`) | `powerpoint`, `docx`, deck rendering |
| `markitdown` | Office/PDF → markdown | Reading decks and spreadsheets |
| `pandoc` | Universal document conversion | `docx`, report export |
| `openpyxl` | Excel read/write | `xlsx`, `campaign-deep-dive`, `cohort-snapshot` |
| `ffmpeg` | Audio/video | `ascii-video`, `songsee` |
| `jq` | JSON on the command line | `gif-search`, assorted scripts |
| `gh` | GitHub CLI | `github` skill |

## Verify

```sh
for c in uv uvx pdftotext pdftoppm soffice pandoc ffmpeg jq gh; do
  printf '%-12s ' "$c"; command -v "$c" >/dev/null && echo ok || echo MISSING
done
python3 -c "import openpyxl; print('openpyxl    ok')"
python3 -m markitdown --help >/dev/null 2>&1 && echo "markitdown  ok" || echo "markitdown  MISSING"
```

## Shell setup

Both `uv` and the Hermes profile wrappers install to `~/.local/bin`, which is **not** on `PATH` by
default. Add to `~/.zshrc`:

```sh
eval "$(/opt/homebrew/bin/brew shellenv)"
case ":$PATH:" in *":$HOME/.local/bin:"*) ;; *) export PATH="$HOME/.local/bin:$PATH" ;; esac
```

## Markdown → PDF, without LaTeX

A real gotcha, solved the hard way: on a machine with no `pandoc`, no `weasyprint` and no LaTeX,
the reliable path is the `markdown` pip package to styled HTML, then headless Chrome:

```sh
pip3 install markdown
python3 -c "import markdown,sys; open('out.html','w').write('<style>body{font-family:-apple-system;max-width:50em;margin:2em auto}table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:4px 8px}</style>' + markdown.markdown(open('in.md').read(), extensions=['tables','fenced_code']))"
"/Applications/Google Chrome.app/Contents/MacOS/Google Chrome" \
  --headless --no-pdf-header-footer --print-to-pdf=out.pdf "file://$PWD/out.html"
```

Renders tables, blockquotes and unicode currency symbols correctly, which several lighter
converters do not. Installing `pandoc` is cleaner — use this when you cannot.
