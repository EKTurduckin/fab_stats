import csv
from sqlalchemy.orm import Session
from sql_model import Event, ENGINE

def upload_event_csv(event_file) -> None:
    def import_event_csv() -> dict:
        with open(event_file, encoding="utf-8") as file:
            event_csv = [line for line in csv.reader(file)]

            header_row = [line for line in event_csv[0]]
            event_records = [line for line in event_csv[1:]]

            event_csv = [zip(header_row, event) for event in event_records]
            records = [{key: value for key, value in event} for event in event_csv]

        for event in records:
            for key, val in event.items():
                if val == '':
                    event[key] = None
                if val.isnumeric():
                    event[key] = int(val)

        return records

    def post_to_sql(events: dict) -> None:
        payload = [Event(**event) for event in events]

        with Session(ENGINE) as session:
            session.add_all(payload)

            session.commit()

        return payload

    events = import_event_csv()
    post_to_sql(events)

if __name__ == "__main__":

    upload_event_csv("event.csv")