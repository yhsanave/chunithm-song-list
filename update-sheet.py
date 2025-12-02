from typing import List
import gspread
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

import config
from model import Music

# Database Setup
engine = create_engine(config.DATABASE_STRING)
Session = sessionmaker(bind=engine)
session = Session()

# Google Sheets Setup
gc = gspread.service_account(filename=config.GOOGLE_API_KEY_PATH)
masterSpread = gc.open_by_key(config.SHEET_ID)

# Get Musics
musics = session.execute(select(Music).order_by(Music.id)).scalars().all()
musicRows: List[List] = [m.to_row() for m in musics]
musicHeaders = musics[0].get_row_headers()

print("Writing sheet...")
musicSheet = masterSpread.worksheet("Raw")
musicSheet.clear()
musicSheet.update([musicHeaders], "A1")
musicSheet.update(musicRows, "A2")
