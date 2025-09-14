import argparse
import csv
import re
import requests
from collections import Counter, defaultdict
from datetime import datetime

def download_data(url):
    response = requests.get(url)
    response.encoding = 'utf-8'
    if response.status_code == 200:
        return response.text.splitlines()
    else:
        raise Exception("Failed to download data")


def parse_args():
    parser = argparse.ArgumentParser(description="Process web log CSV data")
    parser.add_argument('--url', required=True, help='http://s3.amazonaws.com/cuny-is211-spring2015/weblog.csv')
    return parser.parse_args()


def process_data(lines):
    reader = csv.reader(lines)
    image_pattern = re.compile(r'\.(jpg|gif|png)$', re.IGNORECASE)
    browser_patterns = {
        'Chrome': re.compile(r'Chrome'),
        'Firefox': re.compile(r'Firefox'),
        'Safari': re.compile(r'Safari'),
        'Internet Explorer': re.compile(r'MSIE')
    }
    total_requests = 0
    image_requests = 0
    browser_counter = Counter()
    hourly_hits = defaultdict(int)
    for row in reader:
      if len(row) < 3:
          continue
      path = row[0]
      datetime_str = row[1]
      user_agent = row[2]
      total_requests += 1
      if image_pattern.search(path):
          image_requests += 1
      for browser, pattern in browser_patterns.items():
          if pattern.search(user_agent):
              browser_counter[browser] += 1
              break
      try:
          dt = datetime.strptime(datetime_str, '%Y-%m-%d %H:%M:%S')
          hour = dt.hour
          hourly_hits[hour] += 1
      except ValueError:
          continue
      image_percent = (image_requests / total_requests) * 100
      print(f"Image requests account for {image_percent:.1f}% of all requests")

      most_common_browser = browser_counter.most_common(1)[0]
      print(f"The most popular browser is {most_common_browser[0]}")

      for hour, count in sorted(hourly_hits.items(), key=lambda x: x[1], reverse=True):
          print(f"Hour {hour:02d} has {count} hits")

if __name__ == '__main__':
      args = parse_args()
      lines = download_data(args.url)
      process_data(lines)
