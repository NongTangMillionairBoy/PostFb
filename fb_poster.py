import os
import json
import time
import random
import hmac
import hashlib
import struct
import base64
from playwright.sync_api import sync_playwright

# ==========================================
# ข้อมูลของคุณ (คงเดิมครบถ้วน)
# ==========================================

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

POST_MESSAGE = """ลิ้งค์หน้าโปรไฟล์หรือแสกน Qr เลยนะครับ"""
IMAGE_FILES = ["pic1.jpg", "pic2.jpg"]
POSTS_PER_RUN = 10

FB_EMAIL = os.environ.get("FB_EMAIL", "")
FB_PASS = os.environ.get("FB_PASS", "")
FB_2FA = os.environ.get("FB_2FA", "")

# ==========================================
# ฟังก์ชันสร้างรหัส 2FA 6 หลักอัตโนมัติ
# ==========================================
def generate_totp(secret):
    secret = secret.replace(" ", "").upper()
    missing_padding = len(secret) % 8
    if missing_padding:
        secret += '=' * (8 - missing_padding)
    key = base64.b32decode(secret, casefold=True)
    counter = int(time.time() // 30)
    msg = struct.pack(">Q", counter)
    digest = hmac.new(key, msg, hashlib.sha1).digest()
    offset = digest[-1] & 0x0F
    code = struct.unpack(">I", digest[offset:offset + 4])[0] & 0x7FFFFFFF
    return f"{code % 1000000:06d}"

# ==========================================
# ฟังก์ชันจัดการ Cookies และ Auto-Login ด้วย 2FA
# ==========================================
def load_cookies(context, cookie_file="cookies.json"):
    if not os.path.exists(cookie_file):
        return False
    try:
        with open(cookie_file, "r", encoding="utf-8") as f:
            content = f.read().strip()
            if not content:
                return False
            cookies = json.loads(content)
            for c in cookies:
                if "sameSite" in c and c["sameSite"] not in ["Strict", "Lax", "None"]:
                    c["sameSite"] = "Lax"
            context.add_cookies(cookies)
        return True
    except Exception as e:
        print(f"⚠️ โหลด cookies.json ไม่สำเร็จ: {e}", flush=True)
        return False

def save_cookies(context, cookie_file="cookies.json"):
    cookies = context.cookies()
    with open(cookie_file, "w", encoding="utf-8") as f:
        json.dump(cookies, f, ensure_ascii=False, indent=2)
    print("💾 อัปเดตไฟล์ cookies.json ใหม่เรียบร้อย!", flush=True)

def is_logged_in(context):
    # เช็กจาก cookie ที่ชื่อ c_user (ถ้าล็อกอินสำเร็จ Facebook จะสร้างตัวนี้เสมอ)
    cookies = context.cookies()
    return any(c["name"] == "c_user" and c["value"] for c in cookies)

def ensure_logged_in(page, context):
    print("🔍 กำลังตรวจสอบสถานะการล็อกอิน...", flush=True)
    page.goto("https://www.facebook.com/", wait_until="domcontentloaded", timeout=60000)
    time.sleep(5)

    # หาช่องกรอกอีเมลทั้งแบบเก่าและแบบใหม่
    email_box = page.locator("input[name='email'], input[placeholder*='Email'], input[aria-label*='Email'], input[type='text']").first
    pass_box = page.locator("input[name='pass'], input[placeholder*='Password'], input[aria-label*='Password'], input[type='password']").first

    if not is_logged_in(context) or pass_box.count() > 0:
        print("🔄 ยังไม่ได้ล็อกอิน กำลังทำ Auto-Login ด้วย 2FA...", flush=True)
        if not FB_EMAIL or not FB_PASS:
            raise Exception("❌ ไม่พบ FB_EMAIL หรือ FB_PASS ใน GitHub Secrets!")

        # พิมพ์อีเมลและรหัสผ่านทีละตัวอักษรให้เหมือนคนพิมพ์
        email_box.click()
        time.sleep(0.5)
        email_box.fill("")
        page.keyboard.type(FB_EMAIL, delay=50)
        time.sleep(1)

        pass_box.click()
        time.sleep(0.5)
        pass_box.fill("")
        page.keyboard.type(FB_PASS, delay=50)
        time.sleep(1)

        # กดปุ่ม Log in หรือกด Enter
        login_btn = page.locator("button[name='login'], div[role='button']:has-text('Log in'), button:has-text('Log in'), div[role='button']:has-text('เข้าสู่ระบบ')").first
        if login
