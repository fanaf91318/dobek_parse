from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import json
import time
from datetime import datetime
import os


def parse_elements_by_xpath(url, xpath, wait_time=10):
    """
    Selenium orqali URL dan XPath bo'yicha elementlar ro'yxatini olish
    
    Args:
        url (str): Parse qilinadigan sayt URL'i
        xpath (str): Elementlarni topish uchun XPath
        wait_time (int): Elementlar yuklanishini kutish vaqti (sekund)
    
    Returns:
        list: Topilgan elementlar ro'yxati
    """
    # Chrome driver sozlamalari
    chrome_options = Options()
    # chrome_options.add_argument('--headless')  # Brauzerni yashirin rejimda ishga tushirish (ixtiyoriy)
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--window-size=1920,1080')
    
    driver = None
    try:
        # Chrome WebDriver ni yaratish (webdriver-manager avtomatik yuklab oladi)
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        
        # URL ga o'tish
        print(f"Saytga kirilmoqda: {url}")
        driver.get(url)
        
        # Elementlar yuklanishini kutish
        print(f"Elementlar yuklanishini kutish ({wait_time} sekund)...")
        wait = WebDriverWait(driver, wait_time)
        
        # XPath orqali elementlarni topish
        elements = wait.until(
            EC.presence_of_all_elements_located((By.XPATH, xpath))
        )
        
        print(f"Topildi: {len(elements)} ta element")
        
        # Elementlar ma'lumotlarini olish - faqat idx va a tegidagi href
        elements_data = []
        for idx, element in enumerate(elements, 1):
            try:
                # Element ichidan a tegini topish
                link_element = element.find_element(By.TAG_NAME, 'a')
                href_link = link_element.get_attribute('href')
                
                element_data = {
                    'element_idx': idx,
                    'element_href': href_link if href_link else None
                }
                elements_data.append(element_data)
                
                print(f"\nElement {idx}:")
                print(f"  Href: {element_data['element_href']}")
                
            except Exception as e:
                # Agar a teg topilmasa yoki href bo'lmasa
                print(f"Element {idx} da a teg yoki href topilmadi: {e}")
                elements_data.append({
                    'element_idx': idx,
                    'element_href': None
                })
        
        return elements_data
        
    except Exception as e:
        print(f"Xatolik yuz berdi: {e}")
        return []
        
    finally:
        # Brauzerni yopish
        if driver:
            driver.quit()
            print("\nBrauzer yopildi.")


def main():
    """
    Asosiy funksiya - bu yerda URL va XPath ni o'zgartirishingiz mumkin
    """
    # Parse qilinadigan sayt URL'i
    url = input("Sayt URL'ini kiriting: ").strip()
    
    if not url:
        print("URL kiritilmadi!")
        return
    
    # XPath
    xpath = '//div[@class="submenu-wrapper"]//div[@class="submenu-wrapper"]/ul/li'
    
    # Elementlarni parse qilish
    elements = parse_elements_by_xpath(url, xpath)
    
    # Natijalarni ko'rsatish
    print("\n" + "="*50)
    print("PARSE NATIJALARI")
    print("="*50)
    print(f"Jami topilgan elementlar: {len(elements)}")
    
    # Natijalarni ko'rsatish
    print("\nElementlar ro'yxati:")
    for elem in elements:
        print(json.dumps(elem, ensure_ascii=False, indent=2))
    
    # Natijalarni JSON faylga saqlash
    if elements:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"parse_results_{timestamp}.json"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(elements, f, ensure_ascii=False, indent=2)
            
            file_path = os.path.abspath(filename)
            print(f"\n✅ Natijalar saqlandi: {filename}")
            print(f"📁 Fayl yo'li: {file_path}")
        except Exception as e:
            print(f"\n❌ JSON faylga yozishda xatolik: {e}")
    else:
        print("\n⚠️ Saqlash uchun natijalar topilmadi.")

    
if __name__ == "__main__":
    main()

