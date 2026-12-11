import requests
from lxml import html
import pandas as pd
import json
import os
import time
import glob
import re
from tqdm import tqdm
from datetime import datetime


def extract_text_from_xml_url(url: str, timeout: int = 30):
        """
        Berilgan URL dan HTML/XML dan text/matnni extract qiladi.
        lxml.html kutubxonasidan foydalanadi.
        XPath: //div[@id="divCont"]
        
        Args:
            url (str): Parsing qilinadigan URL
            timeout (int): Request timeout (sekund)
        
        Returns:
            str: Extract qilingan text yoki bo'sh string
        """

        # Headers qo'shish (browser kabi ko'rinish uchun)
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'uz-UZ,uz;q=0.9,en-US;q=0.8,en;q=0.7',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
        
        # URL dan ma'lumot olish
        response = requests.get(url, headers=headers, timeout=timeout)
        response.raise_for_status()
        
        # Encoding ni aniqlash
        encoding = response.encoding if response.encoding else 'utf-8'
        

            # HTML/XML ni parse qilish
        tree = html.fromstring(response.content)
        
        # XPath: //div[@id="divCont"] ni qidirish
        div_cont_elements = tree.xpath('//div[@id="divCont"]')
        
        if div_cont_elements:
            # Text ni olish (barcha ichki elementlardan)
            # text_content() metodi barcha text ni oladi
            text = div_cont_elements[0].text_content()
            # Qo'shimcha bo'shliqlarni tozalash
            text = ' '.join(text.split())
            return text.strip()
        else:
            # Agar divCont topilmasa, bo'sh string qaytaradi
            return ""
        

        



def load_sublinks_from_csv(csv_file: str):
    """
    CSV fayldan barcha sublinklarni o'qiydi.
    
    Args:
        csv_file (str): CSV fayl yo'li
    
    Returns:
        list: Barcha sublinklar ro'yxati
    """
    try:
        print(f"📖 CSV fayl o'qilmoqda: {csv_file}")
        
        # CSV faylni o'qish
        df = pd.read_csv(csv_file)
        
        # sublink ustunini tekshirish
        if 'sublink' not in df.columns:
            print(f"❌ CSV faylda 'sublink' ustuni topilmadi")
            print(f"   Mavjud ustunlar: {list(df.columns)}")
            return []
        
        # sublink ustunidan barcha linklarni olish
        sublinks = df['sublink'].dropna().unique().tolist()
        
        # Bo'sh stringlarni olib tashlash
        sublinks = [link for link in sublinks if link and str(link).strip()]
        sublinks = sublinks[3700:]
        print(f"✅ {len(sublinks)} ta unique sublink topildi\n")
        
        return sublinks
        
    except Exception as e:
        print(f"❌ CSV faylni o'qishda xatolik: {e}")
        return []


def find_latest_checkpoint(output_dir: str = "lex_uz_content_xml"):
    """
    Oxirgi checkpoint faylini topadi va uning raqamini qaytaradi.
    
    Args:
        output_dir (str): Checkpoint papkasi yo'li
    
    Returns:
        tuple: (checkpoint_num, parsed_urls) - Checkpoint raqami va parse qilingan URL lar
    """
    if not os.path.exists(output_dir):
        return 0, set()
    
    # Barcha checkpoint fayllarini topish
    checkpoint_files = glob.glob(os.path.join(output_dir, "content_checkpoint_*.json"))
    
    if not checkpoint_files:
        return 0, set()
    
    # Checkpoint raqamlarini olish va eng kattasini topish
    max_checkpoint_num = 0
    latest_checkpoint_file = None
    
    for file in checkpoint_files:
        # Fayl nomidan raqamni olish: content_checkpoint_10.json -> 10
        match = re.search(r'content_checkpoint_(\d+)\.json', file)
        if match:
            checkpoint_num = int(match.group(1))
            if checkpoint_num > max_checkpoint_num:
                max_checkpoint_num = checkpoint_num
                latest_checkpoint_file = file
    
    if not latest_checkpoint_file:
        return 0, set()
    
    # Oxirgi checkpoint dan parse qilingan URL larni olish
    parsed_urls = set()
    try:
        with open(latest_checkpoint_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
            parsed_urls = {item.get('url', '') for item in data if item.get('url')}
    except Exception as e:
        print(f"⚠️ Oxirgi checkpoint ni o'qishda xatolik: {e}")
    
    print(f"📂 Oxirgi checkpoint topildi: {os.path.basename(latest_checkpoint_file)}")
    print(f"   Checkpoint raqami: {max_checkpoint_num}")
    print(f"   Parse qilingan URL lar: {len(parsed_urls)} ta\n")
    
    return max_checkpoint_num, parsed_urls


def load_sublinks_from_csv(csv_file: str, skip_urls: set = None):
    """
    CSV fayldan barcha sublinklarni o'qiydi va allaqachon parse qilinganlarni o'tkazib yuboradi.
    
    Args:
        csv_file (str): CSV fayl yo'li
        skip_urls (set): O'tkazib yuboriladigan URL lar ro'yxati
    
    Returns:
        list: Barcha sublinklar ro'yxati (parse qilinmaganlar)
    """
    try:
        print(f"📖 CSV fayl o'qilmoqda: {csv_file}")
        
        # CSV faylni o'qish
        df = pd.read_csv(csv_file)
        
        # sublink ustunini tekshirish
        if 'sublink' not in df.columns:
            print(f"❌ CSV faylda 'sublink' ustuni topilmadi")
            print(f"   Mavjud ustunlar: {list(df.columns)}")
            return []
        
        # sublink ustunidan barcha linklarni olish
        sublinks = df['sublink'].dropna().unique().tolist()
        
        # Bo'sh stringlarni olib tashlash
        # sublinks = [link for link in sublinks if link and str(link).strip()]
        
        # # Agar skip_urls berilgan bo'lsa, ularni olib tashlash
        # if skip_urls:
        #     original_count = len(sublinks)
        #     sublinks = [link for link in sublinks if link not in skip_urls]
        #     skipped_count = original_count - len(sublinks)
        #     print(f"   ⏭️  {skipped_count} ta allaqachon parse qilingan URL o'tkazib yuborildi")
        
        # print(f"✅ {len(sublinks)} ta unique sublink topildi (parse qilinishi kerak)\n")
        sublinks = sublinks[8900:20000]
        print(f"✅ {len(sublinks)} ta unique sublink topildi (parse qilinishi kerak)\n")
        return sublinks
        
    except Exception as e:
        print(f"❌ CSV faylni o'qishda xatolik: {e}")
        return []


def save_content_checkpoint(results: list, checkpoint_num: int, output_dir: str = "lex_uz_content_xml"):
    """
    Content checkpoint ni saqlaydi.
    
    Args:
        results (list): Saqlash uchun natijalar
        checkpoint_num (int): Checkpoint raqami
        output_dir (str): Natija saqlash uchun papka
    """
    # Papkani yaratish (agar yo'q bo'lsa)
    os.makedirs(output_dir, exist_ok=True)
    
    # JSON formatida saqlash
    json_file = os.path.join(output_dir, f"content_checkpoint_{checkpoint_num}.json")
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=4)
    
    print(f"\n💾 Content checkpoint {checkpoint_num} saqlandi ({len(results)} ta URL)")


def parse_all_sublinks_xml(csv_file: str, delay: float = 1.0, 
                           checkpoint_interval: int = 100,
                           output_dir: str = "lex_uz_content_xml",
                           timeout: int = 30,
                           resume: bool = True):
    """
    CSV fayldan sublinklarni o'qib, har biridan XML/HTML parsing orqali text extract qiladi.
    Checkpoint dan davom etish imkoniyati bor.
    
    Args:
        csv_file (str): CSV fayl yo'li
        delay (float): Har bir request orasidagi kutish vaqti (sekund)
        checkpoint_interval (int): Checkpoint saqlash intervali
        output_dir (str): Natija saqlash uchun papka
        timeout (int): Request timeout (sekund)
        resume (bool): Checkpoint dan davom etish kerakmi
    
    Returns:
        list: Barcha extract qilingan ma'lumotlar
    """
    # Checkpoint dan davom etish
    start_checkpoint = 0
    parsed_urls = set()
    
    if resume:
        start_checkpoint, parsed_urls = find_latest_checkpoint(output_dir)
        if start_checkpoint > 0:
            print(f"🔄 Checkpoint {start_checkpoint} dan davom etilmoqda...\n")
    
    # CSV fayldan sublinklarni o'qish (parse qilinganlarni o'tkazib yuborish)
    sublinks = load_sublinks_from_csv(csv_file, skip_urls=parsed_urls if resume else None)
    
    if not sublinks:
        if parsed_urls:
            print("✅ Barcha URL lar allaqachon parse qilingan!")
        else:
            print("❌ Sublinklar topilmadi")
        return []
    
    results = []
    checkpoint_count = start_checkpoint
    
    try:
        for idx, sublink in enumerate(tqdm(sublinks, desc="Sublinklarni XML parsing qilish"), start=1):
            print(f"\n🔍 [{idx}/{len(sublinks)}] Parsing: {sublink}")
            
            # Har bir sublink dan text ni olish (XML/HTML parsing)
            text = extract_text_from_xml_url(sublink, timeout=timeout)
            
            results.append({
                'url': sublink,
                'text': text
            })
            
            text_preview = text[:100] + "..." if len(text) > 100 else text
            print(f"   ✅ Text extract qilindi ({len(text)} ta belgi): {text_preview}")
            
            # Har checkpoint_interval ta linkdan keyin checkpoint saqlash
            if idx % checkpoint_interval == 0:
                checkpoint_count += 1
                save_content_checkpoint(results, checkpoint_count, output_dir)
                print(f"📊 Progress: {idx}/{len(sublinks)} ta sublink parse qilindi")
                # Checkpoint saqlangandan keyin, results ni tozalash (xotira tejash uchun)
                # Lekin bu yerda saqlaymiz, chunki keyingi checkpoint da barcha natijalar kerak bo'lishi mumkin
            
            time.sleep(delay)  # Server yukini kamaytirish uchun
    
    except KeyboardInterrupt:
        print("\n\n⚠️ Dastur to'xtatildi (Ctrl+C)")
        # Oxirgi checkpoint ni saqlash
        if results:
            checkpoint_count += 1
            save_content_checkpoint(results, checkpoint_count, output_dir)
            print(f"💾 Oxirgi checkpoint saqlandi")
    
    except Exception as e:
        print(f"\n❌ Xatolik yuz berdi: {e}")
        # Oxirgi checkpoint ni saqlash
        if results:
            checkpoint_count += 1
            save_content_checkpoint(results, checkpoint_count, output_dir)
            print(f"💾 Oxirgi checkpoint saqlandi")
    
    finally:
        # Oxirgi checkpoint (agar qolgan linklar bo'lsa)
        if len(results) % checkpoint_interval != 0 and results:
            checkpoint_count += 1
            save_content_checkpoint(results, checkpoint_count, output_dir)
            print(f"💾 Oxirgi checkpoint saqlandi")
    
    return results


def save_final_results(results: list, output_dir: str = "lex_uz_content_xml"):
    """
    Yakuniy natijalarni saqlaydi.
    
    Args:
        results (list): Saqlash uchun natijalar
        output_dir (str): Natija saqlash uchun papka
    """
    if not results:
        print("\n⚠️ Saqlash uchun ma'lumotlar topilmadi")
        return
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # Papkani yaratish
    os.makedirs(output_dir, exist_ok=True)
    
    # JSON formatida saqlash
    json_file = os.path.join(output_dir, f"final_content_{timestamp}.json")
    with open(json_file, "w", encoding="utf-8") as f:
        json.dump(results, f, ensure_ascii=False, indent=4)
    
    print(f"\n✅ Yakuniy JSON fayl saqlandi: {json_file}")
    
    # Statistikalar
    total_text_length = sum(len(item.get('text', '')) for item in results)
    empty_text_count = sum(1 for item in results if not item.get('text', '').strip())
    
    print(f"\n📊 Statistikalar:")
    print(f"   - Jami URL lar: {len(results)}")
    print(f"   - Text topilgan URL lar: {len(results) - empty_text_count}")
    print(f"   - Text topilmagan URL lar: {empty_text_count}")
    print(f"   - Jami text uzunligi: {total_text_length:,} ta belgi")
    print(f"   - O'rtacha text uzunligi: {total_text_length / (len(results) - empty_text_count) if (len(results) - empty_text_count) > 0 else 0:.0f} ta belgi")


if __name__ == "__main__":
    # Barcha sublinklardan XML/HTML parsing orqali text extract qilish
    print("🚀 Sublinklardan XML/HTML parsing orqali text extract qilish boshlandi...\n")
    print("💡 Har 100 ta linkdan keyin checkpoint saqlanadi: lex_uz_content_xml/ papkasida\n")
    print("💡 Checkpoint dan avtomatik davom etadi (resume=True)\n")
    
    # CSV fayl yo'li (o'zingizning faylingizni kiriting)
    csv_file = "lex_uz_sublinks/checkpoint_13.csv"  # Yoki boshqa CSV fayl yo'li
    
    results = parse_all_sublinks_xml(
        csv_file=csv_file,
        delay=1.0,  # Har bir request orasidagi kutish vaqti
        checkpoint_interval=100,  # Har 100 ta linkdan keyin checkpoint
        output_dir="lex_uz_content_xml",  # Natija papkasi
        timeout=30,  # Request timeout (sekund)
        resume=True  # Checkpoint dan davom etish
    )
    
    # Yakuniy natijalarni saqlash
    save_final_results(results, output_dir="lex_uz_content_xml")

