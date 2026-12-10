import json
import time
import random
import os
from playwright.sync_api import sync_playwright

# ==========================================
# แก้ไขข้อมูลของคุณเฉพาะในกรอบนี้เท่านั้น
# ==========================================

# 1. ใส่ลิงก์กลุ่ม Facebook ที่ต้องการโพสต์
GROUP_URLS = [
    "https://www.facebook.com/groups/621450605698751",
    "https://www.facebook.com/groups/238301987376347",
    "https://www.facebook.com/groups/385922872903986",
    "https://www.facebook.com/groups/1162564061078276",
    "https://www.facebook.com/groups/282828658787913",
    "https://www.facebook.com/groups/148273294905674",
    "https://www.facebook.com/groups/2237220083129481",
    "https://www.facebook.com/groups/1361688727511394",
    "https://www.facebook.com/groups/1415376798885934",
    "https://www.facebook.com/groups/1017138858707243",
    "https://www.facebook.com/groups/3033832800014335",
    "https://www.facebook.com/groups/1154367665252049",
    "https://www.facebook.com/groups/1475847217876561",
    "https://www.facebook.com/groups/876516256638046",
    "https://www.facebook.com/groups/1483670562250868",
    "https://www.facebook.com/groups/613547186170463",
    "https://www.facebook.com/groups/903924907507372",
]

# 2. ใส่ข้อความที่จะโพสต์
POST_MESSAGE = """ลิ้งค์หน้าโปรไฟล์หรือแสกน Qr เลยนะครับ"""

# 3. ใส่ชื่อไฟล์รูปภาพ 2 รูปที่อัปโหลดขึ้น GitHub (แก้ไขจุดผิดให้แล้ว)
IMAGE_FILES = ["pic1.jpg", "pic2.jpg"]

# จำนวนกลุ่มที่จะสุ่มโพสต์ในแต่ละรอบ (แนะนำ 4-5 กลุ่ม เพื่อป้องกันบัญชีโดนแบน)
POSTS_PER_RUN = 10

# ==========================================
# ส่วนการทำงานของบอท (ไม่ต้องแก้ไข)
# ==========================================

def load_cookies(context, cookie_file="cookies.json"):
    with open(cookie_file, "r", encoding="utf-8") as f:
        cookies = json.load(f)
        for c in cookies:
            if "sameSite" in c and c["sameSite"] not in ["Strict", "Lax", "None"]:
                c["sameSite"] = "Lax"
        context.add_cookies(cookies)

def post_to_groups():
    # สุ่มเลือกกลุ่มจากรายการทั้งหมดตามจำนวน POSTS_PER_RUN
    target_groups = random.sample(GROUP_URLS, min(POSTS_PER_RUN, len(GROUP_URLS)))

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        )
        
        load_cookies(context)
        page = context.new_page()

        for url in target_groups:
            try:
                print(f"กำลังเข้าไปที่กลุ่ม: {url}")
                page.goto(url, wait_until="networkidle", timeout=60000)
                time.sleep(random.uniform(4, 7))

                # คลิกช่อง "เขียนอะไรบางอย่าง..."
                post_box = page.locator("span:has-text('เขียนอะไรบางอย่าง'), span:has-text('Write something')").first
                post_box.click()
                time.sleep(random.uniform(3, 5))

                # พิมพ์ข้อความ
                page.keyboard.type(POST_MESSAGE, delay=random.randint(50, 120))
                time.sleep(random.uniform(2, 4))

                # อัปโหลดรูปภาพทั้ง 2 รูปพร้อมกัน
                if IMAGE_FILES:
                    file_input = page.locator("div[role='dialog'] input[type='file']").first
                    valid_paths = [os.path.abspath(img) for img in IMAGE_FILES if os.path.exists(img)]
                    if valid_paths:
                        file_input.set_input_files(valid_paths)
                        print(f"กำลังอัปโหลดรูปภาพจำนวน {len(valid_paths)} รูป...")
                        # รอ 10-15 วินาที ให้รูปทั้ง 2 รูปอัปโหลดเสร็จสมบูรณ์
                        time.sleep(random.uniform(10, 15))
                    else:
                        print("ไม่พบไฟล์รูปภาพที่ระบุ ข้ามไปโพสต์เฉพาะข้อความ...")

                # กดปุ่ม "โพสต์"
                post_btn = page.locator("div[aria-label='โพสต์'], div[aria-label='Post']").first
                post_btn.click()
                print(f"โพสต์สำเร็จ: {url}")

                # หน่วงเวลาห่างจากโพสต์ถัดไป ~2 นาที (ประมาณ 115-125 วินาที)
                sleep_time = random.randint(115, 125)
                print(f"พัก {sleep_time} วินาที (~2 นาที) ก่อนไปกลุ่มถัดไป...\n")
                time.sleep(sleep_time)

            except Exception as e:
                print(f"เกิดข้อผิดพลาดที่กลุ่ม {url}: {e}")
                time.sleep(30)

        browser.close()

if __name__ == "__main__":
    post_to_groups()
