from json import loads
from uuid import uuid3, NAMESPACE_DNS
from bs4 import BeautifulSoup
from sql_model import *
from sqlalchemy import select
from sqlalchemy.orm import Session

FABTCG_URL = "https://fabtcg.com/coverage/{}/standings/{}"
HEADER = {"From":"emry.kinney@gmail.com","User-Agent":"Mozilla/5.0 (Windows NT 10.0; WOW64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/154.0.0.0 Safari/537.36 Vivaldi/8.2.4133.76"}



def build_player_list(standing_pages: list[str]) -> dict[dict]:
    output = {}
    soup = BeautifulSoup(standing_pages[0], "html")

    table_body = soup.tbody

    try:
        table_record = table_body.find_all("tr")
    except:
        print(f"No Table Records for {event.event_name}")
        print(f"Check url: https://fabtcg.com/coverage/{event.event_url}")

    for record in table_record:
        rank = int(record.contents[1].text.strip()) if (record.contents[1].text.strip()).isnumeric() else -1
        player = record.contents[3].text.strip()
        hero = record.contents[5].text.strip() if record.find("div", {"class":"hero-info"}) else "Undeclared"
        wins = int(record.contents[7].text.strip())

        key = str(uuid3(NAMESPACE_DNS, f"{player}{hero}{event.event_url}"))

        output[key] = {"player": player, "hero": hero, "rank": [rank], "wins": [wins]}

    return output        

def add_rounds(standing_pages: list[str], player_list: dict[dict]) -> None:
    for round, page in enumerate(standing_pages[1:]):
        soup = BeautifulSoup(page, "html")

        table_body = soup.tbody

        try:
            table_record = table_body.find_all("tr")
        except:
            print(f"No Table Records for {event.event_name} round {round+2}")
            print(f"Check url: {FABTCG_URL.format(event.event, round+2)}")
            break

        for record in table_record:
            rank = int(record.contents[1].text.strip()) if (record.contents[1].text.strip()).isnumeric() else -1
            player = record.contents[3].text.strip()
            hero = record.contents[5].text.strip() if record.find("div", {"class":"hero-info"}) else "Undeclared"
            wins = int(record.contents[7].text.strip())

            key = str(uuid3(NAMESPACE_DNS, f"{player}{hero}{event.event_url}"))


            if player_list.get(key):
                player_list.get(key)["rank"].append(rank)
                player_list.get(key)["wins"].append(wins)
            else:
                player_list[key] = {"player": player, "hero": hero, "rank": [rank], "wins": [wins]}


with Session(ENGINE) as session:
    extracted_events = ~(select(Player.event_url).where(Player.event_url == Event.event_url)).distinct().exists()
    target_events = select(Event).where(Event.standing_page_html.isnot(None))
    events = session.scalars(target_events.where(extracted_events)).fetchall()

    payload = []
    for event in events:
        all_standing_pages = loads(event.standing_page_html)

        player_list = build_player_list(all_standing_pages)
        add_rounds(all_standing_pages, player_list)

        for id, player in player_list.items():
            payload.append(
                Player(
                    player_event_id = id,
                    player_name = player["player"],
                    event_url = event.event_url,
                    hero = player["hero"],
                    wl_record = player["wins"],
                    standing = player["rank"]
                )
            )

    session.add_all(payload)
    session.commit()