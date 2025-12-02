import os
from PIL import Image
from rich.progress import track
from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker
from model import Music

if not os.path.exists("./jackets"):
    os.mkdir("./jackets")

engine = create_engine("sqlite:///db.sqlite")
Session = sessionmaker(bind=engine)
session = Session()

musics = session.execute(select(Music)).scalars().all()
for m in track(musics):
    img = Image.open(m.jacketFile)
    img = img.resize((50, 50))
    img.save(os.path.join("jackets", f"{m.id}.png"), "png")
