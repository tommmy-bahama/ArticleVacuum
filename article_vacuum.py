"""
ArticleVacuum - Fast Article to PDF
Captures webpages as PDF before redirects using Playwright.
"""

import os
import sys
import re
from datetime import datetime
from urllib.parse import urlparse
from playwright.sync_api import sync_playwright


def sanitize_filename(name: str) -> str:
    """Remove invalid characters from filename."""
    return re.sub(r'[<>:"/\\|?*]', '_', name)[:100]


def download_as_pdf(url: str, output_dir: str = "downloads") -> str:
    """
    Quickly capture a webpage as PDF before redirects.
    
    Args:
        url: The URL to capture
        output_dir: Directory to save PDFs (default: 'downloads')
    
    Returns:
        Path to the saved PDF
    """
    os.makedirs(output_dir, exist_ok=True)
    
    # Generate filename
    parsed_url = urlparse(url)
    domain = parsed_url.netloc.replace('www.', '')
    path_part = parsed_url.path.strip('/').replace('/', '_') or 'index'
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    filename = sanitize_filename(f"{domain}_{path_part}_{timestamp}.pdf")
    filepath = os.path.join(output_dir, filename)
    
    print(f"⚡ Capturing: {url}")
    
    try:
        with sync_playwright() as p:
            # Launch headless browser
            browser = p.chromium.launch(headless=True)
            
            # Create context that blocks cookie/consent dialogs
            context = browser.new_context(
                viewport={"width": 1280, "height": 900},
                # Pretend we've already accepted cookies
                extra_http_headers={
                    "Cookie": "cookieconsent_status=dismiss; gdpr=accept; consent=true"
                }
            )
            page = context.new_page()
            
            # Navigate and wait for content (but not too long - beat the redirect!)
            page.goto(url, wait_until="domcontentloaded", timeout=10000)
            
            # Small delay to let styles load
            page.wait_for_timeout(1000)
            
            # Try to dismiss common cookie banners
            cookie_selectors = [
                "button:has-text('Accept')",
                "button:has-text('Accept All')",
                "button:has-text('I Accept')",
                "button:has-text('Got it')",
                "button:has-text('OK')",
                "button:has-text('Close')",
                "[id*='cookie'] button",
                "[class*='cookie'] button",
                "[id*='consent'] button",
                "[class*='consent'] button",
                "[id*='gdpr'] button",
                ".cookie-banner button",
                "#cookie-notice button",
            ]
            
            for selector in cookie_selectors:
                try:
                    btn = page.locator(selector).first
                    if btn.is_visible(timeout=200):
                        btn.click()
                        page.wait_for_timeout(300)
                        break
                except:
                    pass
            
            # Hide cookie/consent banners and fix sticky headers for PDF
            page.add_style_tag(content="""
                /* Hide cookie banners */
                .cc-window, .cc-banner, #onetrust-banner-sdk,
                .cookie-notice, .cookie-bar, .cookie-popup,
                .cookie-consent, #cookie-banner, #cookie-notice,
                .gdpr-banner, #gdpr-consent, .consent-banner,
                [aria-label*="cookie" i], [aria-label*="consent" i] {
                    display: none !important;
                }
                
                /* Fix sticky/fixed headers - make them flow normally */
                header, .header, .site-header, .page-header,
                nav, .nav, .navbar, .navigation, .main-nav,
                [role="banner"], [role="navigation"] {
                    position: relative !important;
                    top: auto !important;
                    left: auto !important;
                    z-index: auto !important;
                }
                
                /* Ensure proper spacing after header */
                body {
                    padding-top: 0 !important;
                    margin-top: 0 !important;
                }
                
                main, .main, .content, article, .article {
                    margin-top: 0 !important;
                    padding-top: 0 !important;
                }
            """)
            
            page.wait_for_timeout(500)
            
            # Save as PDF
            page.pdf(
                path=filepath,
                format="Letter",
                print_background=True,
                margin={"top": "0.5in", "bottom": "0.5in", "left": "0.5in", "right": "0.5in"}
            )
            
            browser.close()
        
        file_size = os.path.getsize(filepath)
        print(f"✅ Saved: {filepath}")
        print(f"📦 Size: {file_size:,} bytes")
        return filepath
        
    except Exception as e:
        print(f"❌ Error: {e}")
        return None


def download_from_file(filepath: str, output_dir: str = "downloads") -> list:
    """
    Download articles from a text file containing URLs (one per line).
    """
    if not os.path.exists(filepath):
        print(f"❌ File not found: {filepath}")
        return []
    
    with open(filepath, 'r', encoding='utf-8') as f:
        urls = [line.strip() for line in f if line.strip() and not line.startswith('#')]
    
    print(f"📋 Found {len(urls)} URLs in {filepath}")
    print()
    
    saved_files = []
    for i, url in enumerate(urls, 1):
        print(f"[{i}/{len(urls)}]", end=" ")
        
        if not url.startswith(('http://', 'https://')):
            url = 'https://' + url
        
        result = download_as_pdf(url, output_dir)
        if result:
            saved_files.append(result)
        print()
    
    print(f"✅ Downloaded {len(saved_files)}/{len(urls)} articles as PDF")
    return saved_files


def main():
    print("=" * 50)
    print("  ArticleVacuum - Fast Article to PDF")
    print("=" * 50)
    print()
    
    # Check for command line argument
    if len(sys.argv) > 1:
        arg = sys.argv[1]
        if arg.endswith('.txt'):
            download_from_file(arg)
            return
        else:
            url = arg
            if not url.startswith(('http://', 'https://')):
                url = 'https://' + url
            download_as_pdf(url)
            return
    
    # Interactive mode
    print("Options:")
    print("  - Enter a URL to capture as PDF")
    print("  - Enter a .txt file path with multiple URLs")
    print("  - Type 'quit' to exit")
    print()
    
    while True:
        user_input = input("Enter URL or .txt file: ").strip()
        
        if user_input.lower() in ('quit', 'q', 'exit'):
            print("👋 Goodbye!")
            break
        
        if not user_input:
            continue
        
        if user_input.endswith('.txt'):
            download_from_file(user_input)
        else:
            if not user_input.startswith(('http://', 'https://')):
                user_input = 'https://' + user_input
            download_as_pdf(user_input)
        
        print()


if __name__ == "__main__":
    main()
