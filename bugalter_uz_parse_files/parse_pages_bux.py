from lxml import html
import requests
import json
import time
from datetime import datetime
import os
from reformat_url import convert_bux_url


def get_max_page_number(url, pagination_xpath, timeout=10):
    """
    Berilgan URL dan pagination elementlarini topib, max page number ni olish (lxml bilan)
    
    Args:
        url (str): Tekshiriladigan URL
        pagination_xpath (str): Pagination elementlarini topish uchun XPath
        timeout (int): Request timeout (sekund)
    
    Returns:
        int or None: Max page number yoki None
    """
    try:
        # HTTP so'rov yuborish
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()
        
        # HTML ni parse qilish
        tree = html.fromstring(response.content)
        
        # Pagination elementlarini XPath orqali topish
        pagination_elements = tree.xpath(pagination_xpath)
        
        if not pagination_elements:
            return None
        
        # Pagination elementlarining matnlarini olish
        page_numbers = []
        for element in pagination_elements:
            try:
                text = element.text_content().strip() if element.text_content() else ""
                # Faqat raqamlarni olish (next, prev kabi so'zlarni o'tkazib yuborish)
                if text and text.isdigit():
                    page_numbers.append(int(text))
            except:
                continue
        
        # Agar raqamlar bo'lsa, eng kattasini qaytarish
        if page_numbers:
            return max(page_numbers)
        
        # Agar raqamlar bo'lmasa, oxirigidan 2-chi elementni tekshirish
        # Format: [1,2,3,4,5,6,next] - oxirigidan 2-chi (index -2) max page
        if len(pagination_elements) >= 2:
            try:
                # Oxirigidan 2-chi element (index -2)
                second_last_element = pagination_elements[-2]
                text = second_last_element.text_content().strip() if second_last_element.text_content() else ""
                if text and text.isdigit():
                    return int(text)
            except:
                pass
        
        return None
        
    except requests.RequestException as e:
        print(f"  ⚠️ HTTP so'rov xatoligi: {e}")
        return None
    except Exception as e:
        print(f"  ⚠️ Pagination topilmadi yoki xatolik: {e}")
        return None


def parse_pages_from_links(json_file_path, pagination_xpath, delay=0.5):
    """
    JSON fayldan linklarni o'qib, har bir linkdagi max page number ni aniqlash (lxml bilan)
    
    Args:
        json_file_path (str): Linklar ro'yxati bo'lgan JSON fayl yo'li
        pagination_xpath (str): Pagination elementlarini topish uchun XPath
        delay (float): Har bir so'rov orasidagi pauza (sekund)
    
    Returns:
        list: Har bir element uchun max page number bilan yangi ro'yxat
    """
    # JSON faylni o'qish
    try:
        with open(json_file_path, 'r', encoding='utf-8') as f:
            links_data = json.load(f)
    except Exception as e:
        print(f"❌ JSON faylni o'qishda xatolik: {e}")
        return []
    
    if not links_data:
        print("⚠️ JSON fayl bo'sh yoki ma'lumotlar topilmadi.")
        return []
    
    print(f"📋 Jami {len(links_data)} ta link topildi")
    
    results = []
    
    # Har bir linkni tekshirish
    for idx, link_data in (enumerate(links_data, 1)):
        element_idx = link_data.get('element_idx', idx)
        element_href = link_data.get('element_href')
        
        print(f"\n[{idx}/{len(links_data)}] Element {element_idx}:")
        print(f"  URL: {element_href}")
        
        if not element_href:
            print("  ⚠️ Href bo'sh, o'tkazib yuborilmoqda")
            results.append({
                'element_idx': element_idx,
                'element_href': None,
                'max_page_number': None,
                'new_path': None
            })
            continue
        
        # Max page number ni olish
        max_page = get_max_page_number(element_href, pagination_xpath)
        
        # Yangi path ni yaratish (convert_bux_url funksiyasidan foydalanib)
        new_path = None
        if element_href:
            try:
                # Default limit 400 (misol ko'rsatilganidek)
                new_path = convert_bux_url(element_href, max_page)
            except Exception as e:
                print(f"  ⚠️ URL konvertatsiya xatoligi: {e}")
        
        result = {
            'element_idx': element_idx,
            'element_href': element_href,
            'max_page_number': max_page,
            'new_path': new_path
        }
        results.append(result)
        
        if max_page:
            print(f"  ✅ Max page number: {max_page}")
            if new_path:
                print(f"  ✅ New path: {new_path}")
        else:
            print(f"  ⚠️ Page number topilmadi")
        
        # Kichik pauza (serverga yuklanishni kamaytirish uchun)
        if idx < len(links_data):
            time.sleep(delay)
    
    return results


def main():
    """
    Asosiy funksiya
    """
    # JSON fayl yo'lini so'rash
    json_file = input("JSON fayl yo'lini kiriting (yoki Enter - oxirgi parse_results_*.json): ").strip()
    
    # Agar fayl yo'li kiritilmagan bo'lsa, oxirgi parse_results faylni topish
    if not json_file:
        json_files = [f for f in os.listdir('.') if f.startswith('parse_results_') and f.endswith('.json')]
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
    
    # Pagination XPath
    pagination_xpath = '//ul[@class="pagination pagination-sm"]/li/a'
    
    print(f"\n🔍 Pagination XPath: {pagination_xpath}")
    print("🚀 Parse boshlandi...\n")
    
    # Parse qilish
    results = parse_pages_from_links(json_file, pagination_xpath)
    
    # Natijalarni ko'rsatish
    print("\n" + "="*50)
    print("PARSE NATIJALARI")
    print("="*50)
    print(f"Jami tekshirilgan elementlar: {len(results)}")
    
    # Faqat max_page_number bo'lganlar
    with_pages = [r for r in results if r.get('max_page_number')]
    print(f"Page number topilganlar: {len(with_pages)}")
    
    # Natijalarni JSON faylga saqlash
    if results:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"parse_pages_results_{timestamp}.json"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(results, f, ensure_ascii=False, indent=2)
            
            file_path = os.path.abspath(filename)
            print(f"\n✅ Natijalar saqlandi: {filename}")
            print(f"📁 Fayl yo'li: {file_path}")
            
            # Qisqa statistikani ko'rsatish
            print("\n📊 Statistika:")
            print(f"  - Jami elementlar: {len(results)}")
            print(f"  - Page number topilganlar: {len(with_pages)}")
            print(f"  - Page number topilmaganlar: {len(results) - len(with_pages)}")
            
        except Exception as e:
            print(f"\n❌ JSON faylga yozishda xatolik: {e}")
    else:
        print("\n⚠️ Saqlash uchun natijalar topilmadi.")


if __name__ == "__main__":
    main()

