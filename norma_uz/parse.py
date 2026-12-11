import re
import csv
import psycopg2
from tqdm import tqdm
from selenium import webdriver
from concurrent.futures import ThreadPoolExecutor, as_completed
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

# 1. Ma'lumotlar bazasi sozlamalari
DB_CONFIG = {
    "dbname": "dobek_datasets",
    "user": "postgres",
    "host": "127.0.0.1",
    "port": "5433"  # Sizning holatingizda 5433
}

def get_driver(headless: bool = True):
    options = webdriver.ChromeOptions()
    if headless:
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1920,1080")

    options.add_argument("--no-sandbox")
    options.add_argument("--disable-dev-shm-usage")
    options.add_argument("--disable-gpu")
    options.add_argument("--disable-blink-features=AutomationControlled")
    options.add_experimental_option("excludeSwitches", ["enable-automation"])
    options.add_experimental_option('useAutomationExtension', False)

    driver = webdriver.Chrome(options=options)
    return driver

# 2. Bazada URL bor-yo'qligini tekshirish funksiyasi
def is_url_exists(cur, url):
    cur.execute("SELECT 1 FROM news_data WHERE url = %s", (url,))
    return cur.fetchone() is not None

def get_links_from_single_page(url):
    driver = get_driver()
    links = []
    article_xpath = '//div[@class="categoryItems"]//div[@class="item"]/a'
    try:
        driver.get(url)
        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.XPATH, article_xpath)))
        articles = driver.find_elements(By.XPATH, article_xpath)
        links = [art.get_attribute('href') for art in articles if art.get_attribute('href')]
    except:
        pass
    finally:
        driver.quit()
    return links[:28] # Norma.uz odatda bitta sahifada 28 tagacha maqola chiqaradi

def get_content_from_single_news(url):
    driver = get_driver()
    result = {"new_url": url, "content": ""}
    content_xpath = '//div[@class="article"]'
    try:
        driver.get(url)
        WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.XPATH, content_xpath)))
        content_div = driver.find_element(By.XPATH, content_xpath)
        result["content"] = " ".join(content_div.text.strip().split())
    except:
        pass
    finally:
        driver.quit()
    return result

def main():
    # Bazaga ulanish
    conn = psycopg2.connect(**DB_CONFIG)
    cur = conn.cursor()
    
    base_url = "https://www.norma.uz/oz/"
    print("=== Norma.uz Incremental Parser (DB-Check) ===")
    
    # 1-Bosqich: Faqat yangi linklarni aniqlash
    print("1. Yangi maqolalar qidirilmoqda...")
    new_news_links = []
    stop_parsing = False
    
    # Bizga barcha 300+ sahifani ko'rish shart emas, 
    # chunki yangi maqolalar har doim 1-sahifadan boshlanadi
    for p in range(1, 20): 
        if stop_parsing:
            break
            
        page_url = f"{base_url}?page={p}&limit=28" if p > 1 else base_url
        print(f"Sahifa {p} tekshirilmoqda...")
        
        page_links = get_links_from_single_page(page_url)
        if not page_links:
            break
            
        for link in page_links:
            if is_url_exists(cur, link):
                print(f"Oldin olingan maqolaga yetib keldik: {link}")
                print("Parsing to'xtatildi.")
                stop_parsing = True
                break
            else:
                new_news_links.append(link)

    if not new_news_links:
        print("Yangi maqolalar topilmadi. Hamma ma'lumotlar bazada mavjud.")
        cur.close()
        conn.close()
        return

    print(f"Topilgan yangi maqolalar soni: {len(new_news_links)}")

    # 2-Bosqich: Yangi maqolalar kontentini olish (Parallel)
    print("\n2. Yangi kontentlar yuklanmoqda...")
    with ThreadPoolExecutor(max_workers=2) as executor:
        futures = [executor.submit(get_content_from_single_news, url) for url in new_news_links]
        
        for future in tqdm(as_completed(futures), total=len(futures), desc="Yuklanmoqda"):
            data = future.result()
            if data["content"]:
                # Darhol bazaga yozamiz
                try:
                    cur.execute(
                        "INSERT INTO news_data (url, content) VALUES (%s, %s) ON CONFLICT (url) DO NOTHING",
                        (data["new_url"], data["content"])
                    )
                    conn.commit()
                except Exception as e:
                    print(f"Bazaga yozishda xato: {e}")
                    conn.rollback()

    print(f"\nIsh muvaffaqiyatli yakunlandi! Bazaga {len(new_news_links)} ta yangi maqola qo'shildi.")
    cur.close()
    conn.close()

if __name__ == "__main__":
    main()