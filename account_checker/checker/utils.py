from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import time
import requests
from django.conf import settings


# ==== X ====
def check_x_account_exists(login_input: str) -> str:
    chrome_options = Options()
    chrome_options.add_argument("--headless")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)

    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=chrome_options)
    try:
        driver.get("https://twitter.com/login")
        wait = WebDriverWait(driver, 20)

        user_input = wait.until(EC.presence_of_element_located((By.NAME, "text")))
        user_input.send_keys(login_input)
        user_input.send_keys(Keys.RETURN)
        time.sleep(3)
        page_source = driver.page_source.lower()

        if "couldn’t find your account" in page_source or "не вдалося знайти ваш обліковий запис" in page_source:
            return "❌ Акаунт не знайдено"
        if any(txt in page_source for txt in [
            "unusual login attempts", "confirm your identity",
            "незвичні спроби входу", "підтвердьте свою особу"
        ]):
            return "✅ Акаунт існує (підозріла активність)"
        try:
            wait.until(EC.presence_of_element_located((By.NAME, "password")))
            if "@" not in login_input and not login_input.startswith("+"):
                return f"✅ Акаунт існує\n🔗 https://twitter.com/{login_input}"
            return "✅ Акаунт існує"
        except:
            pass
        return "❌ Невизначена ситуація. Можливо, Twitter блокує запити."
    except Exception as e:
        return f"⚠️ Помилка: {str(e)}"
    finally:
        driver.quit()


# ==== TikTok ====
def check_tiktok_username(username: str) -> str:
    url = f"https://www.tiktok.com/@{username}"
    options = Options()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--no-sandbox")
    options.add_argument("--headless=new")
    driver = webdriver.Chrome(options=options)
    try:
        driver.get(url)
        time.sleep(3)
        body = driver.find_element(By.TAG_NAME, "body").text
        if "Не вдалося знайти акаунт" in body or "Couldn't find this account" in body:
            return "❌ Акаунт не знайдено."
        else:
            return "✅ Акаунт існує."
    except Exception as e:
        return f"⚠ Помилка: {e}"
    finally:
        driver.quit()

def check_tiktok_email(email: str) -> str:
    url = "https://www.tiktok.com/login/email/forget-password"
    options = Options()
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_argument("--headless=new")
    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    driver = webdriver.Chrome(service=Service(ChromeDriverManager().install()), options=options)
    driver.get(url)

    try:
        email_input = WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.NAME, "email"))
        )
        email_input.clear()
        email_input.send_keys(email)

        send_button = WebDriverWait(driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//button[contains(., 'Надіслати код')]"))
        )
        time.sleep(1)
        send_button.click()
        time.sleep(3)

        status_span = WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.XPATH, "//span[@role='status']"))
        )
        status_text = status_span.text.strip()

        if "ще не зареєстровано" in status_text or "not registered yet" in status_text.lower():
            return f"❌ Email не прив'язаний до TikTok: {email}"
        elif "дійсну ел. адресу" in status_text.lower():
            return f"⚠️ Email має неправильний формат: {email}"
        else:
            return f"✅ Email прив'язаний до TikTok: {email}"

    except Exception as e:
        return f"⚠️ Не вдалося точно визначити. Можливо акаунт є: {email}\nПомилка: {e}"

    finally:
        driver.quit()

def check_tiktok_phone(phone: str) -> str:
    return f"⚠️ Перевірка TikTok phone неможлива на даному етапі"

def check_leak(data: str) -> str:
    api_key = getattr(settings, "LEAKCHECK_API_KEY", "").strip()
    if not api_key:
        return "⚠️ Не налаштовано LEAKCHECK_API_KEY у settings.py або .env"

    dtype = "email" if "@" in data else "phone"
    url = "https://leakcheck.io/api/public"
    params = {"key": api_key, "check": data.strip(), "type": dtype}

    try:
        r = requests.get(url, params=params, timeout=20)
        if r.status_code == 200:
            j = r.json()
            if j.get("found"):
                return f"🔴 Дані ЗНАЙДЕНІ у витоках ({len(j.get('sources', []) or [])} джерел)"
            return "🟢 Даних не знайдено у публічних витоках"
        if r.status_code == 401:
            return "❌ Невірний або недійсний API ключ (401)"
        return f"⚠️ Статус: {r.status_code}"
    except Exception as e:
        return f"⚠️ Помилка: {e}"