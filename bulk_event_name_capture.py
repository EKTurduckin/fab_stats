import requests
import re
import datetime
from bs4 import BeautifulSoup

HEADER = {"From":"emry.kinney@gmail.com","User-Agent":"Mozilla/5.0 (Windows NT 10.0; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/154.0.0.0 Safari/537.36 Vivaldi/8.2.4133.76"}
org_play_page = requests.get("https://fabtcg.com/organised-play/2026/", headers=HEADER).text
soup = BeautifulSoup(org_play_page, "html")
events = soup.find_all("div", {"class":"fl-year-item-content"})

date_pattern = re.compile(r"(\D{3}) (\d+)")
event_tier_pattern = re.compile(r"Calling")
event_info = []

with open("event.csv","a+", encoding="utf-8", newline="") as file:
    writer = csv.writer(file)

    for event in events:
        i = event.text.split('\n')[1:3]
        event_name = i[0]
        event_tier = 3 if re.search(event_tier_pattern, event_name) else 2
        month = re.search(date_pattern, i[1]).group(1)
        day = (re.search(date_pattern, i[1]).group(2)).zfill(2)
        year = '2026'
        ymd = ' '.join([year, month, day])

        try:
            event_date = datetime.datetime.strptime(ymd, "%Y %b %d")
            event_date = event_date.strftime("%F")
        except:
            event_date = i[1]

        payout = 32 if event_tier == 3 else 16

        event_info.append(('','',payout,event_name,'',event_date,event_tier,'',''))

    writer.writerows(event_info)
        

    