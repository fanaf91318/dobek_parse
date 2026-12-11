# import json
# import os
# import glob
# import pandas as pd
# from datetime import datetime


# def load_all_json_files(folder_path: str = "lex_uz_content"):
#     """
#     Papkadagi barcha JSON fayllarni o'qiydi va birlashtiradi.
    
#     Args:
#         folder_path (str): JSON fayllar joylashgan papka yo'li
    
#     Returns:
#         list: Barcha JSON fayllardan olingan ma'lumotlar ro'yxati
#     """
#     if not os.path.exists(folder_path):
#         print(f"❌ Papka topilmadi: {folder_path}")
#         return []
    
#     # Barcha JSON fayllarni topish
#     json_files = glob.glob(os.path.join(folder_path, "*.json"))
    
#     if not json_files:
#         print(f"❌ {folder_path} papkasida JSON fayllar topilmadi")
#         return []
    
#     print(f"📂 {len(json_files)} ta JSON fayl topildi\n")
    
#     all_data = []
    
#     for json_file in json_files:
#         try:
#             print(f"📖 O'qilmoqda: {os.path.basename(json_file)}")
#             with open(json_file, 'r', encoding='utf-8') as f:
#                 data = json.load(f)
                
#                 # Agar data list bo'lsa
#                 if isinstance(data, list):
#                     all_data.extend(data)
#                 # Agar data dict bo'lsa va ichida list bo'lsa
#                 elif isinstance(data, dict):
#                     # Har bir key ni tekshirish
#                     for key, value in data.items():
#                         if isinstance(value, list):
#                             all_data.extend(value)
#                         elif isinstance(value, dict) and 'url' in value:
#                             all_data.append(value)
                
#         except Exception as e:
#             print(f"   ⚠️ {os.path.basename(json_file)} ni o'qishda xatolik: {e}")
#             continue
    
#     print(f"\n✅ Jami {len(all_data)} ta record o'qildi\n")
#     return all_data


# def remove_duplicates(data: list):
#     """
#     Duplikatlarni olib tashlaydi (url bo'yicha).
    
#     Args:
#         data (list): Ma'lumotlar ro'yxati
    
#     Returns:
#         list: Duplikatlarsiz ma'lumotlar ro'yxati
#     """
#     original_count = len(data)
    
#     # URL bo'yicha unique qilish
#     seen_urls = set()
#     unique_data = []
    
#     for item in data:
#         url = item.get('url', '')
#         if url and url not in seen_urls:
#             seen_urls.add(url)
#             unique_data.append(item)
    
#     removed_count = original_count - len(unique_data)
    
#     print(f"🔄 Duplikatlar olib tashlandi:")
#     print(f"   - Jami record: {original_count}")
#     print(f"   - Duplikatlar: {removed_count}")
#     print(f"   - Qolgan record: {len(unique_data)}\n")
    
#     return unique_data


# def remove_empty_texts(data: list):
#     """
#     Bo'sh text larni olib tashlaydi.
    
#     Args:
#         data (list): Ma'lumotlar ro'yxati
    
#     Returns:
#         list: Bo'sh text larsiz ma'lumotlar ro'yxati
#     """
#     original_count = len(data)
    
#     # Bo'sh text larni filtrlash
#     filtered_data = []
#     for item in data:
#         text = item.get('text', '')
#         # Text bo'sh yoki faqat bo'shliqlardan iborat bo'lmasligi kerak
#         if text and str(text).strip():
#             filtered_data.append(item)
    
#     removed_count = original_count - len(filtered_data)
    
#     print(f"🗑️  Bo'sh text lar olib tashlandi:")
#     print(f"   - Jami record: {original_count}")
#     print(f"   - Bo'sh text lar: {removed_count}")
#     print(f"   - Qolgan record: {len(filtered_data)}\n")
    
#     return filtered_data


# def save_to_csv(data: list, output_file: str = None):
#     """
#     Ma'lumotlarni CSV formatida saqlaydi.
#     Format: url|content
    
#     Args:
#         data (list): Saqlash uchun ma'lumotlar
#         output_file (str): Chiqish fayli yo'li (None bo'lsa avtomatik yaratiladi)
#     """
#     if not data:
#         print("⚠️ Saqlash uchun ma'lumotlar topilmadi")
#         return
    
#     # CSV uchun ma'lumotlarni tayyorlash
#     csv_data = []
#     for item in data:
#         url = item.get('url', '')
#         text = item.get('text', '')
        
#         csv_data.append({
#             'url': url,
#             'content': text
#         })
    
#     # DataFrame yaratish
#     df = pd.DataFrame(csv_data)
    
#     # Fayl nomini yaratish (agar berilmagan bo'lsa)
#     if output_file is None:
#         output_file = f"concatenated_content_20251223_101918.csv"
    
#     # CSV ga yozish (| separator bilan)
#     df.to_csv(output_file,index=False)
    
#     print(f"✅ CSV fayl saqlandi: {output_file}")
#     print(f"   - Jami qatorlar: {len(df)}")
#     print(f"   - Format: url|content\n")


# def process_json_files(folder_path: str = "lex_uz_content", output_file: str = None):
#     """
#     Barcha JSON fayllarni birlashtirib, tozalab, CSV ga saqlaydi.
    
#     Args:
#         folder_path (str): JSON fayllar joylashgan papka yo'li
#         output_file (str): Chiqish fayli yo'li (None bo'lsa avtomatik yaratiladi)
#     """
#     print("🚀 JSON fayllarni birlashtirish boshlandi...\n")
    
#     # 1. Barcha JSON fayllarni o'qish
#     all_data = load_all_json_files(folder_path)
    
#     if not all_data:
#         print("❌ Ma'lumotlar topilmadi")
#         return
    
#     # 2. Duplikatlarni olib tashlash
#     unique_data = remove_duplicates(all_data)
    
#     # 3. Bo'sh text larni olib tashlash
#     filtered_data = remove_empty_texts(unique_data)
    
#     # 4. CSV ga saqlash
#     save_to_csv(filtered_data, output_file)
    
#     # Statistikalar
#     total_text_length = sum(len(item.get('text', '')) for item in filtered_data)
#     print(f"📊 Yakuniy statistikalar:")
#     print(f"   - Jami URL lar: {len(filtered_data)}")
#     print(f"   - Jami text uzunligi: {total_text_length:,} ta belgi")
#     print(f"   - O'rtacha text uzunligi: {total_text_length / len(filtered_data) if filtered_data else 0:.0f} ta belgi")
#     print(f"\n✅ Barcha jarayonlar muvaffaqiyatli yakunlandi!")


# if __name__ == "__main__":
#     # JSON fayllarni birlashtirish
#     process_json_files(
#         folder_path="lex_uz_content_v3",  # JSON fayllar joylashgan papka
#         output_file=None  # None bo'lsa avtomatik yaratiladi: concatenated_content_YYYYMMDD_HHMMSS.csv
#     )


# import pandas as pd
# df_1=pd.read_csv("concatenated_content_20251223_101915.csv")
# df_2=pd.read_csv("concatenated_content_20251223_101916.csv")
# df_3=pd.read_csv("concatenated_content_20251223_101917.csv")
# df_4=pd.read_csv("concatenated_content_20251223_101918.csv")
# df=pd.concat([df_1,df_2,df_3,df_4])
# df.drop_duplicates(inplace=True)
# df.dropna(inplace=True)
# df.drop_duplicates(inplace=True,subset=['url'])
# df.dropna(inplace=True,subset=['url'])
# df.to_csv("full_lex_uz_content.csv",index=False)
# print(df.shape)
# print(df.info())


import pandas as pd
from datetime import datetime


def find_missing_sublinks(content_csv: str = "full_lex_uz_content.csv",
                          sublinks_csv: str = "lex_uz_sublinks/checkpoint_13.csv",
                          output_file: str = None):
    """
    full_lex_uz_content.csv dagi url lar va checkpoint_13.csv dagi sublinklarni solishtiradi.
    Yo'q bo'lgan sublinklarni topadi va saqlaydi.
    
    Args:
        content_csv (str): Content CSV fayl yo'li
        sublinks_csv (str): Sublinks CSV fayl yo'li
        output_file (str): Chiqish fayli yo'li (None bo'lsa avtomatik yaratiladi)
    """
    print("🚀 Sublinklarni solishtirish boshlandi...\n")
    
    # 1. Content CSV ni o'qish
    print(f"📖 Content CSV o'qilmoqda: {content_csv}")
    try:
        df_content = pd.read_csv(content_csv)
        
        # url ustunini tekshirish
        if 'url' not in df_content.columns:
            print(f"❌ {content_csv} faylda 'url' ustuni topilmadi")
            print(f"   Mavjud ustunlar: {list(df_content.columns)}")
            return
        
        # url larni tozalash va unique qilish
        df_content['url'] = df_content['url'].astype(str).str.strip()
        df_content = df_content.dropna(subset=['url'])
        content_urls = set(df_content['url'].unique())
        
        print(f"   ✅ {len(content_urls)} ta unique URL topildi\n")
        
    except Exception as e:
        print(f"❌ {content_csv} ni o'qishda xatolik: {e}")
        return
    
    # 2. Sublinks CSV ni o'qish
    print(f"📖 Sublinks CSV o'qilmoqda: {sublinks_csv}")
    try:
        df_sublinks = pd.read_csv(sublinks_csv)
        
        # sublink ustunini tekshirish
        if 'sublink' not in df_sublinks.columns:
            print(f"❌ {sublinks_csv} faylda 'sublink' ustuni topilmadi")
            print(f"   Mavjud ustunlar: {list(df_sublinks.columns)}")
            return
        
        # sublink larni tozalash
        df_sublinks['sublink'] = df_sublinks['sublink'].astype(str).str.strip()
        df_sublinks = df_sublinks.dropna(subset=['sublink'])
        
        # Duplikatlarni olib tashlash
        original_count = len(df_sublinks)
        df_sublinks = df_sublinks.drop_duplicates(subset=['sublink'])
        unique_count = len(df_sublinks)
        
        print(f"   ✅ {unique_count} ta unique sublink topildi")
        if original_count != unique_count:
            print(f"   ⏭️  {original_count - unique_count} ta duplikat olib tashlandi\n")
        else:
            print()
        
    except Exception as e:
        print(f"❌ {sublinks_csv} ni o'qishda xatolik: {e}")
        return
    
    # 3. Yo'q bo'lgan sublinklarni topish
    print("🔍 Yo'q bo'lgan sublinklar qidirilmoqda...")
    
    sublink_urls = set(df_sublinks['sublink'].unique())
    
    # Content da bor sublinklar
    found_sublinks = sublink_urls.intersection(content_urls)
    
    # Content da yo'q sublinklar
    missing_sublinks = sublink_urls - content_urls
    
    print(f"\n📊 Natijalar:")
    print(f"   - Jami sublinklar: {len(sublink_urls)}")
    print(f"   - Content da bor: {len(found_sublinks)}")
    print(f"   - Content da yo'q: {len(missing_sublinks)}")
    print(f"   - Foiz: {len(missing_sublinks) / len(sublink_urls) * 100:.2f}% yo'q\n")
    
    # 4. Yo'q bo'lgan sublinklarni saqlash
    if missing_sublinks:
        # Yo'q bo'lgan sublinklar bilan DataFrame yaratish
        missing_df = df_sublinks[df_sublinks['sublink'].isin(missing_sublinks)].copy()
        
        # Fayl nomini yaratish (agar berilmagan bo'lsa)
        if output_file is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"missing_sublinks_{timestamp}.csv"
        
        # CSV ga saqlash
        missing_df.to_csv(output_file, index=False, encoding='utf-8-sig')
        
        print(f"✅ Yo'q bo'lgan sublinklar saqlandi: {output_file}")
        print(f"   - Jami qatorlar: {len(missing_df)}")
        
        # base_url bo'yicha guruhlash (agar mavjud bo'lsa)
        if 'base_url' in missing_df.columns:
            base_url_counts = missing_df['base_url'].value_counts()
            print(f"\n📊 Base URL bo'yicha taqsimot:")
            print(f"   - Jami base_url lar: {len(base_url_counts)}")
            print(f"   - Eng ko'p yo'q bo'lgan base_url:")
            for base_url, count in base_url_counts.head(10).items():
                print(f"     • {base_url}: {count} ta")
        
    else:
        print("✅ Barcha sublinklar content faylda mavjud!")
    
    print(f"\n✅ Jarayon yakunlandi!")


if __name__ == "__main__":
    # Sublinklarni solishtirish
    find_missing_sublinks(
        content_csv="full_lex_uz_content.csv",
        sublinks_csv="lex_uz_sublinks/checkpoint_13.csv",
        output_file=None  # None bo'lsa avtomatik yaratiladi: missing_sublinks_YYYYMMDD_HHMMSS.csv
    )
