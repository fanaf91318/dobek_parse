import csv
import time
from tqdm import tqdm
from selenium import webdriver
from concurrent.futures import ThreadPoolExecutor, as_completed
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.common.exceptions import TimeoutException, NoSuchElementException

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


def get_links_from_single_page(url):
    """Bitta sahifaga kirib, undagi yangilik linklarini oladi."""
    driver = get_driver()
    links = []
    article_xpath = '//article[@class="news-card_news__qjYn_"]/a'
    
    try:
        driver.get(url)
        # Elementlar yuklanishini kutish
        try:
            WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.XPATH, article_xpath)))
        except:
            pass 

        articles = driver.find_elements(By.XPATH, article_xpath)
        for art in articles:
            try:
                link = art.get_attribute('href')
                if not link:
                    # Ichki <a> tagni qidirish
                    a_elems = art.find_elements(By.TAG_NAME, 'a')
                    if a_elems:
                        link = a_elems[0].get_attribute('href')
                
                if link:
                    links.append(link)
            except:
                continue
    except Exception as e:
        pass
    finally:
        driver.quit()
    return links

def get_content_from_single_news(url):
    """Bitta yangilikka kirib, contentni oladi."""
    driver = get_driver()
    result = {"new_url": url, "content": ""}
    content_xpath = '//div[@class="body_body__zxQsX"]'
    
    try:
        driver.get(url)
        try:
            WebDriverWait(driver, 10).until(EC.presence_of_element_located((By.XPATH, content_xpath)))
            content_div = driver.find_element(By.XPATH, content_xpath)
            text = content_div.text.strip()
            result["content"] = " ".join(text.split())
        except:
            pass
    except:
        pass
    finally:
        driver.quit()
    return result

def main():
    base_url = "https://gov.uz/oz/soliq/news/news"
    print("=== Soliq.uz Parser (Simple Parallel with File Saving) ===")
    
    # 1. Sahifalar sonini aniqlash
    # --------------------------------------------------------------------------------
    print("1. Sahifalar soni aniqlanmoqda (Stage 1)...")
    driver = get_driver()
    last_page_number = 1
    
    try:
        driver.get(base_url)
        pagination_xpath = '//button[@class="mantine-focus-auto pagination_control__Vrggi m_326d024a mantine-Pagination-control m_87cf2631 mantine-UnstyledButton-root"]'
        WebDriverWait(driver, 15).until(EC.presence_of_element_located((By.XPATH, pagination_xpath)))
        
        buttons = driver.find_elements(By.XPATH, pagination_xpath)
        if len(buttons) >= 2:
            target_button = buttons[-2]
            last_page_number = int(target_button.text.strip())
        print(f"Jami sahifalar: {last_page_number}")
    except Exception as e:
        print(f"Sahifa sonini aniqlashda xatolik: {e}")
    finally:
        driver.quit()

    # Sahifa linklarini yasash va faylga saqlash
    page_urls = [base_url]
    for i in range(2, last_page_number + 1):
        page_urls.append(f"{base_url}?page={i}")
    
    stage1_filename = "stage1_pages.txt"
    with open(stage1_filename, 'w', encoding='utf-8') as f:
        for url in page_urls:
            f.write(url + "\n")
            
    print(f"Stage 1 yakunlandi! {len(page_urls)} ta sahifa linki '{stage1_filename}' fayliga saqlandi.")

    # 2. Linklarni yig'ish (Parallel)
    # --------------------------------------------------------------------------------
    print(f"\n2. Yangilik linklari yig'ilmoqda (Stage 2)...")
    all_news_links = []
    
    with ThreadPoolExecutor(max_workers=2) as executor:
        # Har bir URL uchun alohida task
        futures = [executor.submit(get_links_from_single_page, url) for url in page_urls]
        
        for future in tqdm(as_completed(futures), total=len(futures), desc="Parsing Pages"):
            page_links = future.result()
            all_news_links.extend(page_links)
            
    # Dublikatlarni o'chirish
    all_news_links = list(set(all_news_links))
    
    stage2_filename = "stage2_news_links.txt"
    with open(stage2_filename, 'w', encoding='utf-8') as f:
        for link in all_news_links:
            f.write(link + "\n")
            
    print(f"Stage 2 yakunlandi! {len(all_news_links)} ta unikal yangilik linki '{stage2_filename}' fayliga saqlandi.")

    # 3. Contentni yig'ish (Parallel) va CSV ga saqlash
    # --------------------------------------------------------------------------------
    print("\n3. Yangiliklar kontenti olinmoqda (Stage 3)...")
    
    csv_filename = "parse_results.csv"
    csv_headers = ["new_url", "content"]
    
    # Faylni tozalash va header yozish
    with open(csv_filename, 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=csv_headers)
        writer.writeheader()
    
    buffer = []
    checkpoint_threshold = 100
    
    with ThreadPoolExecutor(max_workers=2) as executor:
        # Har bir yangilik linki uchun alohida task
        futures = [executor.submit(get_content_from_single_news, url) for url in all_news_links]
        
        for future in tqdm(as_completed(futures), total=len(futures), desc="Downloading Content"):
            data = future.result()
            buffer.append(data)
            
            # Checkpoint: har 100 ta yig'ilganda yozish
            if len(buffer) >= checkpoint_threshold:
                with open(csv_filename, 'a', newline='', encoding='utf-8') as f:
                    writer = csv.DictWriter(f, fieldnames=csv_headers)
                    writer.writerows(buffer)
                buffer = [] # bufferni tozalash
                
    # Qolgan ma'lumotlarni yozish
    if buffer:
        with open(csv_filename, 'a', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=csv_headers)
            writer.writerows(buffer)
            
    print(f"\nParsing to'liq yakunlandi! Natija: {csv_filename}")

if __name__ == "__main__":
    main()