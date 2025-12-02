import json

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from model import Music

engine = create_engine("sqlite:///db.sqlite")
Session = sessionmaker(bind=engine)
session = Session()

musics = session.execute(select(Music)).scalars().all()
output = []
for m in musics:
    output.append({
        'id': m.id,
        'name': m.name,
        'artist': m.artist,
        'jacket': f'/jackets/{m.id}.webp',
        'releaseDate': m.releaseDate,
        'genres': [{'id': g.id, 'name': g.name} for g in m.genres],
        'difficulties': [{
            'id': d.difficultyType.id,
            'name': d.difficultyType.data,
            'level': d.level + (d.levelDecimal / 100),
            'notesDesigner': d.notesDesigner
        } for d in m.difficulties],
    })

with open('export.json', 'w', encoding='utf8') as f:
    json.dump(output, f, ensure_ascii=False)
