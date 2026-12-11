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
import logging
import pandas as pd
def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(levelname)s - %(message)s',
        handlers=[
            logging.StreamHandler(),
            logging.FileHandler('parse_publish.log')
        ]
    )
    return logging.getLogger(__name__)

logger = setup_logging()

# # url="https://buxgalter.uz/publish/"
# # data_payload=[]
# def get_url_from_page(url:str,xpaths:list[str]):
#     try:
#         headers = {
#             'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
#         }
#         response = requests.get(url, headers=headers, timeout=10)
#         response.raise_for_status()
#         tree = html.fromstring(response.content)
        
#         for xpath in xpaths:
#             elements = tree.xpath(xpath)
#             if elements:
#                 links=[]
#                 for element in elements:
#                     href = element.get('href')
#                     if href:
#                         links.append(f"https://buxgalter.uz{href}")
#                 return links
#     except Exception as e:
#         logging.warning(f"  ⚠️ URL dan content olishda xatolik: {e}")
#         return None
# from uuid import uuid4
# links=get_url_from_page(url,['//ul[@class="inventory_list"]//a'])
# from tqdm import tqdm
# saved_links=[]
# links=['https://buxgalter.uz/publish/']
# while True:
#     prvious_count=len(saved_links)
#     final_links=[]
#     print(len(final_links))

#     for link in tqdm(links,desc="Links",total=len(links)):
        
#         second_links=get_url_from_page(link,['//ul[@class="inventory_list"]//a','//div[@class="submenu-wrapper"]/ul/li/a','//ul[@class="multi-menu__ul-item"]//a'])
#         if second_links:
#                 final_links.extend(second_links)

#     final_links=list(set(final_links))
#     links=list(set(links))
#     print(len(final_links))
#     temp_links=final_links
#     saved_links.extend(final_links)
#     saved_links.extend(links)
#     saved_links=list(set(saved_links))
    
#     print("saved_links : ",len(saved_links))

#     links=temp_links
#     if len(temp_links)==0 or len(saved_links)==prvious_count:
#         break
    

# import pandas as pd
# df=pd.DataFrame(saved_links,columns=["link"])
# df.to_csv("publish_links.csv",index=False,encoding="utf-8")
# with open("publish_links.json","w",encoding="utf-8") as f:
#     json.dump(saved_links,f,ensure_ascii=False,indent=4)


# import pandas as pd
# from urllib.parse import urlparse, urljoin, urlencode, parse_qs, urlunparse

# def get_page_content(url, timeout=10):
#     """
#     Berilgan URL dan HTML content olish
    
#     Args:
#         url (str): Tekshiriladigan URL
#         timeout (int): Request timeout (sekund)
    
#     Returns:
#         tuple: (tree: lxml ElementTree, success: bool)
#     """
#     try:
#         headers = {
#             'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
#         }
#         response = requests.get(url, headers=headers, timeout=timeout)
#         response.raise_for_status()
#         tree = html.fromstring(response.content)
#         return tree, True
#     except Exception as e:
#         logger.warning(f"  ⚠️ URL dan content olishda xatolik: {e}")
#         return None, False

# def check_pagination_and_generate_url(url, pagination_xpath='//ul[@class="pagination pagination-sm"]/li', timeout=10):
#     """
#     Sahifada pagination bor-yo'qligini tekshirish va yangi URL generate qilish
    
#     Args:
#         url (str): Tekshiriladigan URL
#         pagination_xpath (str): Pagination elementlarini topish uchun XPath
#         timeout (int): Request timeout (sekund)
    
#     Returns:
#         tuple: (has_pagination: bool, new_url: str or None)
#     """
#     tree, success = get_page_content(url, timeout)
    
#     if not success:
#         return False, None
    
#     try:
#         # Pagination elementlarini topish
#         pagination_elements = tree.xpath(pagination_xpath)
        
#         if not pagination_elements or len(pagination_elements) <= 2:
#             # Pagination yo'q yoki yetarli emas
#             return False, None
        
#         # Elementlar sonidan 2 ni ayirish
#         count = len(pagination_elements) - 2
        
#         if count <= 0:
#             return False, None
        
#         # limit = (count - 2) * 15
#         limit = count * 15
        
#         # URL ni parse qilish
#         parsed_url = urlparse(url)
#         query_params = parse_qs(parsed_url.query)
        
#         # Yangi parametrlarni qo'shish (page har doim 1)
#         query_params['page'] = ['1']
#         query_params['limit'] = [str(limit)]
        
#         # Yangi query string yaratish
#         new_query = urlencode(query_params, doseq=True)
        
#         # Yangi URL yaratish
#         new_url = urlunparse((
#             parsed_url.scheme,
#             parsed_url.netloc,
#             parsed_url.path,
#             parsed_url.params,
#             new_query,
#             parsed_url.fragment
#         ))
#         logger.info(f"New URL: {new_url}")
#         return True, new_url
#     except Exception as e:
#         logger.warning(f"  ⚠️ Pagination tekshirishda xatolik: {e}")
#         return False, None

# df= pd.read_csv("publish_links.csv")


# content_links=[]
# idx=0
# for link in tqdm(df["link"],desc="Links",total=len(df["link"])):
#     try:
#         has_pagination, new_url = check_pagination_and_generate_url(link, pagination_xpath='//ul[@class="pagination pagination-sm"]/li')
#         if has_pagination:
#             content_links.extend(get_url_from_page(new_url,['//ul[@class="rec-selected__content-item"]//a','//div[@class="vblock-item vblock-item-3 col-md-4"]//a','//div[@class="inner_no_margin"]//a']))
#         else:
#             content_links.extend(get_url_from_page(link,['//ul[@class="rec-selected__content-item"]//a','//div[@class="vblock-item vblock-item-3 col-md-4"]//a','//div[@class="inner_no_margin"]//a']))
#     except:
#         logger.warning(f"  ⚠️ URL dan content olishda xatolik")
#         continue
    
#     if len(content_links)>=1000:
#         df=pd.DataFrame(content_links,columns=["link"])
#         df.to_csv(f"{idx}_content_links.csv",index=False,encoding="utf-8")
#         idx+=1
#         content_links=[]
# content_links=list(set(content_links))
# df=pd.DataFrame(content_links,columns=["link"])
# df.to_csv("content_links.csv",index=False,encoding="utf-8")
# with open("content_links.json","w",encoding="utf-8") as f:
#     json.dump(content_links,f,ensure_ascii=False,indent=4)




# import pandas as pd
# import json
# from tqdm import tqdm
# from concurrent.futures import ThreadPoolExecutor, as_completed

# # --- Sizning mavjud funksiyalaringiz ---
# # check_pagination_and_generate_url()
# # get_url_from_page()


# df = pd.read_csv("publish_links.csv")
# all_links = df["link"].tolist()

# # Ulangan linklarni yig‘ish
# content_links = []
# batch_size = 1000
# idx = 0

# # Thread orqali bajariladigan funksiya
# def process_link(link):
#     try:
#         has_pagination, new_url = check_pagination_and_generate_url(
#             link,
#             pagination_xpath='//ul[@class="pagination pagination-sm"]/li'
#         )

#         xpaths = [
#             '//ul[@class="rec-selected__content-item"]//a',
#             '//div[@class="vblock-item vblock-item-3 col-md-4"]//a',
#             '//div[@class="inner_no_margin"]//a'
#         ]

#         if has_pagination:
#             return get_url_from_page(new_url, xpaths)
#         else:
#             return get_url_from_page(link, xpaths)

#     except Exception as e:
#         print(f"⚠️ Xatolik: {link}")
#         return []


# # Multi-thread ishga tushiramiz
# with ThreadPoolExecutor(max_workers=20) as executor:
#     futures = {executor.submit(process_link, link): link for link in all_links}

#     for future in tqdm(as_completed(futures), total=len(futures), desc="Links"):
#         result = future.result()
#         if result:
#             content_links.extend(result)

#         # Batch 1000 bo‘lsa, saqlaymiz
#         if len(content_links) >= batch_size:
#             df_batch = pd.DataFrame(list(set(content_links)), columns=["link"])
#             df_batch.to_csv(f"{idx}_content_links.csv", index=False, encoding="utf-8")
#             idx += 1
#             content_links = []

# # Yakuniy linklarni tozalab saqlash
# content_links = list(set(content_links))
# df_final = pd.DataFrame(content_links, columns=["link"])
# df_final.to_csv("content_links.csv", index=False, encoding="utf-8")

# with open("content_links.json", "w", encoding="utf-8") as f:
#     json.dump(content_links, f, ensure_ascii=False, indent=4)

# print("✅ Tayyor! Barcha linklar multi-thread orqali yig'ildi.")





# df=pd.DataFrame(columns=["link"])
# df1=pd.read_csv("0_content_links.csv")
# df2=pd.read_csv("1_content_links.csv")
# df3=pd.read_csv("2_content_links.csv")
# df4=pd.read_csv("3_content_links.csv")
# df5=pd.read_csv("4_content_links.csv")
# df6=pd.read_csv("5_content_links.csv")
# df7=pd.read_csv("6_content_links.csv")
# df8=pd.read_csv("7_content_links.csv")
# df9=pd.read_csv("8_content_links.csv")
# df10=pd.read_csv("9_content_links.csv")
# df11=pd.read_csv("10_content_links.csv")
# df12=pd.read_csv("11_content_links.csv")
# df13=pd.read_csv("12_content_links.csv")
# df14=pd.read_csv("13_content_links.csv")
# df15=pd.read_csv("14_content_links.csv")
# df16=pd.read_csv("15_content_links.csv")
# df17=pd.read_csv("16_content_links.csv")
# df18=pd.read_csv("content_links.csv")
# df=pd.concat([df1,df2,df3,df4,df5,df6,df7,df8,df9,df10,df11,df12,df13,df14,df15,df16,df17,df18])
# df.drop_duplicates(inplace=True)
# df.reset_index(drop=True,inplace=True)
# df.dropna(subset=["link"],inplace=True)
# df.to_csv("content_links_all.csv",index=False,encoding="utf-8")



from get_login_in_driver import login_and_get_driver
from selenium.webdriver.common.by import By

def get_content(urls,email=os.getenv("BUX_EMAIL"),password=os.getenv("BUX_PASSWORD"),headless=False):
    drv = login_and_get_driver(
        email=email,
        password=password,
        headless=headless,
    )
    results=[]
    for url in urls:
        page_text=str()
        drv.get(url)
        texts=drv.find_elements(By.XPATH, '//div[@class="text_no_name"]')
        for text in texts:
            page_text+=text.text
        results.append({
            "url": url,
            "text": page_text
        })
        time.sleep(1)
    drv.quit()
    return results
    
    
import json,os
import pandas as pd
from tqdm import tqdm
final_results=[]
os.makedirs("publish_contents",exist_ok=True)
idx=104
if __name__ == "__main__":
    post_urls=[]
    urls=pd.read_csv("content_links_all.csv")["link"].tolist()
    urls=urls[10400:]
    for url in tqdm(urls,desc="Urls",total=len(urls)):
        post_urls.append(url)
        if len(post_urls)==100:
            final_results.extend(get_content(post_urls))
            post_urls=[]
            df=pd.DataFrame(final_results)
            df.to_csv(f"publish_contents/publish_results_{idx*100} - {(idx+1)*100}.csv",index=False,encoding="utf-8")
            idx+=1
            final_results=[]

