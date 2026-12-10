name: Facebook Group Auto Poster

on:
  schedule:
    # ตั้งเวลาทำงาน (ใช้เวลา UTC ซึ่งช้ากว่าไทย 7 ชั่วโมง)
    # ตัวอย่าง: '0 2 * * *' คือ 02:00 UTC = 09:00 น. เวลาไทย
    - cron: '0 2 * * *'
    - cron: '0 11 * * *' # 18:00 น. เวลาไทย
  workflow_dispatch: # เพิ่มปุ่มให้กดสั่งรันด้วยตัวเองได้ตลอดเวลา

jobs:
  run-bot:
    runs-on: ubuntu-latest
    steps:
      - name: ดึงโค้ดจาก Repository
        uses: actions/checkout@v4

      - name: ตั้งค่า Python
        uses: actions/setup-python@v5
        with:
          python-version: '3.10'

      - name: ติดตั้ง Playwright และ Chromium
        run: |
          pip install playwright
          playwright install chromium
          playwright install-deps

      - name: รันบอทโพสต์กลุ่ม
        run: python fb_poster.py
