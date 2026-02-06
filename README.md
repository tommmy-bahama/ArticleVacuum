# ArticleVacuum

⚡ Fast webpage-to-PDF capture tool — grabs articles before redirects kick in.

## Problem

Some websites redirect you away after a few seconds, making it impossible to save articles normally. ArticleVacuum uses a headless browser to capture pages as clean PDFs instantly.

## Features

- 🚀 **Fast capture** — beats redirect timers
- 📄 **Clean PDFs** — full formatting, images, and styles preserved
- 🍪 **Cookie banner removal** — auto-dismisses consent popups
- 📋 **Batch mode** — process multiple URLs from a text file
- 🖥️ **Interactive mode** — paste URLs one at a time

## Installation

```bash
# Clone the repo
git clone https://github.com/YOUR_USERNAME/ArticleVacuum.git
cd ArticleVacuum

# Create virtual environment
python -m venv .venv

# Activate it (Windows)
.venv\Scripts\activate

# Activate it (macOS/Linux)
source .venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Install browser for Playwright
playwright install chromium
```

## Usage

### Single URL
```bash
python article_vacuum.py https://example.com/article
```

### Batch mode (multiple URLs)
```bash
python article_vacuum.py urls.txt
```

### Interactive mode
```bash
python article_vacuum.py
```

## URL File Format

Create a `.txt` file with one URL per line. Lines starting with `#` are ignored:

```
# My articles to download
https://example.com/article-1
https://example.com/article-2
example.com/article-3
```

## Output

PDFs are saved to the `downloads/` folder with timestamped filenames:

```
downloads/
  example.com_article-1_20260205_143022.pdf
  example.com_article-2_20260205_143025.pdf
```

## Requirements

- Python 3.8+
- Playwright
- Chromium (installed via Playwright)

## License

MIT
