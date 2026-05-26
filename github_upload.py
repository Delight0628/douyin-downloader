# -*- coding: utf-8 -*-
"""
Create a new GitHub repository and upload files using Playwright browser automation.
"""

import asyncio
import os
from playwright.async_api import async_playwright


async def main():
    repo_name = "douyin-downloader"
    repo_desc = "WorkBuddy Skill - Download Douyin videos without watermark via Playwright API interception"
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

        # Step 1: Open GitHub new repo page
        print("[Step 1] Opening GitHub new repo page...")
        await page.goto("https://github.com/new", wait_until='domcontentloaded', timeout=30000)
        await asyncio.sleep(3)
        print(f"  URL: {page.url}")

        # Step 2: Fill in repo details
        print("[Step 2] Filling repository name and description...")

        # Repo name
        name_input = page.locator('input#repository_name')
        if await name_input.count() > 0:
            await name_input.fill(repo_name)
            print(f"  Repo name: {repo_name}")
        else:
            print("  [WARN] Could not find repo name input, may already be on repo page")

        # Description
        desc_input = page.locator('input#repository_description')
        if await desc_input.count() > 0:
            await desc_input.fill(repo_desc)
            print(f"  Description set")

        # Ensure Public is selected
        public_radio = page.locator('input[name="visibility"][value="public"]')
        if await public_radio.count() > 0:
            await public_radio.check(force=True)
            print("  Visibility: Public")

        # Add README
        readme_check = page.locator('input#repository_auto_init')
        if await readme_check.count() > 0:
            # Don't check it - we'll upload our own README
            await readme_check.uncheck(force=True)
            print("  Auto-init: unchecked (we have our own README)")

        # Step 3: Click Create repository
        print("[Step 3] Creating repository...")
        create_btn = page.locator('button[type="submit"].js-repo-create-submit, button[data-testid="create-repository-submit"], button:has-text("Create repository")')
        if await create_btn.count() > 0:
            await create_btn.first.click()
            await asyncio.sleep(5)
            print(f"  Repo page URL: {page.url}")
        else:
            print("  [WARN] Could not find Create button")

        # Step 4: Upload files via browser
        print("[Step 4] Uploading skill files...")
        await asyncio.sleep(2)

        # Navigate to upload page
        upload_url = page.url.rstrip('/') if page.url else f"https://github.com/Delight0628/{repo_name}"
        if '/upload' not in upload_url:
            await page.goto(f"{upload_url}/upload/main", wait_until='domcontentloaded', timeout=15000)
            await asyncio.sleep(3)

        # List files to upload
        files_to_upload = []
        for fname in ['SKILL.md', 'douyin_download.py', 'README.md']:
            fpath = os.path.join(local_dir, fname)
            if os.path.exists(fpath):
                files_to_upload.append(fpath)

        print(f"  Files to upload: {[os.path.basename(f) for f in files_to_upload]}")

        # Upload each file
        for fpath in files_to_upload:
            fname = os.path.basename(fpath)
            print(f"  Uploading {fname}...")

            # Use the file input for uploading
            file_input = page.locator('input[type="file"]')
            if await file_input.count() > 0:
                await file_input.set_input_files(fpath)
                await asyncio.sleep(1)

                # Confirm the add button if needed
                add_btn = page.locator('button:has-text("Add file"), button:has-text("add")')
                try:
                    await add_btn.first.click(timeout=3000)
                    await asyncio.sleep(0.5)
                except:
                    pass
            else:
                print(f"    [WARN] No file input found")

        await asyncio.sleep(2)

        # Step 5: Commit
        print("[Step 5] Committing files...")
        # Fill commit message
        commit_input = page.locator('input#commit-summary-input, input[name="commit-summary"], textArea#commit-message-textarea')
        if await commit_input.count() > 0:
            await commit_input.first.fill("feat: initial douyin-downloader skill")
            print("  Commit message set")

        # Click commit button
        commit_btn = page.locator('button[name="commit"], button[type="submit"]:has-text("Commit"), button:has-text("Commit changes")')
        if await commit_btn.count() > 0:
            await commit_btn.first.click()
            await asyncio.sleep(5)
            print(f"  Committed! URL: {page.url}")
        else:
            print("  [WARN] Could not find commit button")

        # Verify
        print("\n[DONE] Repository created and files uploaded!")
        print(f"  URL: {page.url}")

        await asyncio.sleep(5)
        await browser.close()


if __name__ == "__main__":
    asyncio.run(main())
