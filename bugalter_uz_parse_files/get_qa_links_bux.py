from lxml import html
import requests
import json
import time
from datetime import datetime
import os
from urllib.parse import urlparse, parse_qs, urlencode, urlunparse


def get_qa_links_from_page(url, qa_xpath, timeout=10):
    """
    Berilgan sahifadan QA linklarini olish (lxml bilan)
    
    Args:
        url (str): Tekshiriladigan URL
        qa_xpath (str): QA linklarini topish uchun XPath
        timeout (int): Request timeout (sekund)
    
    Returns:
        list: QA linklari ro'yxati
    """
    qa_links = []
    
    try:
        # HTTP so'rov yuborish
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()
        
        # HTML ni parse qilish
        tree = html.fromstring(response.content)
        
        # QA linklarini XPath orqali topish
        qa_elements = tree.xpath(qa_xpath)
        
        # Har bir elementdan href atributini olish
        for element in qa_elements:
            try:
                href = element.get('href')
                if href:
                    # Agar relative URL bo'lsa, absolute URL ga aylantirish
                    if href.startswith('/'):
                        parsed_url = urlparse(url)
                        href = f"{parsed_url.scheme}://{parsed_url.netloc}{href}"
                    elif not href.startswith('http'):
                        parsed_url = urlparse(url)
                        href = f"{parsed_url.scheme}://{parsed_url.netloc}/{href}"
                    
                    qa_links.append(href)
            except Exception as e:
                continue
        
        return qa_links
        
    except requests.RequestException as e:
        print(f"  ⚠️ HTTP so'rov xatoligi: {e}")
        return []
    except Exception as e:
        print(f"  ⚠️ QA linklarini olishda xatolik: {e}")
        return []


def get_all_qa_links_from_new_path(new_path, qa_xpath, timeout=10):
    """
    new_path dan barcha QA linklarini olish (bitta request bilan)
    
    Args:
        new_path (str): URL (masalan: https://buxgalter.uz/question/group/319?page=1&limit=45)
        qa_xpath (str): QA linklarini topish uchun XPath
        timeout (int): Request timeout (sekund)
    
    Returns:
        list: Barcha QA linklari ro'yxati
    """
    if not new_path:
        return []
    
    # Faqat bir marta request yuborish
    print(f"  🔍 URL dan QA linklar olinmoqda...")
    qa_links = get_qa_links_from_page(new_path, qa_xpath, timeout)
    
    return qa_links


def parse_qa_links_from_json(json_file_path, qa_xpath, delay=0.5):
    """
    JSON fayldan new_path larni o'qib, har biridan QA linklarini olish
    
    Args:
        json_file_path (str): new_path lar bo'lgan JSON fayl yo'li
        qa_xpath (str): QA linklarini topish uchun XPath
        delay (float): Har bir so'rov orasidagi pauza (sekund)
    
    Returns:
        list: Har bir element uchun QA linklari bilan yangi ro'yxat
    """
    # JSON faylni o'qish
    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
    except Exception as e:
        print(f"❌ JSON faylni o'qishda xatolik: {e}")
        return []
    
    if not data:
        print("⚠️ JSON fayl bo'sh yoki ma'lumotlar topilmadi.")
        return []
    
    print(f"📋 Jami {len(data)} ta element topildi")
    
    results = []
    
    # Har bir elementni tekshirish
    for idx, item in enumerate(data, 1):
        element_idx = item.get('element_idx', idx)
        new_path = item.get('new_path')
        
        print(f"\n[{idx}/{len(data)}] Element {element_idx}:")
        print(f"  New Path: {new_path}")
        
        if not new_path:
            print("  ⚠️ New path bo'sh, o'tkazib yuborilmoqda")
            results.append({
                'element_idx': element_idx,
                'new_path': None,
                'qa_links': [],
                'qa_count': 0
            })
            continue
        
        # Barcha QA linklarini olish (bitta request bilan)
        qa_links = get_all_qa_links_from_new_path(new_path, qa_xpath)
        
        result = {
            'element_idx': element_idx,
            'new_path': new_path,
            'qa_links': qa_links,
            'qa_count': len(qa_links)
        }
        results.append(result)
        
        print(f"  ✅ Jami topilgan QA linklar: {len(qa_links)}")
        
        # Kichik pauza (serverga yuklanishni kamaytirish uchun)
        if idx < len(data):
            time.sleep(delay)
    
    return results


def main():
    """
    Asosiy funksiya
    """
    # JSON fayl yo'lini so'rash
    json_file = input("JSON fayl yo'lini kiriting (yoki Enter - oxirgi parse_pages_results_*.json): ").strip()
    
    # Agar fayl yo'li kiritilmagan bo'lsa, oxirgi parse_pages_results faylni topish
    if not json_file:
        json_files = [f for f in os.listdir('.') if f.startswith('parse_pages_results_') and f.endswith('.json')]
        if json_files:
            # Eng yangi faylni tanlash
            json_files.sort(key=lambda x: os.path.getmtime(x), reverse=True)
            json_file = json_files[0]
            print(f"📁 Avtomatik tanlandi: {json_file}")
        else:
            print("❌ JSON fayl topilmadi!")
            return
    
    if not os.path.exists(json_file):
        print(f"❌ Fayl topilmadi: {json_file}")
        return
    
    # QA XPath
    qa_xpath = '//div[@class="main__question--box inner_no_margin"]//div[@class="read_more"]/a'
    
    print(f"\n🔍 QA XPath: {qa_xpath}")
    print("🚀 Parse boshlandi...\n")
    
    # Parse qilish
    results = parse_qa_links_from_json(json_file, qa_xpath)
    
    # Natijalarni ko'rsatish
    print("\n" + "="*50)
    print("PARSE NATIJALARI")
    print("="*50)
    print(f"Jami tekshirilgan elementlar: {len(results)}")
    
    # Faqat QA linklari bo'lganlar
    with_qa = [r for r in results if r.get('qa_count', 0) > 0]
    total_qa_links = sum(r.get('qa_count', 0) for r in results)
    
    print(f"QA linklari topilgan elementlar: {len(with_qa)}")
    print(f"Jami QA linklar soni: {total_qa_links}")
    
    # Natijalarni JSON faylga saqlash
    if results:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"qa_links_results_{timestamp}.json"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            
            file_path = os.path.abspath(filename)
            print(f"\n✅ Natijalar saqlandi: {filename}")
            print(f"📁 Fayl yo'li: {file_path}")
            
            # Qisqa statistikani ko'rsatish
            print("\n📊 Statistika:")
            print(f"  - Jami elementlar: {len(results)}")
            print(f"  - QA linklari topilganlar: {len(with_qa)}")
            print(f"  - QA linklari topilmaganlar: {len(results) - len(with_qa)}")
            print(f"  - Jami QA linklar soni: {total_qa_links}")
            
        except Exception as e:
            print(f"\n❌ JSON faylga yozishda xatolik: {e}")
    else:
        print("\n⚠️ Saqlash uchun natijalar topilmadi.")


if __name__ == "__main__":
    main()

