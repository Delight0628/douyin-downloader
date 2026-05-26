# -*- coding: utf-8 -*-
"""
Douyin Video Downloader - Playwright API Interception Approach

Downloads Douyin (TikTok China) videos by:
1. Opening the video page in a headless Edge browser
2. Intercepting the /aweme/v1/web/aweme/detail/ API response
3. Extracting playAddr video URL from JSON data
4. Downloading via browser fetch (inherits session auth)

Supports both direct URLs (https://www.douyin.com/video/xxx) and share links
(https://v.douyin.com/xxx).

Usage:
    python douyin_download.py <url> [output_dir]

Examples:
    python douyin_download.py "https://v.douyin.com/lY-FLSvVfCY/"
    python douyin_download.py "https://www.douyin.com/video/7629152534262844681" ./videos

Requirements:
    pip install playwright
    # Uses system Edge browser (channel='msedge'), no separate browser install needed
"""

import asyncio
import re
import json
import os
import sys
import base64
import argparse
from datetime import datetime
from playwright.async_api import async_playwright


def safe_print(text):
    """Print handling Windows encoding issues."""
    try:
        print(text)
    except Exception:
        try:
            print(text.encode('gbk', errors='replace').decode('gbk'))
        except Exception:
            pass


def sanitize_filename(name, max_len=80):
    """Remove/replace characters invalid in Windows filenames."""
    if not name:
        return 'unknown'
    # Remove hashtag sections like #人工智能 #中转站
    name = re.sub(r'#[^\s#]+', '', name).strip()
    # Replace invalid chars
    for ch in ['/', '\\', ':', '*', '?', '"', '<', '>', '|', '\n', '\r', '\t']:
        name = name.replace(ch, '_')
    # Collapse multiple underscores
    name = re.sub(r'_+', '_', name).strip('_')
    # Truncate
    if len(name) > max_len:
        name = name[:max_len].rstrip('_')
    return name or 'unknown'


async def main():
    parser = argparse.ArgumentParser(
        description='Douyin Video Downloader - Download videos via Playwright API interception',
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s "https://v.douyin.com/lY-FLSvVfCY/"
  %(prog)s "https://www.douyin.com/video/7629152534262844681" ./my_videos
        """
    )
    parser.add_argument('url', help='Douyin video URL or share link')
    parser.add_argument('output_dir', nargs='?', default='.', help='Output directory (default: current)')
    parser.add_argument('--headless', action='store_true', default=True,
                        help='Run headless (default: True)')
    parser.add_argument('--no-headless', dest='headless', action='store_false',
                        help='Show browser window')
    parser.add_argument('--debug', action='store_true',
                        help='Save debug data (API response, screenshot)')
    args = parser.parse_args()

    target_url = args.url.strip()
    output_dir = args.output_dir
    os.makedirs(output_dir, exist_ok=True)

    safe_print("=" * 60)
    safe_print("Douyin Video Downloader")
    safe_print(f"Target : {target_url}")
    safe_print(f"Output : {os.path.abspath(output_dir)}")
    safe_print("=" * 60)

    async with async_playwright() as pw:
        # Use system Edge browser - no need to install Chromium separately
        browser = await pw.chromium.launch(
            headless=args.headless,
            channel='msedge',
            args=[
                '--disable-blink-features=AutomationControlled',
                '--no-sandbox',
                '--disable-dev-shm-usage',
            ]
        )

        context = await browser.new_context(
            user_agent=(
                'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                'AppleWebKit/537.36 (KHTML, like Gecko) '
                'Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0'
            ),
            viewport={'width': 1920, 'height': 1080},
            locale='zh-CN',
        )

        # Anti-detection scripts
        await context.add_init_script("""
            Object.defineProperty(navigator, 'webdriver', { get: () => undefined });
            Object.defineProperty(navigator, 'plugins', { get: () => [1, 2, 3, 4, 5] });
            Object.defineProperty(navigator, 'languages', { get: () => ['zh-CN', 'zh', 'en'] });
            window.chrome = { runtime: {}, loadTimes: function(){}, csi: function(){} };
        """)

        page = await context.new_page()
        api_detail_data = None

        # --- Response interceptor ---
        async def handle_response(response):
            nonlocal api_detail_data
            url = response.url
            # Target the detail API that contains video metadata
            if '/aweme/v1/web/aweme/detail/' in url and response.status == 200:
                try:
                    text = await response.text()
                    if 1000 < len(text) < 5000000:
                        api_detail_data = text
                        tm = re.search(r'"desc"\s*:\s*"([^"]{2,500})"', text)
                        title_preview = tm.group(1)[:60] if tm else '(no title)'
                        safe_print(f"  [CAPTURED] Detail API ({len(text)} chars) | Title: {title_preview}")
                except Exception as e:
                    safe_print(f"  [WARN] Error reading detail API: {e}")

        page.on('response', handle_response)

        try:
            # Step 1: Navigate to page
            safe_print("\n[Step 1/4] Navigating to page...")
            await page.goto(target_url, wait_until='domcontentloaded', timeout=30000)
            final_url = page.url
            safe_print(f"  Final URL: {final_url}")

            # Extract aweme_id from URL if present
            aweme_id = None
            id_match = re.search(r'/video/(\d{10,})', final_url)
            if id_match:
                aweme_id = id_match.group(1)

            # Step 2: Wait for detail API
            safe_print("[Step 2/4] Waiting for detail API response...")
            for i in range(20):
                if api_detail_data:
                    break
                await asyncio.sleep(1)
                sys.stdout.write(f'\r  Waiting... {i+1}s')
                sys.stdout.flush()
            else:
                # Fallback: check RENDER_DATA in page source
                safe_print("\n  API not captured, trying RENDER_DATA fallback...")
                await page.wait_for_timeout(3000)
                rd = await page.evaluate("""() => {
                    const el = document.getElementById('RENDER_DATA');
                    if (!el) return null;
                    try { return decodeURIComponent(el.textContent); } catch(e) { return el.textContent; }
                }""")
                if rd and len(rd) > 500:
                    api_detail_data = rd
                    safe_print(f"  Using RENDER_DATA ({len(rd)} chars)")

            if not api_detail_data:
                safe_print("\n[ERROR] Failed to capture any video data!")
                safe_print("  The page may require login or the link is invalid.")
                if args.debug:
                    screenshot_path = os.path.join(output_dir, 'debug_screenshot.png')
                    await page.screenshot(path=screenshot_path, full_page=True)
                    safe_print(f"  Screenshot saved: {screenshot_path}")
                return

            # Save debug data if requested
            if args.debug:
                debug_path = os.path.join(output_dir, 'debug_api_response.json')
                with open(debug_path, 'w', encoding='utf-8') as f:
                    f.write(api_detail_data[:300000])
                safe_print(f"  Debug API data saved: {debug_path}")

            # Step 3: Parse video information
            safe_print("\n[Step 3/4] Parsing video info...")

            # --- Parse structured JSON for metadata ---
            author_name = None
            full_desc = None
            try:
                api_json = json.loads(api_detail_data)
                aweme = api_json.get('aweme_detail') or api_json.get('awemeDetail', {})

                # Author
                author_info = aweme.get('author', {})
                if isinstance(author_info, dict):
                    author_name = author_info.get('nickname')

                # Description/title
                full_desc = aweme.get('desc')

                # Aweme ID
                if not aweme_id:
                    aweme_id = aweme.get('aweme_id')

                # Create time
                create_ts = aweme.get('create_time', 0)
                if create_ts:
                    try:
                        create_dt = datetime.fromtimestamp(create_ts)
                        safe_print(f"  Published: {create_dt.strftime('%Y-%m-%d %H:%M:%S')}")
                    except (ValueError, OSError):
                        pass

                # Duration
                duration_ms = aweme.get('video', {}).get('duration') if isinstance(aweme.get('video'), dict) else 0
                if duration_ms:
                    secs = int(duration_ms / 1000)
                    safe_print(f"  Duration: {secs // 60}:{secs % 60:02d}")

            except (json.JSONDecodeError, KeyError):
                safe_print("  [WARN] Could not parse JSON structure, using regex fallback")

            # Regex fallback for title if JSON parse failed
            if not full_desc:
                tm = re.search(r'"desc"\s*:\s*"([^"]{2,500})"', api_detail_data)
                if tm:
                    full_desc = tm.group(1)

            if not author_name:
                am = re.search(r'"nickname"\s*:\s*"([^"]{1,100})"', api_detail_data)
                if am:
                    author_name = am.group(1)

            safe_print(f"  Author : {author_name or 'unknown'}")
            safe_print(f"  Title  : {(full_desc or '')[:80]}")
            safe_print(f"  ID     : {aweme_id or 'unknown'}")

            # --- Extract video URLs ---
            video_urls = []

            # Pattern A: playAddr -> urlList array (primary pattern from web API)
            pa_blocks = re.findall(
                r'"playAddr"\s*(?:\{[^}]*?)?"urlList"\s*:\s*\[((?:\s*"(?:[^"]+)"\s*,?\s*)+)\]',
                api_detail_data
            )
            for block in pa_blocks:
                urls_in_block = re.findall(r'"(https?://[^"]+)"', block)
                video_urls.extend(urls_in_block)

            # Pattern B: play_addr (underscore variant)
            pa_und = re.findall(
                r'"play_addr"\s*(?:\{[^}]*?)?"url_list"\s*:\s*\[((?:\s*"(?:[^"]+)"\s*,?\s*)+)\]',
                api_detail_data
            )
            for block in pa_und:
                urls_in_block = re.findall(r'"(https?://[^"]+)"', block)
                video_urls.extend(urls_in_block)

            # Pattern C: downloadAddr / download_addr
            for dl_pat in [
                r'"downloadAddr"\s*:\s*\{[^}]*"url"\s*:\s*"(https?://[^"]+)"',
                r'"download_addr"\s*:\s*\{[^}]*"url"\s*:\s*"(https?://[^"]+)"',
            ]:
                dl_m = re.search(dl_pat, api_detail_data)
                if dl_m:
                    video_urls.append(dl_m.group(1))

            # Pattern D: CDN domains (douyinvod / bytevod)
            cdn_urls = re.findall(
                r'(https?://(?:v\d+-web-[a-z]+\.douyinvod\.com|v[a-z0-9-]+\.bytevod\.com)[^\s"<>\']*)',
                api_detail_data
            )
            video_urls.extend(cdn_urls)

            # Pattern E: Any .mp4 URL
            mp4_urls = re.findall(r'(https?://[^\s"<>\']+\.mp4[^\s"<>\']*)', api_detail_data)
            video_urls.extend(mp4_urls)

            # Deduplicate preserving order
            seen = set()
            unique_urls = []
            for u in video_urls:
                base = u.split('?')[0]
                if base not in seen and len(u) > 20:
                    seen.add(base)
                    unique_urls.append(u)

            safe_print(f"\n  Found {len(unique_urls)} candidate video URL(s)")

            # Select best URL: prefer CDN domains
            selected_url = None
            for u in unique_urls:
                if any(d in u.lower() for d in ['douyinvod', 'bytevod']):
                    selected_url = u
                    break
            if not selected_url and unique_urls:
                selected_url = unique_urls[0]

            if not selected_url:
                safe_print("\n[ERROR] No video URL found in API data!")
                safe_print("  This might be a live stream, private video, or deleted content.")
                return

            safe_print(f"\n  Selected CDN: {selected_url[:100]}...")

            # --- Generate filename ---
            # Format: author_title_short_aweme_id.mp4
            title_part = sanitize_filename(full_desc, max_len=50) if full_desc else 'video'
            author_part = sanitize_filename(author_name, max_len=30) if author_name else 'unknown'
            id_part = str(aweme_id) if aweme_id else ''

            filename = f"{author_part}_{title_part}"
            if id_part:
                filename += f"_{id_part}"
            filename += ".mp4"
            save_path = os.path.join(output_dir, filename)

            safe_print(f"\n{'='*60}")
            safe_print("VIDEO INFO")
            safe_print(f"  File  : {filename}")
            safe_print(f"  Path  : {os.path.abspath(save_path)}")
            safe_print("=" * 60)

            # Step 4: Download
            safe_print("\n[Step 4/4] Downloading video...")
            ok = False

            # Method A: Browser fetch (same session, handles auth tokens)
            try:
                safe_print("  Using browser fetch (inherits session cookies/tokens)...")

                await page.evaluate("""([url]) => {
                    window.__dl_state = {st:'fetching', err:null, size:0, data:null};
                    fetch(url, {headers:{'Referer':'https://www.douyin.com/'}})
                        .then(r => {
                            window.__dl_state.ct = r.headers.get('content-type');
                            window.__dl_state.cl = r.headers.get('content-length');
                            return r.arrayBuffer();
                        })
                        .then(buf => {
                            window.__dl_state.data = new Uint8Array(buf);
                            window.__dl_state.size = buf.byteLength;
                            window.__dl_state.st = 'done';
                        })
                        .catch(e => {
                            window.__dl_state.err = e.message || String(e);
                            window.__dl_state.st = 'error';
                        });
                }""", [selected_url])

                # Wait for download to complete (max 5 min)
                for i in range(300):
                    await asyncio.sleep(1)
                    st = await page.evaluate("""() => window.__dl_state.st""")
                    sz = await page.evaluate("""() => window.__dl_state.size || 0""")

                    mb = sz / 1048576
                    sys.stdout.write(f'\r  Progress: {mb:.2f} MB [{st}] ({i+1}s)')
                    sys.stdout.flush()

                    if st == 'done':
                        break
                    elif st == 'error':
                        err_msg = await page.evaluate("""() => window.__dl_state.err || '?'""")
                        safe_print(f"\n  Fetch error: {err_msg}")
                        break
                else:
                    safe_print("\n  Timeout waiting for fetch")

                st = await page.evaluate("""() => window.__dl_state.st""")
                if st == 'done':
                    total_sz = await page.evaluate("""() => window.__dl_state.size""")
                    chunk_size = 1024 * 1024  # 1MB chunks for base64 transfer
                    n_chunks = (total_sz + chunk_size - 1) // chunk_size

                    safe_print(f"\n  Writing to disk ({n_chunks} chunks of ~1MB)...")
                    with open(save_path, 'wb') as f:
                        for i in range(n_chunks):
                            s = i * chunk_size
                            e = min(s + chunk_size, total_sz)
                            b64_chunk = await page.evaluate("""([start,end]) => {
                                const slice = window.__dl_state.data.slice(start, end);
                                let binary = '';
                                for (let j = 0; j < slice.length; j++) binary += String.fromCharCode(slice[j]);
                                return btoa(binary);
                            }""", [s, e])
                            f.write(base64.b64decode(b64_chunk))
                            pct = (i + 1) / n_chunks * 100
                            sys.stdout.write(f'\r  Writing: {pct:.1f}%')
                            sys.stdout.flush()

                    final_mb = os.path.getsize(save_path) / 1048576
                    safe_print(f"\n\n  *** SUCCESS! ***")
                    safe_print(f"  File   : {save_path}")
                    safe_print(f"  Size   : {final_mb:.2f} MB")
                    ok = True

            except Exception as e:
                safe_print(f"\n  Browser fetch failed: {e}")

            # Method B: requests library fallback (if available)
            if not ok:
                try:
                    import requests as req_lib
                    safe_print("\n  Trying requests library fallback...")

                    cookies = await context.cookies()
                    sess = req_lib.Session()
                    for c in cookies:
                        d = c.get('domain', '')
                        if any(kw in d for kw in ['douyin', 'bytedance', 'snssdk']):
                            sess.cookies.set(c['name'], c['value'], domain=d)

                    headers = {
                        'User-Agent': (
                            'Mozilla/5.0 (Windows NT 10.0; Win64; x64) '
                            'AppleWebKit/537.36 (KHTML, like Gecko) '
                            'Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0'
                        ),
                        'Referer': 'https://www.douyin.com/',
                        'Accept': '*/*',
                    }

                    resp = sess.get(selected_url, headers=headers, stream=True, timeout=300)
                    resp.raise_for_status()

                    total = int(resp.headers.get('content-length', 0))
                    downloaded = 0
                    with open(save_path, 'wb') as f:
                        for chunk in resp.iter_content(chunk_size=chunk_size):
                            f.write(chunk)
                            downloaded += len(chunk)
                            if total:
                                sys.stdout.write(
                                    f'\r  DL: {downloaded/total*100:.1f}% '
                                    f'({downloaded/1048576:.1f}/{total/1048576:.1f}MB)'
                                )
                                sys.stdout.flush()

                    final_mb = os.path.getsize(save_path) / 1048576
                    safe_print(f"\n  Done! ({final_mb:.2f} MB)")
                    ok = True

                except ImportError:
                    safe_print("  requests library not available, skipping fallback")
                except Exception as e:
                    safe_print(f"  Requests fallback also failed: {e}")

            if ok:
                safe_print("\n" + "=" * 60)
                safe_print("DOWNLOAD COMPLETE!")
                safe_print("=" * 60)
                safe_print(f"\n{os.path.abspath(save_path)}")
            else:
                safe_print("\nAll download methods failed.")

        except Exception as e:
            safe_print(f"\n[FATAL ERROR] {e}")
            import traceback
            traceback.print_exc()
        finally:
            await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
