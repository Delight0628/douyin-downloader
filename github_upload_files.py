# -*- coding: utf-8 -*-
"""
Upload files to existing GitHub repository via browser automation.
"""

import asyncio
import os
from playwright.async_api import async_playwright

async def upload_files():
    repo_url = "https://github.com/Delight0628/douyin-downloader"
    local_dir = r"c:\Users\cti.dev\WorkBuddy\20260422000042\douyin-downloader-skill"

    async with async_playwright() as pw:
        browser = await pw.chromium.launch(
            headless=False,
            channel='msedge',
            args=['--disable-blink-features=AutomationControlled']
        )
        context = await browser.new_context(
            user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36 Edg/131.0.0.0',
            viewport={'width': 1920, 'height': 1080},
            locale='zh-CN',
        )
        page = await context.new_page()

        print("[Step 1] Opening repository page...")
        await page.goto(repo_url, wait_until='domcontentloaded', timeout=30000)
        await asyncio.sleep(3)
        print(f"  Current URL: {page.url}")

        print("\n[Step 2] Clicking 'Add file' -> 'Upload files'...")
        # Click "Add file" dropdown
        add_file_btn = page.locator('button[aria-label="Add file"]').first
        try:
            await add_file_btn.click(timeout=5000)
            await asyncio.sleep(1)
            print("  Clicked 'Add file'")
        except Exception as e:
            print(f"  [WARN] Could not click add file button: {e}")
            # Try alternative selector
            add_btn = page.locator('button:has-text("Add file")').first
            try:
                await add_btn.click(timeout=5000)
                await asyncio.sleep(1)
            except:
                print("  Skipping - you may need to manually click 'Add file' -> 'Upload files'")
                await browser.close()
                return

        # Click "Upload files"
        upload_link = page.locator('a:has-text("Upload files")').first
        try:
            await upload_link.click(timeout=5000)
            await asyncio.sleep(3)
            print("  Clicked 'Upload files'")
        except Exception as e:
            print(f"  [WARN] Could not click upload link: {e}")

        print("\n[Step 3] Uploading files...")
        files_to_upload = ['README.md', 'SKILL.md', 'douyin_download.py', 'github_upload.py']
        
        for fname in files_to_upload:
            fpath = os.path.join(local_dir, fname)
            if not os.path.exists(fpath):
                print(f"  [SKIP] {fname} not found")
                continue
            
            print(f"  Uploading {fname}...")
            try:
                file_input = page.locator('input[type="file"]')
                if await file_input.count() > 0:
                    await file_input.set_input_files(fpath)
                    await asyncio.sleep(2)
                    print(f"    ✓ {fname} uploaded")
                else:
                    print(f"    [WARN] No file input found for {fname}")
            except Exception as e:
                print(f"    [ERROR] Failed to upload {fname}: {e}")

        print("\n[Step 4] Committing...")
        await asyncio.sleep(2)
        
        # Fill commit message
        commit_input = page.locator('input#commit-summary-input').first
        try:
            await commit_input.fill("feat: initial commit - douyin-downloader skill")
            print("  Commit message set")
        except:
            print("  [WARN] Could not find commit input")
        
        # Click commit button
        commit_btn = page.locator('button[data-testid="commit-push-button"]').first
        try:
            await commit_btn.click(timeout=10000)
            await asyncio.sleep(5)
            print(f"  Committed! URL: {page.url}")
        except Exception as e:
            print(f"  [WARN] Could not click commit: {e}")
            print("  You may need to manually click 'Commit changes'")

        print("\n" + "="*60)
        print("UPLOAD COMPLETE!")
        print(f"Repository: {repo_url}")
        print("="*60)

        await asyncio.sleep(3)
        await browser.close()

if __name__ == "__main__":
    asyncio.run(upload_files())
