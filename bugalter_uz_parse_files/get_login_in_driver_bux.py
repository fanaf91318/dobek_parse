from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
import time


def login_and_get_driver(
    email: str,
    password: str,
    base_url: str = "https://buxgalter.uz",
    headless: bool = True,
) -> webdriver.Chrome:
    """
    Chrome webdriver ochadi, saytga kiradi, login qiladi va tayyor driverni qaytaradi.
    Xatolik bo'lsa exception ko'taradi.
    """
    options = webdriver.ChromeOptions()
    if headless:
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1920,1080")

    driver = webdriver.Chrome(options=options)
    driver.maximize_window()

    # 1. Asosiy saytga kirish
    driver.get(base_url)
    time.sleep(2)

    # 2. Login tugmasini bosish
    try:
        login_button = driver.find_element(By.XPATH, "//div[@class='top-bar__user-menu dropdown']")
        login_button.click()
    except Exception:
        # Agar selector noto'g'ri bo'lsa, barcha linklarni tekshirib ko'ramiz
        links = driver.find_elements(By.TAG_NAME, "a")
        for link in links:
            if "login" in link.text.lower():
                link.click()
                break

    print("✅ Login tugmasi bosildi, popup oyna ochilishini kutamiz...")
    time.sleep(3)

    # 3. Popup oynalarni aniqlash
    main_window = driver.current_window_handle
    all_windows = driver.window_handles

    print(f"📊 Jami oynalar: {len(all_windows)}")
    print(f"Asosiy oyna: {main_window}")

    # 4. Yangi popup oynaga o'tish
    if len(all_windows) > 1:
        popup_window = None
        for window in all_windows:
            if window != main_window:
                popup_window = window
                break

        if popup_window is None:
            driver.quit()
            raise RuntimeError("Popup oynasi topilmadi")

        driver.switch_to.window(popup_window)
        print("✅ Popup oynaga o'tildi")
        print(f"URL: {driver.current_url}")
        print(f"Title: {driver.title}")

        try:
            # E-mail inputi
            email_field = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.NAME, "email"))
            )
            email_field.send_keys(email)
            time.sleep(1)
            print("✅ E-mail kiritildi")

            # Next tugmasi
            next_button = driver.find_element(By.XPATH, "//button[@class='btn btn-primary']")
            next_button.click()
            print("✅ Next tugmasi bosildi")

            time.sleep(2)

            # Parol inputi
            password_field = WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.NAME, "password"))
            )
            password_field.send_keys(password)
            print("✅ Parol kiritildi")

            # Login tugmasi
            login_btn = driver.find_element(By.XPATH, "//button[@class='btn btn-primary']")
            login_btn.click()
            print("✅ Login tugmasi bosildi")

            time.sleep(3)

        except Exception as e:
            print(f"❌ Login formasini to'ldirishda xatolik: {e}")
            print("\n📋 Popup oynasidagi HTML (bir qismi):")
            print(driver.page_source[:1000])
            driver.quit()
            raise

        # 6. Asosiy oynaga qaytish
        driver.switch_to.window(main_window)
        print("✅ Asosiy oynaga qaytildi")

        time.sleep(5)  # Login tugashi uchun kutish

        print("🔍 Login tugadi, driver tayyor")
        return driver

    else:
        driver.quit()
        raise RuntimeError("Popup oynasi topilmadi, login bajarilmadi")

        
