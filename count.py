import pandas as pd
import os
from glob import glob
from tqdm import tqdm
df = pd.DataFrame()
for files in tqdm(glob(f"results_new/*.csv")):
    try:
        df_temp = pd.read_csv(files)
        df = pd.concat([df, df_temp])
    except Exception as e:
        print(f"Error reading file {files}: {e}")
        continue
df.drop_duplicates(inplace=True)
df.dropna(inplace=True)
print(df.shape)
print(df.columns)
print(df.head())
print(df.tail())
print(df.info())
print(df.describe())
dataset = []

def drop_whitespace(text):
    return text.strip()
for url,answer,question,main_topic in zip(df['url'],df['answer'],df['question'],df['main_topic']):
    if answer and question and main_topic:
        answer = drop_whitespace(answer)
        question = drop_whitespace(question)
        main_topic = drop_whitespace(main_topic)
        
    dataset.append({
        'url': url,
        'answer': answer,
        'question': question,
        'main_topic': main_topic
    })

df = pd.DataFrame(dataset)
df.drop_duplicates(inplace=True)
df.dropna(inplace=True,subset=['url','answer','question','main_topic'])
df.to_csv(f'results_new.csv', index=False)
