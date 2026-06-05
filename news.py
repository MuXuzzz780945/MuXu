#!/usr/bin/env python3
"""抓取新闻热榜 - Hacker News + Reddit"""
from curl_cffi import requests
import json

# ─── Hacker News ───
print("=== Hacker News 热榜 Top 10 ===\n")
r = requests.get(
    'https://hacker-news.firebaseio.com/v0/topstories.json',
    impersonate='chrome124'
)
ids = r.json()[:10]

for i, item_id in enumerate(ids, 1):
    r2 = requests.get(
        f'https://hacker-news.firebaseio.com/v0/item/{item_id}.json',
        impersonate='chrome124'
    )
    item = r2.json()
    title = item.get('title', 'No title')
    url = item.get('url', '')
    score = item.get('score', 0)
    comments = item.get('descendants', 0)
    print(f'{i:2}. {title}')
    print(f'    👍{score}  💬{comments}  {url}')
    print()

# ─── Reddit r/all Hot ───
print("=== Reddit r/all 热门 Top 10 ===\n")
r = requests.get(
    'https://www.reddit.com/r/all/hot.json?limit=10',
    impersonate='chrome124',
    headers={
        'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36'
    }
)
data = r.json()
for i, post in enumerate(data['data']['children'][:10], 1):
    p = post['data']
    title = p['title']
    score = p['score']
    comments = p['num_comments']
    subreddit = p['subreddit']
    url = f'https://reddit.com{p["permalink"]}'
    print(f'{i:2}. [{subreddit}] {title}')
    print(f'    👍{score}  💬{comments}  {url}')
    print()
