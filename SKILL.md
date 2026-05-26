---
name: douyin-downloader
description: >
  最稳定的抖音视频下载工具。支持通过视频链接或分享链接下载无水印抖音视频，
  使用 Playwright + 系统 Edge 浏览器拦截 API 数据提取真实视频地址。
  触发词：下载抖音、抖音视频下载、爬取抖音视频、保存抖音视频、douyin download、
  抖音去水印、抓取抖音、下载抖音链接中的视频
---

# Douyin Video Downloader

Download Douyin (TikTok China) videos by intercepting the web API via Playwright browser automation.

## When to Use This Skill

Use this skill when the user wants to:
- Download a video from Douyin (抖音) given a URL or share link
- Save a Douyin video without watermark to local disk
- Batch download multiple Douyin videos (loop over URLs)

**Trigger phrases**: "下载抖音", "抖音视频", "爬取抖音", "douyin download", "保存这个抖音视频"

## How It Works

### Core Mechanism

Douyin's anti-scraping returns obfuscated JavaScript for non-browser requests. The solution:

1. **Launch headless Edge browser** (uses system-installed Edge, `channel='msedge'`)
2. **Navigate to target URL** (supports both `douyin.com/video/xxx` and share links like `v.douyin.com/xxx`)
3. **Intercept `/aweme/v1/web/aweme/detail/` XHR API** — this endpoint returns full video metadata including CDN addresses in JSON format (`aweme_detail` key)
4. **Extract `playAddr -> urlList` array** from the API response — contains 20+ CDN video URLs (douyinvod.com domains)
5. **Download via browser fetch** — uses the same browser session so auth tokens are automatically included, then base64-chunks the data back to Python disk I/O

### Key Technical Details

| Aspect | Detail |
|--------|--------|
| Browser | System Edge (`msedge` channel), no separate Chromium install needed |
| Anti-detection | `webdriver=undefined`, fake plugins/languages, chrome runtime object |
| API Target | `/aweme/v1/web/aweme/detail/` (XHR response interception) |
| Video URL Source | `playAddr.urlList[]` array in `aweme_detail` JSON |
| Download Method | Browser `fetch()` with Referer header → base64 chunk transfer → file write |
| Fallback | `requests` library with extracted cookies (if available) |

## Usage

### Basic Command

```bash
python scripts/douyin_download.py "<url>" [output_dir]
```

### Examples

```bash
# Share link
python scripts/douyin_download.py "https://v.douyin.com/lY-FLSvVfCY/"

# Direct URL
python scripts/douyin_download.py "https://www.douyin.com/video/7629152534262844681" ./videos

# With debug mode (saves API response + screenshot)
python scripts/douyin_download.py "https://v.douyin.com/xxx/" ./output --debug
```

### Arguments

| Argument | Required | Default | Description |
|----------|----------|---------|-------------|
| `url` | Yes | - | Douyin video URL or short share link |
| `output_dir` | No | `.` | Directory to save downloaded video(s) |
| `--debug` | No | False | Save API response JSON and page screenshot for debugging |

## Filename Convention

Generated filename follows this pattern:

```
{author}_{title_shortened}_{aweme_id}.mp4
```

Example: `龙虾噜噜_为什么中转站能有50的净利润_7629152534262844681.mp4`

Rules:
- Author nickname sanitized (no invalid chars)
- Title truncated to 50 chars, hashtags stripped (`#xxx` removed)
- Aweme ID appended for uniqueness
- All Windows-invalid characters replaced with underscore

## Workflow for WorkBuddy Agent

When a user provides a Douyin video link to download:

1. **Check prerequisites**: Ensure Playwright is installed (`pip install playwright`)
2. **Run the script**: Execute with user-provided URL, default output to workspace
3. **Verify result**: Check that `.mp4` file exists and has reasonable size (>100KB)
4. **Deliver file**: Use `deliver_attachments` to send the video to user
5. **Handle failures**:
   - If no API data captured: try `--debug` flag, check screenshot for login wall / captcha
   - If video URL not found: content may be live stream, private, or deleted
   - If download fails: try alternative URL from the candidate list

## Prerequisites

```bash
# Python dependencies
pip install playwright
# Note: Uses system Edge browser (channel='msedge'), no need for:
# python -m playwright install chromium
```

## Known Limitations

- **No login required** for most public videos (API works without authentication)
- **Private/deleted videos** cannot be downloaded (API returns empty/error)
- **Live streams** are not supported (no static video URL)
- Some videos behind stricter **login walls** may require cookie injection
- Large videos (>500MB) may hit browser memory limits during base64 transfer

## Troubleshooting

| Symptom | Likely Cause | Solution |
|---------|-------------|----------|
| No API data captured | Page blocked by login/captcha | Run with `--debug`, check screenshot |
| File < 100KB | Wrong URL captured (not video) | Check debug API JSON, verify playAddr extraction |
| `msedge` channel error | Edge not installed | Install Edge or change to `chromium` (requires `playwright install chromium`) |
| Timeout on fetch | Slow CDN / large file | Increase timeout constants in script |
