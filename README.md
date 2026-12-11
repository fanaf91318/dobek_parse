# Buggalter Parse - Selenium XPath Parser

Bu loyiha Selenium orqali veb-saytlardan XPath bo'yicha elementlarni parse qilish uchun yaratilgan.

## O'rnatish

1. Python paketlarini o'rnatish:
```bash
pip install -r requirements.txt
```

2. Chrome/Chromium o'rnatish:
   
   **Windows uchun:**
   - Chrome avtomatik topiladi yoki [Chrome o'rnating](https://www.google.com/chrome/)
   
   **WSL (Windows Subsystem for Linux) uchun:**
   ```bash
   sudo apt-get update
   sudo apt-get install -y chromium-browser
   ```
   Yoki Windows Chrome ni ishlatish (WSL2):
   - Chrome yo'li: `/mnt/c/Program Files/Google/Chrome/Application/chrome.exe`
   - Kod avtomatik topadi

3. ChromeDriver:
   - Avtomatik: `webdriver-manager` paketi avtomatik ravishda ChromeDriver ni yuklab oladi

4. bugalter.uz login ma'lumotlari (`get_content_bux.py`, `parse_publish.py` uchun) environment variable orqali beriladi:
   ```powershell
   $env:BUX_EMAIL = "email@example.com"
   $env:BUX_PASSWORD = "parol"
   ```

## Foydalanish

Skriptni ishga tushirish:
```bash
python parse_elements.py
```

Skript sizdan URL so'raydi. URL ni kiriting va Enter bosing.

## XPath

Hozirgi XPath:
```
//div[@class="submenu-wrapper"]//div[@class="submenu-wrapper"]/ul/li
```

XPath ni o'zgartirish uchun `parse_elements.py` faylida `xpath` o'zgaruvchisini tahrirlang.

## Kod strukturası

- `parse_elements_by_xpath()` - Asosiy parse funksiyasi
- `main()` - Foydalanuvchi interfeysi

## Sozlamalar

`parse_elements_by_xpath()` funksiyasida quyidagi sozlamalarni o'zgartirishingiz mumkin:
- `headless=True/False` - Brauzerni yashirin rejimda ishga tushirish (WSL da avtomatik yoqiladi)
- `wait_time` - Elementlar yuklanishini kutish vaqti

## WSL uchun maxsus sozlamalar

Kod avtomatik ravishda WSL muhitini aniqlaydi va quyidagi sozlamalarni qo'llaydi:
- `--headless` - Yashirin rejim (WSL da zarur)
- `--no-sandbox` - Sandbox o'chiriladi (WSL uchun zarur)
- `--disable-dev-shm-usage` - Shared memory muammosini hal qilish
- `--disable-gpu` - GPU ni o'chirish

Agar Chrome binary topilmasa, kod sizga yechim taklif qiladi.

