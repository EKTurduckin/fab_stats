import requests
import json
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import select
from sql_model import *

BASE_URL = "https://fabtcg.com/coverage/{}/{}/{}/"
HEADER = {"From":"emry.kinney@gmail.com","User-Agent":"Mozilla/5.0 (Windows NT 10.0; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/154.0.0.0 Safari/537.36 Vivaldi/8.2.4133.76"}

def download_html_docs() -> None:
    """Scrapes and saves the raw HTML from FABTCG's website"""
    with Session(ENGINE) as session:
        result = session.execute(select(Event).filter_by(standing_page_html=None)).scalars()

        for record in result:
            standing_rounds = range(1, record.swiss_rounds+1)
            pairing_result_round = range(1, record.swiss_rounds+4)

            print(f"Capturing {record.event_name} Standings -- {datetime.now()}")
            standing_pages = [requests.get(BASE_URL.format(record.event_url, "standings", round), headers=HEADER).text for round in standing_rounds]
            payload = json.dumps(standing_pages)
            record.standing_page_html = payload

            print(f"Capturing {record.event_name} Pairings -- {datetime.now()}")
            pairing_result_pages = [requests.get(BASE_URL.format(record.event_url, "results", round), headers=HEADER).text for round in pairing_result_round]
            payload = json.dumps(pairing_result_pages)
            record.result_page_html = payload

            session.commit()

if __name__ == "__main__":
    download_html_docs()