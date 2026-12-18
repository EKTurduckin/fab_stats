from bs4 import BeautifulSoup, ResultSet
from json import loads
from sqlalchemy.orm import Session
from sqlalchemy import select, text, exists, and_
from sql_model import *

def extract_post_record() -> None:
    """Extracts the records from the pairing result pages and stores them on SQL table.
    Will skip events with uploads already completed"""
    def create_record(players: ResultSet, event_record: Event, round: int, seat: int) -> list[dict]:
        output = []
        for table, cell in enumerate(players):
            player = cell.find("div", {"class":"player-text"})
            player = player.text.split('\n')
            player_name = player[2].strip()
            player_hero = player[3].strip()
            winner = 1 if cell.find("div", {"class":"mobile winner"}) else 0

            record = Pairing(
                event_url = event_record.event_url,
                event_round = round,
                table = table,
                seat = seat,
                player = player_name,
                hero = player_hero,
                winner = winner
            )

            output.append(record)

        return output

    with Session(ENGINE) as session:
        extracted_events = ~(select(Pairing.event_url).where(Pairing.event_url == Event.event_url)).distinct().exists()
        target_events = select(Event)
        events = session.scalars(target_events.where(extracted_events)).fetchall()

        for event in events:
            all_result_pages = loads(event.result_page_html)

            for round, page in enumerate(all_result_pages):
                soup = BeautifulSoup(page, "html")

                left_players = soup.find_all("td", {"class":"player-1-cell"})
                right_players = soup.find_all("td", {"class":"player-2-cell"})

                pairings = create_record(left_players, event, round, 1)
                pairings.extend(create_record(right_players, event, round, 2))

                session.add_all(pairings)
                session.commit()

def truncate_pairings() -> None:
    sql_stmt = text("Truncate Table pairings")

    with Session(ENGINE) as session:
        session.execute(sql_stmt)
        session.commit()

if __name__ == "__main__":
    extract_post_record()