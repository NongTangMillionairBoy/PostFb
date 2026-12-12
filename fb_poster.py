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
    cookies = context.cookies()
    return any(c["name"] == "c_user" and c["value"] for c in cookies)

def ensure_logged_in(page, context):
    print("🔍 กำลังตรวจสอบสถานะการล็อกอิน...", flush=True)
    page.goto("https://www.facebook.com/", wait_until="domcontentloaded", timeout=60000)
    time.sleep(5)

    # หาช่องกรอกอีเมลและรหัสผ่าน (รองรับทั้งหน้า Login เก่าและดีไซน์ใหม่)
    email_box = page.locator("input[name='email'], input[placeholder*='Email'], input[aria-label*='Email'], input[type='text']").first
    pass_box = page.locator("input[name='pass'], input[placeholder*='Password'], input[aria-label*='Password'], input[type='password']").first

    if not is_logged_in(context) or pass_box.count() > 0:
        print("🔄 ยังไม่ได้ล็อกอิน กำลังทำ Auto-Login ด้วย 2FA...", flush=True)
        if not FB_EMAIL or not FB_PASS:
            raise Exception("❌ ไม่พบ FB_EMAIL หรือ FB_PASS ใน GitHub Secrets!")

        # คลิกและพิมพ์อีเมลทีละตัวอักษร
        email_box.click()
        time.sleep(0.5)
        email_box.fill("")
        page.keyboard.type(FB_EMAIL, delay=50)
        time.sleep(1)

        # คลิกและพิมพ์รหัสผ่านทีละตัวอักษร
        pass_box.click()
        time.sleep(0.5)
        pass_box.fill("")
        page.keyboard.type(FB_PASS, delay=50)
        time.sleep(1)

        # กดปุ่ม Log in หรือกด Enter
        login_btn = page.locator("button[name='login'], div[role='button']:has-text('Log in'), button:has-text('Log in'), div[role='button']:has-text('เข้าสู่ระบบ')").first
        if login_btn.count() > 0:
            login_btn.click()
        else:
            page.keyboard.press("Enter")

        print("⏳ กดเข้าสู่ระบบแล้ว รอหน้าตรวจสอบ 2FA...", flush=True)
        time.sleep(10)

        # เช็กว่าถามหารหัส 2FA หรือไม่
        otp_box = page.locator("input[name='approvals_code'], input[placeholder*='Code'], input[aria-label*='Code'], input[type='text']").first
        if not is_logged_in(context) and otp_box.count() > 0 and FB_2FA:
            otp_code = generate_totp(FB_2FA)
            print(f"🔐 กำลังกรอกรหัส 2FA: {otp_code}", flush=True)

            otp_box.click()
            time.sleep(0.5)
            otp_box.fill("")
            page.keyboard.type(otp_code, delay=60)
            time.sleep(1)

            continue_btn = page.locator("button:has-text('Continue'), div[role='button']:has-text('Continue'), button:has-text('ดำเนินการต่อ'), div[role='button']:has-text('ดำเนินการต่อ')").first
            if continue_btn.count() > 0:
                continue_btn.click()
            else:
                page.keyboard.press("Enter")

            time.sleep(10)

            # กดบันทึกเบราว์เซอร์ (Save Browser / Trust this device) หากมีขึ้นมา
            try:
                trust_btn = page.locator(
                    "button:has-text('Save'), div[role='button']:has-text('Save'), "
                    "button:has-text('Continue'), div[role='button']:has-text('Continue'), "
                    "button:has-text('บันทึก'), div[role='button']:has-text('บันทึก'), "
                    "button:has-text('ดำเนินการต่อ'), div[role='button']:has-text('ดำเนินการต่อ')"
                ).first
                if trust_btn.is_visible(timeout=5000):
                    trust_btn.click()
                    time.sleep(6)
            except:
                pass

        # เช็กอีกรอบว่ามี cookie c_user เกิดขึ้นหรือยัง
        if not is_logged_in(context):
            page.screenshot(path="error_login_failed.png")
            raise Exception("❌ Auto-Login ไม่สำเร็จ (ดูรูป error_login_failed.png ใน Artifacts)")

        print("✅ Auto-Login สำเร็จจริง!", flush=True)
        save_cookies(context)
    else:
        print("✅ Cookies ยังใช้งานได้ปกติ!", flush=True)

# ==========================================
# ส่วนการทำงานหลักของบอท
# ==========================================
def post_to_groups():
    target_groups = random.sample(GROUP_URLS, min(POSTS_PER_RUN, len(GROUP_URLS)))

    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        context = browser.new_context(
            viewport={"width": 1280, "height": 800},
            user_agent="Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36"
        )

        load_cookies(context)
        page = context.new_page()

        ensure_logged_in(page, context)

        for idx, url in enumerate(target_groups, 1):
            try:
                print(f"[{idx}/{len(target_groups)}] กำลังเข้าไปที่กลุ่ม: {url}", flush=True)
                page.goto(url, wait_until="domcontentloaded", timeout=60000)
                time.sleep(random.uniform(6, 9))

                post_box = page.locator(
                    "span:has-text('เขียนอะไรบางอย่าง'), "
                    "span:has-text('Write something'), "
                    "span:has-text('คุณกำลังคิดอะไรอยู่'), "
                    "span:has-text('What\\'s on your mind'), "
                    "span:has-text('สร้างโพสต์สาธารณะ'), "
                    "span:has-text('Create a public post'), "
                    "span:has-text('เริ่มการพูดคุย'), "
                    "span:has-text('Start a discussion'), "
                    "div[role='button']:has-text('เขียนอะไรบางอย่าง'), "
                    "div[role='button']:has-text('Write something')"
                ).first
                post_box.click(timeout=15000)
                time.sleep(random.uniform(3, 5))

                page.keyboard.type(POST_MESSAGE, delay=random.randint(50, 100))
                time.sleep(random.uniform(2, 4))

                if IMAGE_FILES:
                    file_input = page.locator("div[role='dialog'] input[type='file']").first
                    valid_paths = [os.path.abspath(img) for img in IMAGE_FILES if os.path.exists(img)]
                    if valid_paths:
                        file_input.set_input_files(valid_paths)
                        print(f"กำลังอัปโหลดรูปภาพจำนวน {len(valid_paths)} รูป...", flush=True)
                        time.sleep(random.uniform(10, 15))
                    else:
                        print("ไม่พบไฟล์รูปภาพที่ระบุ ข้ามไปโพสต์เฉพาะข้อความ...", flush=True)

                post_btn = page.locator("div[role='dialog'] div[aria-label='โพสต์'], div[role='dialog'] div[aria-label='Post']").first
                post_btn.click(timeout=15000)
                print(f"✅ โพสต์สำเร็จ: {url}", flush=True)

                if idx < len(target_groups):
                    sleep_time = random.randint(115, 125)
                    print(f"พัก {sleep_time} วินาที (~2 นาที) ก่อนไปกลุ่มถัดไป...\n", flush=True)
                    time.sleep(sleep_time)

            except Exception as e:
                print(f"❌ เกิดข้อผิดพลาดที่กลุ่ม {url}: {e}", flush=True)
                page.screenshot(path=f"error_group_{idx}.png")
                time.sleep(10)

        save_cookies(context)
        browser.close()

if __name__ == "__main__":
    post_to_groups()
