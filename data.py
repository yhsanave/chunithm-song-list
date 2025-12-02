import glob
from typing import List
import xml.etree.ElementTree as ET
import os

from rich.progress import track

from sqlalchemy import create_engine
from sqlalchemy.dialects.sqlite import insert
from sqlalchemy.orm import sessionmaker

import config
from model import Base, Music, Difficulty, DifficultyType, ReleaseTag, Genre, MusicGenre

files = glob.glob(os.path.join(config.CHUNITHM_PATH, r"\**\Music.xml"), recursive=True)


def populate_from_xml(path: str) -> None:
    releaseTagId: int = 0
    musicGenres: List[MusicGenre] = []

    tree = ET.parse(path)
    root = tree.getroot()

    musicId = root.findtext("./dataName")

    releaseTagElem = root.find("./releaseTagName")
    if releaseTagElem is not None:
        releaseStmt = (
            insert(ReleaseTag)
            .values(
                id=int(releaseTagElem.findtext("./id", 0)),
                name=releaseTagElem.findtext("./str"),
            )
            .on_conflict_do_nothing()
        )
        session.execute(releaseStmt)
        releaseTagId = int(releaseTagElem.findtext("./id", 0))

    genreElems = root.findall("./genreNames/list/StringID")
    for g in genreElems:
        genreStmt = (
            insert(Genre)
            .values(id=int(g.findtext("./id", 0)), name=g.findtext("./str"))
            .on_conflict_do_nothing()
        )
        session.execute(genreStmt)
        musicGenres.append(
            MusicGenre(musicId=musicId, genreId=int(g.findtext("./id", 0)))
        )

    nameElem = root.find("./name")
    artistNameElem = root.find("./artistName")
    jacketFileElem = root.find("./jaketFile")
    jacketPath = (
        f"{path[:-9]}{jacketFileElem.findtext('./path', '')}"
        if jacketFileElem is not None
        else ""
    )
    music = Music(
        id=musicId,
        name=nameElem.findtext("./str") if nameElem is not None else "",
        sortName=root.findtext("./sortName"),
        artist=artistNameElem.findtext("./str") if artistNameElem is not None else "",
        jacketFile=jacketPath,
        releaseDate=root.findtext("./releaseDate"),
        releaseTagId=releaseTagId,
    )
    session.merge(music)
    for mg in musicGenres:
        session.merge(mg)

    difficultyElems = root.findall("./fumens/MusicFumenData")
    for diff in difficultyElems:
        diffTypeId: int = 0
        diffTypeElem = diff.find("./type")
        if diffTypeElem is not None:
            diffTypeId = int(diffTypeElem.findtext("./id", 0))
            diffTypeStmt = (
                insert(DifficultyType)
                .values(
                    id=diffTypeId,
                    name=diffTypeElem.findtext("./str"),
                    data=diffTypeElem.findtext("./data"),
                )
                .on_conflict_do_nothing()
            )
            session.execute(diffTypeStmt)

        difficulty = Difficulty(
            id=diff.findtext("./file/path"),
            level=int(diff.findtext("./level", 0)),
            levelDecimal=int(diff.findtext("./levelDecimal", 0)),
            notesDesigner=diff.findtext("./notesDesigner"),
            defaultBpm=int(diff.findtext("./defaultBpm", 0)),
            difficultyTypeId=diffTypeId,
            musicId=musicId,
        )
        if difficulty.id != "":
            session.merge(difficulty)

    session.commit()


if __name__ == "__main__":
    engine = create_engine(config.DATABASE_STRING)
    Base.metadata.drop_all(
        engine,
        [
            Base.metadata.tables[t]
            for t in Base.metadata.tables
            if t.startswith("data_")
        ],
    )
    Base.metadata.create_all(engine)
    Session = sessionmaker(bind=engine)
    session = Session()

    for f in track(files):
        populate_from_xml(f)
