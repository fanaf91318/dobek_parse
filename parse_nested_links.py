from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException
import pandas as pd
import json
import time
import os
from tqdm import tqdm
from datetime import datetime


def get_driver(headless: bool = True):
    """
    Selenium WebDriver yaratadi.
    
    Args:
        headless (bool): Headless mode yoqilishi kerakmi
    
    Returns:
        webdriver.Chrome: Chrome driver
    """
    options = webdriver.ChromeOptions()
    if headless:
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1920,1080")
    
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)
    
    driver = webdriver.Chrome(options=options)
    driver.maximize_window()
    
    return driver


def get_links_from_current_page(driver: webdriver.Chrome):
    """
    Hozirgi sahifadan barcha linklarni oladi.
    XPath: //tr[@class="dd-table__main-item"]//a[@class="lx_link"]
    
    Args:
        driver (webdriver.Chrome): Selenium driver
    
    Returns:
        list: Topilgan linklar ro'yxati
    """
    link_xpath = '//tr[@class="dd-table__main-item"]//a[@class="lx_link"]'
    
    try:
        # Linklar yuklanishini kutish
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH, link_xpath))
            )
        except TimeoutException:
            # Linklar topilmasa, bo'sh ro'yxat qaytaradi
            return []
        
        # XPath orqali linklarni topish
        elements = driver.find_elements(By.XPATH, link_xpath)
        
        links = []
        for element in elements:
            try:
                href = element.get_attribute('href')
                if href:
                    links.append(href)
            except Exception:
                continue
        
        return links
        
    except Exception as e:
        print(f"      ❌ Linklar olishda xatolik: {e}")
        return []


def has_next_page(driver: webdriver.Chrome):
    """
    Keyingi sahifa mavjudligini tekshiradi.
    XPath: //a[@id="ucFoundActsControl_LinkButton1"]
    
    Args:
        driver (webdriver.Chrome): Selenium driver
    
    Returns:
        tuple: (bool, element) - Keyingi sahifa bor yoki yo'q va button elementi
    """
    pagination_xpath = '//a[@id="ucFoundActsControl_LinkButton1"]'
    
    try:
        elements = driver.find_elements(By.XPATH, pagination_xpath)
        
        if elements:
            # Birinchi ko'ringan va aktiv elementni topish
            for element in elements:
                if element.is_displayed() and element.is_enabled():
                    return True, element
        
        return False, None
        
    except Exception:
        return False, None


def parse_single_page(driver: webdriver.Chrome, page_url: str, delay: float = 1.0):
    """
    Bitta page URL dan barcha linklarni extract qiladi.
    Pagination bor bo'lsa, barcha sahifalarni aylanib chiqadi.
    
    Args:
        driver (webdriver.Chrome): Selenium driver
        page_url (str): Parsing qilinadigan URL
        delay (float): Har bir request orasidagi kutish vaqti (sekund)
    
    Returns:
        list: Extract qilingan barcha linklar
    """
    all_links = []
    page_count = 0
    max_pages = 1000  # Cheksiz loop dan himoya qilish
    
    try:
        # 1. Birinchi sahifani ochish
        driver.get(page_url)
        time.sleep(2)  # Sahifa yuklanishini kutish
        
        # 2. Birinchi sahifadan linklarni olish
        page_count += 1
        print(f"   📄 Page {page_count}")
        links = get_links_from_current_page(driver)
        all_links.extend(links)
        print(f"      ✅ {len(links)} ta link topildi")
        
        # 3. Pagination orqali keyingi sahifalarni aylanib chiqish
        while page_count < max_pages:
            time.sleep(delay)  # Server yukini kamaytirish uchun
            
            # Keyingi sahifa borligini tekshirish
            has_next, next_button = has_next_page(driver)
            
            if not has_next:
                # Keyingi sahifa yo'q, barcha sahifalar ko'rib chiqildi
                print(f"   ℹ️  Keyingi sahifa topilmadi")
                break
            
            try:
                # Keyingi sahifa buttonini bosish
                print(f"   🔄 Keyingi sahifaga o'tilmoqda...")
                driver.execute_script("arguments[0].click();", next_button)
                time.sleep(3)  # Content yuklanishini kutish
                
                # Yangi content yuklanishini kutish
                try:
                    WebDriverWait(driver, 10).until(
                        EC.presence_of_element_located(
                            (By.XPATH, '//tr[@class="dd-table__main-item"]//a[@class="lx_link"]')
                        )
                    )
                except TimeoutException:
                    pass
                
                # Yangi sahifadan linklarni olish
                page_count += 1
                print(f"   📄 Page {page_count}")
                links = get_links_from_current_page(driver)
                all_links.extend(links)
                print(f"      ✅ {len(links)} ta link topildi")
                
            except Exception as e:
                print(f"      ⚠️ Pagination click qilishda xatolik: {e}")
                break
        
        print(f"   📊 Jami {page_count} ta page ko'rib chiqildi")
        
    except Exception as e:
        print(f"   ❌ {page_url} dan ma'lumot olishda xatolik: {e}")
    
    # Duplikatlarni olib tashlash
    all_links = list(set(all_links))
    
    return all_links


def load_urls_from_json(json_file: str):
    """
    JSON fayldan nested URL larni o'qiydi.
    Format: [{"url": "...", "nested": ["link1", "link2", ...]}, ...]
    
    Args:
        json_file (str): JSON fayl yo'li
    
    Returns:
        list: Nested URL lar ro'yxati
    """
    try:
        with open(json_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        # JSON tuzilishidan nested linklarni olish
        nested_urls = []
        
        if isinstance(data, list):
            for item in data:
                if isinstance(item, dict) and 'nested' in item:
                    # Har bir nested array ichidagi linklar
                    if isinstance(item['nested'], list):
                        nested_urls.extend(item['nested'])
        
        return nested_urls
        
    except Exception as e:
        print(f"❌ JSON faylni o'qishda xatolik: {e}")
        return []


def save_checkpoint(results: list, checkpoint_num: int, checkpoint_dir: str = "lex_uz_sublinks"):
    """
    Checkpoint ni saqlaydi (har 100 ta linkdan keyin).
    
    Args:
        results (list): Saqlash uchun natijalar
        checkpoint_num (int): Checkpoint raqami
        checkpoint_dir (str): Checkpoint saqlash uchun papka
    """
    # Papkani yaratish (agar yo'q bo'lsa)
    os.makedirs(checkpoint_dir, exist_ok=True)
    
    # JSON formatida saqlash
    json_file = os.path.join(checkpoint_dir, f"checkpoint_{checkpoint_num}.json")
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=4)
    
    # CSV formatida saqlash
    csv_file = os.path.join(checkpoint_dir, f"checkpoint_{checkpoint_num}.csv")
    csv_data = []
    for item in results:
        base_url = item.get('base_url', '')
        sublinks = item.get('sublinks', [])
        count = item.get('count', 0)
        
        if sublinks:
            for sublink in sublinks:
                csv_data.append({
                    'base_url': base_url,
                    'sublink': sublink,
                    'total_count': count
                })
        else:
            csv_data.append({
                'base_url': base_url,
                'sublink': '',
                'total_count': 0
            })
    
    df = pd.DataFrame(csv_data)
    df.to_csv(csv_file, index=False, encoding='utf-8-sig')
    
    print(f"\n💾 Checkpoint {checkpoint_num} saqlandi ({len(results)} ta URL)")


def parse_all_pages(json_file: str = "lex_uz_nested_links.json", delay: float = 1.0, headless: bool = True, 
                    checkpoint_interval: int = 100, checkpoint_dir: str = "lex_uz_sublinks"):
    """
    JSON fayldan barcha URL larni o'qib, har biridan linklarni extract qiladi.
    Har 100 ta linkdan keyin checkpoint saqlaydi.
    
    Args:
        json_file (str): JSON fayl yo'li
        delay (float): Har bir request orasidagi kutish vaqti (sekund)
        headless (bool): Headless mode yoqilishi kerakmi
        checkpoint_interval (int): Checkpoint saqlash intervali
        checkpoint_dir (str): Checkpoint saqlash uchun papka
    
    Returns:
        list: Barcha extract qilingan ma'lumotlar
    """
    # JSON fayldan URL larni o'qish
    urls = load_urls_from_json(json_file)
    
    if not urls:
        print("❌ JSON fayldan URL lar topilmadi")
        return []
    
    print(f"✅ {len(urls)} ta URL topildi\n")
    
    # Selenium driver yaratish
    driver = get_driver(headless=headless)
    
    results = []
    checkpoint_count = 0
    
    try:
        for idx, url in enumerate(tqdm(urls, desc="URL larni parse qilish"), start=1):
            print(f"\n🔍 [{idx}/{len(urls)}] Parsing: {url}")
            
            # Har bir URL dan barcha linklarni olish
            extracted_links = parse_single_page(driver, url, delay=delay)
            
            results.append({
                'base_url': url,
                'sublinks': extracted_links,
                'count': len(extracted_links)
            })
            
            print(f"   ✅ {len(extracted_links)} ta link extract qilindi")
            
            # Har checkpoint_interval ta linkdan keyin barcha natijalarni checkpoint sifatida saqlash
            if idx % checkpoint_interval == 0:
                checkpoint_count += 1
                save_checkpoint(results, checkpoint_count, checkpoint_dir)
                print(f"📊 Progress: {idx}/{len(urls)} ta URL parse qilindi")
    
    finally:
        # Driver ni yopish
        driver.quit()
        print("\n✅ Driver yopildi")
        
        # Oxirgi checkpoint (agar qolgan linklar bo'lsa va checkpoint qilinmagan bo'lsa)
        if len(results) % checkpoint_interval != 0:
            checkpoint_count += 1
            save_checkpoint(results, checkpoint_count, checkpoint_dir)
            print(f"💾 Oxirgi checkpoint saqlandi")
    
    return results


def save_results(results: list, output_prefix: str = "parsed_links"):
    """
    Natijalarni JSON va CSV formatida saqlaydi.
    
    Args:
        results (list): Saqlash uchun natijalar
        output_prefix (str): Fayl nomi prefiksi
    """
    if not results:
        print("\n⚠️ Saqlash uchun ma'lumotlar topilmadi")
        return
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # 1. JSON formatida saqlash
    json_file = f"{output_prefix}_{timestamp}.json"
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=4)
    
    print(f"\n✅ JSON fayl saqlandi: {json_file}")
    
    # 2. CSV formatida saqlash
    csv_file = f"{output_prefix}_{timestamp}.csv"
    
    # CSV uchun ma'lumotlarni tayyorlash
    csv_data = []
    for item in results:
        base_url = item.get('base_url', '')
        sublinks = item.get('sublinks', [])
        count = item.get('count', 0)
        
        # Har bir sublink uchun alohida qator
        if sublinks:
            for sublink in sublinks:
                csv_data.append({
                    'base_url': base_url,
                    'sublink': sublink,
                    'total_count': count
                })
        else:
            # Agar sublink bo'lmasa, faqat base_url ni saqlash
            csv_data.append({
                'base_url': base_url,
                'sublink': '',
                'total_count': 0
            })
    
    # CSV ga yozish
    df = pd.DataFrame(csv_data)
    df.to_csv(csv_file, index=False, encoding='utf-8-sig')
    
    print(f"✅ CSV fayl saqlandi: {csv_file}")
    
    # Statistikalar
    total_links = sum(item['count'] for item in results)
    print(f"\n📊 Statistikalar:")
    print(f"   - Jami URL lar: {len(results)}")
    print(f"   - Jami extract qilingan linklar: {total_links}")
    print(f"   - O'rtacha linklar soni: {total_links / len(results) if results else 0:.2f}")
    
    # Eng ko'p linklari bo'lgan URL lar
    sorted_results = sorted(results, key=lambda x: x['count'], reverse=True)
    print(f"\n🔝 Eng ko'p linklari bo'lgan 5 ta URL:")
    for i, item in enumerate(sorted_results[:5], 1):
        print(f"   {i}. {item['base_url']} - {item['count']} ta link")


if __name__ == "__main__":
    # Barcha URL lardan ma'lumotlarni extract qilish
    print("🚀 URL larni parse qilish boshlandi...\n")
    print("💡 Har 100 ta linkdan keyin checkpoint saqlanadi: lex_uz_sublinks/ papkasida\n")
    
    results = parse_all_pages(
        json_file="lex_uz_nested_links.json",  # JSON fayl nomi
        delay=1.0,
        headless=True,  # False qilib qo'yish mumkin, browser ko'rinishini ko'rish uchun
        checkpoint_interval=100,  # Har 100 ta linkdan keyin checkpoint
        checkpoint_dir="lex_uz_sublinks"  # Checkpoint papkasi
    )
    
    # Yakuniy natijalarni saqlash
    save_results(results, output_prefix="parsed_links_final")

