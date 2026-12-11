import os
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
        drv.get(url)
        main_topic_text=drv.find_element(By.XPATH, '//div[@class="has_some_style"]/div[@class="text_no_name"]').text.strip()
        question_text=drv.find_element(By.XPATH, '//div[@class="has_some_style"]/div[@class="question_question"]').text.strip()
        answer_text=str()
        answer_texts = drv.find_elements(By.XPATH, '//div[@class="col-md-12 col-sm-12"]')
        for t in answer_texts:
            text = t.text.strip()
            answer_text += text
        results.append({
            "url": url,
            "main_topic": main_topic_text,
            "question": question_text,
            "answer": answer_text
        })
    drv.quit()
    return results
import json,os
import pandas as pd
from tqdm import tqdm
if __name__ == "__main__":
    os.makedirs('results_new', exist_ok=True)
    json_file = 'qa_links_results_20251125_151003.json'
    with open(json_file, 'r', encoding='utf-8') as f:
        data = json.load(f)
    for element in tqdm(data[381:]):
        print("Getting content for: ", element['qa_links'])
        results = get_content(urls=element['qa_links'])
        element_idx=element['element_idx']
        if results:
            df=pd.DataFrame(results)
            df.to_csv(f'results_new/results_{element_idx}.csv', index=False)
            print(f"Saved results to {element_idx}.csv")
            print(f"Results: {df.head()}")
            print(f"Results: {df.tail()}")
            print(f"Results: {df.shape}")
            print(f"Results: {df.columns}")
            print(f"Results: {df.info()}")
            print(f"Results: {df.describe()}")

