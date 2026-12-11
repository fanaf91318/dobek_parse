from lxml import html
import requests
import csv
import time
import os
import json
import logging
from datetime import datetime
from urllib.parse import urlparse, urljoin, urlencode, parse_qs, urlunparse
from tqdm import tqdm


# Logging sozlamalari
def setup_logging():
    """
    Logging ni sozlash - ham consolega, ham faylga yozadi
    """
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    log_filename = f"publish_qa_log_{timestamp}.txt"
    
    # Logging formatini sozlash
    log_format = '%(asctime)s - %(levelname)s - %(message)s'
    date_format = '%Y-%m-%d %H:%M:%S'
    
    # Root logger ni sozlash
    logging.basicConfig(
        level=logging.INFO,
        format=log_format,
        datefmt=date_format,
        handlers=[
            logging.FileHandler(log_filename, encoding='utf-8'),
            logging.StreamHandler()  # Console uchun
        ]
    )
    
    return log_filename


logger = logging.getLogger(__name__)


def get_page_content(url, timeout=10):
    """
    Berilgan URL dan HTML content olish
    
    Args:
        url (str): Tekshiriladigan URL
        timeout (int): Request timeout (sekund)
    
    Returns:
        tuple: (tree: lxml ElementTree, success: bool)
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()
        tree = html.fromstring(response.content)
        return tree, True
    except Exception as e:
        logger.warning(f"  ⚠️ URL dan content olishda xatolik: {e}")
        return None, False


def get_links_from_page(url, xpath, timeout=10):
    """
    Berilgan sahifadan linklarni olish
    
    Args:
        url (str): Tekshiriladigan URL
        xpath (str): Linklarni topish uchun XPath
        timeout (int): Request timeout (sekund)
    
    Returns:
        list: Linklar ro'yxati
    """
    links = []
    tree, success = get_page_content(url, timeout)
    
    if not success:
        return links
    
    try:
        # Linklarni XPath orqali topish
        elements = tree.xpath(xpath)
        
        # Har bir elementdan href atributini olish
        for element in elements:
            try:
                href = element.get('href')
                if href:
                    # Agar relative URL bo'lsa, absolute URL ga aylantirish
                    absolute_url = urljoin(url, href)
                    links.append(absolute_url)
            except Exception:
                continue
        
        return links
    except Exception as e:
        logger.warning(f"  ⚠️ Linklarni olishda xatolik: {e}")
        return []


def find_deepest_urls(base_url, xpath, delay=0.5):
    """
    Base URL dan rekursiv ravishda eng chuqur URL larni topish
    Har bir URL dan linklar topilguncha ichma-ich kirib boradi
    
    Args:
        base_url (str): Asosiy URL
        xpath (str): Linklarni topish uchun XPath
        delay (float): Har bir so'rov orasidagi pauza (sekund)
    
    Returns:
        list: Eng chuqur URL lar ro'yxati
    """
    deepest_urls = []
    visited_urls = set()
    
    def recursive_find(url):
        """
        Rekursiv funksiya: URL dan linklar topilguncha ichma-ich kirib boradi
        """
        if url in visited_urls:
            return
        
        visited_urls.add(url)
        logger.info(f"  🔍 Tekshirilmoqda: {url}")
        
        # URL dan linklarni olish
        links = get_links_from_page(url, xpath)
        time.sleep(delay)
        
        if not links:
            # Agar linklar topilmasa, bu eng chuqur URL
            logger.info(f"  ✅ Eng chuqur URL topildi: {url}")
            deepest_urls.append(url)
            return
        
        # Agar linklar topilsa, har biriga rekursiv kirish
        logger.info(f"  📋 {len(links)} ta link topildi, ichma-ich kirilmoqda...")
        for link in links:
            if link not in visited_urls:
                recursive_find(link)
    
    logger.info(f"🔍 Asosiy sahifadan linklar olinmoqda: {base_url}")
    
    # Asosiy sahifadan birinchi darajadagi linklarni olish
    first_level_links = get_links_from_page(base_url, xpath)
    time.sleep(delay)
    
    if not first_level_links:
        logger.warning("⚠️ Asosiy sahifada linklar topilmadi!")
        return []
    
    logger.info(f"✅ Asosiy sahifada {len(first_level_links)} ta link topildi\n")
    
    # Har bir birinchi darajadagi link uchun rekursiv qidirish
    for idx, link in enumerate(tqdm(first_level_links, desc="URL lar tekshirilmoqda"), 1):
        logger.info(f"\n[{idx}/{len(first_level_links)}]")
        recursive_find(link)
    
    # Duplikatlarni olib tashlash
    unique_urls = []
    seen = set()
    for url in deepest_urls:
        if url not in seen:
            seen.add(url)
            unique_urls.append(url)
    
    return unique_urls


def check_pagination_and_generate_url(url, pagination_xpath='//ul[@class="pagination pagination-sm"]/li', timeout=10):
    """
    Sahifada pagination bor-yo'qligini tekshirish va yangi URL generate qilish
    
    Args:
        url (str): Tekshiriladigan URL
        pagination_xpath (str): Pagination elementlarini topish uchun XPath
        timeout (int): Request timeout (sekund)
    
    Returns:
        tuple: (has_pagination: bool, new_url: str or None)
    """
    tree, success = get_page_content(url, timeout)
    
    if not success:
        return False, None
    
    try:
        # Pagination elementlarini topish
        pagination_elements = tree.xpath(pagination_xpath)
        
        if not pagination_elements or len(pagination_elements) <= 2:
            # Pagination yo'q yoki yetarli emas
            return False, None
        
        # Elementlar sonidan 2 ni ayirish
        count = len(pagination_elements) - 2
        
        if count <= 0:
            return False, None
        
        # limit = (count - 2) * 15
        limit = count * 15
        
        # URL ni parse qilish
        parsed_url = urlparse(url)
        query_params = parse_qs(parsed_url.query)
        
        # Yangi parametrlarni qo'shish (page har doim 1)
        query_params['page'] = ['1']
        query_params['limit'] = [str(limit)]
        
        # Yangi query string yaratish
        new_query = urlencode(query_params, doseq=True)
        
        # Yangi URL yaratish
        new_url = urlunparse((
            parsed_url.scheme,
            parsed_url.netloc,
            parsed_url.path,
            parsed_url.params,
            new_query,
            parsed_url.fragment
        ))
        
        return True, new_url
        
    except Exception as e:
        logger.warning(f"  ⚠️ Pagination tekshirishda xatolik: {e}")
        return False, None


def get_content_links_from_url(url, content_xpath='//ul[@class="rec-selected__content-item"]//a', 
                                pagination_xpath='//ul[@class="pagination pagination-sm"]/li', 
                                timeout=10):
    """
    Berilgan URL dan content linklarni olish
    Avval pagination tekshiriladi, keyin content linklar olinadi
    
    Args:
        url (str): Tekshiriladigan URL
        content_xpath (str): Content linklarni topish uchun XPath
        pagination_xpath (str): Pagination elementlarini topish uchun XPath
        timeout (int): Request timeout (sekund)
    
    Returns:
        dict: {
            'base_url': str,
            'element_count': int,
            'element_links': list
        }
    """
    # Avval pagination tekshirish va yangi URL generate qilish
    has_pagination, new_url = check_pagination_and_generate_url(url, pagination_xpath, timeout)
    
    if has_pagination and new_url:
        logger.info(f"  📄 Pagination topildi, yangi URL: {new_url}")
        url_to_use = new_url
    else:
        url_to_use = url
    
    # Content linklarni olish
    content_links = get_links_from_page(url_to_use, content_xpath, timeout)
    if len(content_links) == 0:
            logger.info(f"2-XPATH i bilan content linklarni olish")
            content_links = get_links_from_page(url_to_use, '//div[@class="inner_no_margin"]//a', timeout)

    result = {
        'base_url': url,
        'element_count': len(content_links),
        'element_links': content_links
    }
    
    return result


def save_links_to_csv(links, filename=None):
    """
    Linklarni CSV faylga saqlash
    
    Args:
        links (list): Saqlanadigan linklar ro'yxati
        filename (str): CSV fayl nomi (agar None bo'lsa, avtomatik yaratiladi)
    """
    if not filename:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"publish_qa_links_{timestamp}.csv"
    
    try:
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            # Header yozish
            writer.writerow(['link'])
            # Linklarni yozish
            for link in links:
                writer.writerow([link])
        
        file_path = os.path.abspath(filename)
        logger.info(f"\n✅ Linklar saqlandi: {filename}")
        logger.info(f"📁 Fayl yo'li: {file_path}")
        logger.info(f"📊 Jami linklar soni: {len(links)}")
        
        return filename
        
    except Exception as e:
        logger.error(f"\n❌ CSV faylga yozishda xatolik: {e}")
        return None


def save_results_to_csv_and_json(results, csv_filename=None, json_filename=None):
    """
    Natijalarni CSV va JSON faylga saqlash
    
    Args:
        results (list): Saqlanadigan natijalar ro'yxati
        csv_filename (str): CSV fayl nomi (agar None bo'lsa, avtomatik yaratiladi)
        json_filename (str): JSON fayl nomi (agar None bo'lsa, avtomatik yaratiladi)
    """
    if not results:
        logger.warning("⚠️ Saqlash uchun natijalar topilmadi.")
        return
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # CSV faylga saqlash
    if not csv_filename:
        csv_filename = f"publish_qa_results_{timestamp}.csv"
    
    try:
        with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            writer = csv.writer(csvfile)
            # Header yozish
            writer.writerow(['base_url', 'element_count', 'element_links'])
            # Natijalarni yozish
            for result in results:
                # element_links ni string formatda yozish
                links_str = ', '.join(result['element_links'])
                writer.writerow([
                    result['base_url'],
                    result['element_count'],
                    links_str
                ])
        
        csv_path = os.path.abspath(csv_filename)
        logger.info(f"\n✅ CSV natijalar saqlandi: {csv_filename}")
        logger.info(f"📁 Fayl yo'li: {csv_path}")
        
    except Exception as e:
        logger.error(f"\n❌ CSV faylga yozishda xatolik: {e}")
    
    # JSON faylga saqlash
    if not json_filename:
        json_filename = f"publish_qa_results_{timestamp}.json"
    
    try:
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump(results, f, ensure_ascii=False, indent=2)
        
        json_path = os.path.abspath(json_filename)
        logger.info(f"✅ JSON natijalar saqlandi: {json_filename}")
        logger.info(f"📁 Fayl yo'li: {json_path}")
        logger.info(f"📊 Jami elementlar soni: {len(results)}")
        
        # Statistika
        total_links = sum(r.get('element_count', 0) for r in results)
        with_links = [r for r in results if r.get('element_count', 0) > 0]
        logger.info(f"📊 Linklar topilgan elementlar: {len(with_links)}")
        logger.info(f"📊 Jami content linklar soni: {total_links}")
        
    except Exception as e:
        logger.error(f"\n❌ JSON faylga yozishda xatolik: {e}")


def main():
    """
    Asosiy funksiya
    """
    # Logging ni sozlash
    log_file = setup_logging()
    logger.info(f"📝 Log fayli yaratildi: {log_file}")
    
    # Asosiy URL
    base_url = "https://buxgalter.uz/publish/"
    
    # XPath lar
    link_xpath = '//ul[@class="inventory_list"]//a'
    content_xpath = '//ul[@class="rec-selected__content-item"]//a'
    pagination_xpath = '//ul[@class="pagination pagination-sm"]/li'
    
    logger.info("="*60)
    logger.info("PUBLISH QA LINKLARINI PARSE QILISH")
    logger.info("="*60)
    logger.info(f"🔗 Asosiy URL: {base_url}")
    logger.info(f"🔍 Link XPath: {link_xpath}")
    logger.info(f"🔍 Content XPath: {content_xpath}")
    logger.info(f"🔍 Pagination XPath: {pagination_xpath}")
    logger.info("🚀 Parse boshlandi...\n")
    
    # 1. Eng chuqur URL larni topish
    logger.info("="*60)
    logger.info("BOSQICH 1: ENG CHUQUR URL LARNI TOPISH")
    logger.info("="*60)
    deepest_urls = find_deepest_urls(base_url, link_xpath, delay=0.5)
    
    logger.info("\n" + "="*60)
    logger.info("BOSQICH 1 NATIJALARI")
    logger.info("="*60)
    logger.info(f"📊 Jami eng chuqur URL lar: {len(deepest_urls)}")
    
    # CSV faylga saqlash
    if deepest_urls:
        links_csv_file = save_links_to_csv(deepest_urls)
    else:
        logger.warning("\n⚠️ Eng chuqur URL lar topilmadi.")
        return
    
    # 2. Har bir eng chuqur URL dan content linklarni olish
    logger.info("\n" + "="*60)
    logger.info("BOSQICH 2: CONTENT LINKLARNI OLISH")
    logger.info("="*60)
    
    results = []
    
    for idx, url in enumerate(tqdm(deepest_urls, desc="Content linklar olinmoqda"), 1):
        logger.info(f"\n[{idx}/{len(deepest_urls)}] {url}")
        result = get_content_links_from_url(url, content_xpath, pagination_xpath, timeout=10)
        results.append(result)
        logger.info(f"  ✅ {result['element_count']} ta content link topildi")
        time.sleep(0.5)
    
    # 3. Natijalarni saqlash
    logger.info("\n" + "="*60)
    logger.info("BOSQICH 3: NATIJALARNI SAQLASH")
    logger.info("="*60)
    save_results_to_csv_and_json(results)
    
    logger.info("\n" + "="*60)
    logger.info("✅ BARCHA BOSQICHLAR YAKUNLANDI!")
    logger.info("="*60)
    logger.info(f"📝 Log fayli: {log_file}")


if __name__ == "__main__":
    main()
