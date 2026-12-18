from sqlalchemy import create_engine, Table, Column, MetaData, String, Integer, JSON, Date, inspect, UUID
from sqlalchemy.orm import Session, DeclarativeBase, Mapped, mapped_column, relationship

ENGINE = create_engine("postgresql://emry:271061@localhost/fab_stats")

class Base(DeclarativeBase):
    def __repr__(self) -> str:
        cls = self.__class__.__name__
        mapper = inspect(self.__class__)
        attrs = []
        for column in mapper.columns:
            name = column.key
            value = getattr(self, name)
            attrs.append(f"{name}={value!r}")

        return f"{cls}({", ".join(attrs)})"
    

class Event(Base):
    __tablename__ = "event"

    # Uncomment both html columns after CSV upload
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
    player_event_id = mapped_column(UUID, primary_key=True)
    player_name = mapped_column(String)
    event_url = mapped_column(String)
    hero = mapped_column(String)

    wl_record = mapped_column(JSON)
    standing = mapped_column(JSON)

class Pairing(Base):
    __tablename__ = "pairing"
    
    event_url = mapped_column(String, primary_key=True)
    event_round = mapped_column(Integer, primary_key=True)
    table = mapped_column(Integer, primary_key=True)
    seat = mapped_column(Integer, primary_key=True)
    player: Mapped[str]
    winner: Mapped[int]
    hero: Mapped[str]

if __name__ == "__main__":
    Base.metadata.create_all(bind=ENGINE)