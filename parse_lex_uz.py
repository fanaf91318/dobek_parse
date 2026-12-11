from lxml import html
import requests
from urllib.parse import urljoin
import re
import time
from tqdm import tqdm


def get_links_from_lex_uz(url: str = "https://lex.uz/uz/", xpath: str = '//a[@class="law__card-item"]'):
    """
    lex.uz saytidan berilgan XPath orqali linklarni oladi.
    
    Args:
        url (str): Parsing qilinadigan URL
        xpath (str): Linklarni topish uchun XPath
    
    Returns:
        list: Topilgan linklar ro'yxati
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        # HTML ni parse qilish
        tree = html.fromstring(response.content)
        
        # XPath orqali elementlarni topish
        elements = tree.xpath(xpath)
        
        links = []
        for element in elements:
            href = element.get('href')
            if href:
                # Nisbiy linklarni to'liq URL ga aylantirish
                full_url = urljoin(url, href)
                links.append(full_url)
        
        return links
        
    except Exception as e:
        print(f"❌ Xatolik: {e}")
        return []


def extract_url_from_onclick(onclick_text: str) -> str:
    """
    onclick atributidan URL ni extract qiladi.
    Masalan: lxOpenUrl('/uz/search/ext?&lang=4&okoz=6102'); -> /uz/search/ext?&lang=4&okoz=6102
    
    Args:
        onclick_text (str): onclick atributi matni
    
    Returns:
        str: Extract qilingan URL yoki bo'sh string
    """
    if not onclick_text:
        return ""
    
    # Regex orqali lxOpenUrl('...') dan URL ni olish
    pattern = r"lxOpenUrl\(['\"]([^'\"]+)['\"]\)"
    match = re.search(pattern, onclick_text)
    
    if match:
        return match.group(1)
    
    return ""


def parse_link_content(url: str):
    """
    Har bir linkdan ma'lumotlarni extract qiladi.
    
    Args:
        url (str): Parsing qilinadigan URL
    
    Returns:
        dict: Extract qilingan ma'lumotlar
    """
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        # HTML ni parse qilish
        tree = html.fromstring(response.content)
        
        results = {
            'source_url': url,
            'const_order_links': [],
            'onclick_urls': []
        }
        
        # 1. //div[@class="const-order__item-inside"] dan linklarni olish
        const_order_elements = tree.xpath('//div[@class="const-order__item-inside"]//div[@class="const-order__link-inside text-left"]/div[@class="lx_link"]')
        for element in const_order_elements:
            onclick = element.get('onclick')
            if onclick:
                extracted_url = extract_url_from_onclick(onclick)
                if extracted_url:
                    # To'liq URL ga aylantirish
                    full_url = urljoin(url, extracted_url)
                    results['onclick_urls'].append(full_url)
        
        
        # 2. //div[@class="const-order__link text-left"]/div[@class="lx_link"] dan onclick ni olish
        lx_link_elements = tree.xpath('//div[@class="const-order__link text-left"]/div[@class="lx_link"]')
        for element in lx_link_elements:
            onclick = element.get('onclick')
            if onclick:
                extracted_url = extract_url_from_onclick(onclick)
                if extracted_url:
                    # To'liq URL ga aylantirish
                    full_url = urljoin(url, extracted_url)
                    results['onclick_urls'].append(full_url)
        
        return results
        
    except Exception as e:
        print(f"❌ {url} dan ma'lumot olishda xatolik: {e}")
        return {
            'source_url': url,
            'const_order_links': [],
            'onclick_urls': [],
            'error': str(e)
        }


def parse_all_links(links: list, delay: float = 1.0):
    """
    Barcha linklardan ma'lumotlarni extract qiladi.
    
    Args:
        links (list): Parsing qilinadigan linklar ro'yxati
        delay (float): Har bir request orasidagi kutish vaqti (sekund)
    
    Returns:
        list: Barcha extract qilingan ma'lumotlar ro'yxati
    """
    all_results = []
    
    for link in tqdm(links, desc="Linklarni parse qilish"):
        result = parse_link_content(link)
        all_results.append(result)
        time.sleep(delay)  # Serverga yuklanishni kamaytirish uchun
    
    return all_results


if __name__ == "__main__":
    import pandas as pd
    import json
    
    # 1. Asosiy sahifadan linklarni olish
    print("🔍 Asosiy sahifadan linklarni olish...")
    links = get_links_from_lex_uz()
    print(f"✅ Jami {len(links)} ta link topildi\n")
    
    # 2. Har bir linkdan ma'lumotlarni extract qilish
    print("📥 Har bir linkdan ma'lumotlarni extract qilish...")
    all_results = parse_all_links(links, delay=1.0)
    
    # 3. Ma'lumotlarni nested formatda to'plash
    nested_data = []
    
    for result in all_results:
        # Barcha ichki linklarni bitta listga birlashtirish
        nested_links = []
        
        # const-order__item-inside linklari
        nested_links.extend(result['const_order_links'])
        
        # onclick dan extract qilingan URL lar
        nested_links.extend(result['onclick_urls'])
        
        # Duplikatlarni olib tashlash
        nested_links = list(set(nested_links))
        
        # Nested formatda saqlash
        nested_data.append({
            'url': result['source_url'],
            'nested': nested_links
        })
    
    # 4. JSON ga saqlash
    if nested_data:
        with open("lex_uz_nested_links.json", "w", encoding="utf-8") as f:
            json.dump(nested_data, f, ensure_ascii=False, indent=4)
        print(f"\n✅ {len(nested_data)} ta linkning nested ma'lumotlari 'lex_uz_nested_links.json' fayliga saqlandi")
        
        # CSV ga ham saqlash (flat formatda)
        flat_data = []
        for item in nested_data:
            if item['nested']:
                for nested_link in item['nested']:
                    flat_data.append({
                        'url': item['url'],
                        'nested_link': nested_link
                    })
        
        if flat_data:
            df = pd.DataFrame(flat_data)
            df.to_csv("lex_uz_nested_links.csv", index=False, encoding="utf-8")
            print(f"✅ Flat format 'lex_uz_nested_links.csv' fayliga ham saqlandi")
        
        # Statistikalar
        total_nested = sum(len(item['nested']) for item in nested_data)
        print(f"\n📊 Statistikalar:")
        print(f"   - Jami asosiy linklar: {len(nested_data)}")
        print(f"   - Jami nested linklar: {total_nested}")
        print(f"   - O'rtacha nested linklar soni: {total_nested / len(nested_data) if nested_data else 0:.2f}")
        
        # Eng ko'p nested linklari bo'lgan linklar
        sorted_data = sorted(nested_data, key=lambda x: len(x['nested']), reverse=True)
        print(f"\n🔝 Eng ko'p nested linklari bo'lgan 5 ta link:")
        for i, item in enumerate(sorted_data[:5], 1):
            print(f"   {i}. {item['url']} - {len(item['nested'])} ta nested link")
    else:
        print("\n⚠️ Extract qilingan linklar topilmadi")

