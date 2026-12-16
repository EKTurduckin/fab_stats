from sqlalchemy import create_engine, Table, Column, MetaData, String, Integer, JSON, Date
from sqlalchemy.orm import Session, DeclarativeBase, Mapped, mapped_column

ENGINE = create_engine("postgresql://emry:271061@localhost/fab_stats")
# Event – Name, URL, Swiss Rounds, Date, Tier, Cash At, HTML Docs (Results & Standing), Format
# Player – Name, Hero, Event, W:L Record, Standing
# Pairing – Player, Opponent, Event, Round, Table, Seat

class Base(DeclarativeBase):
    pass

class Event(Base):
    __tablename__ = "event"

    standing_page_html = mapped_column(String, nullable=True)
    result_page_html = mapped_column(String, nullable=True)
    payout_standing: Mapped[int]
    event_name: Mapped[str]
    event_url = mapped_column(String, primary_key=True)
    event_date = mapped_column(Date)
    event_tier: Mapped[int]
    swiss_rounds: Mapped[int]
    format: Mapped[str]

class Player(Base):
    __tablename__ = "player"

    # Not a real primary key since I don't have a good way to actually make IDs based only off name data provided
    # but it's as close as I'm going to get. Have a more unique name 4head.
    player_name = mapped_column(String, primary_key=True)
    event_url = mapped_column(String, primary_key=True)
    hero = mapped_column(String, primary_key=True)

    wl_record = mapped_column(JSON)
    standing = mapped_column(JSON)

class Pairing(Base):
    __tablename__ = "pairing"
    
    event_url = mapped_column(String, primary_key=True)
    event_round = mapped_column(Integer, primary_key=True)
    table = mapped_column(Integer, primary_key=True)
    seat = mapped_column(Integer, primary_key=True)
    player: Mapped[str]
    opponent: Mapped[str]

if __name__ == "__main__":
    Base.metadata.drop_all(bind=ENGINE)
    Base.metadata.create_all(bind=ENGINE)