from typing import Dict, List, Optional
from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship
import pykakasi

import config

kakasi = pykakasi.kakasi()
kakasi.setMode("H", "a")  # Hiragana to ascii, default: no conversion
kakasi.setMode("K", "a")  # Katakana to ascii, default: no conversion
kakasi.setMode("J", "a")  # Japanese to ascii, default: no conversion
kakasi.setMode("r", "Hepburn")  # default: use Hepburn Roman tabl
kakasi.setMode("s", True)  # add space, default: no separator
kakasi.setMode("C", True)  # capitalize, default: no capitalize
conv = kakasi.getConverter()


class Base(DeclarativeBase):
    pass


class MusicGenre(Base):
    __tablename__ = "data_musicGenres"

    musicId: Mapped[str] = mapped_column(ForeignKey("data_music.id"), primary_key=True)
    genreId: Mapped[int] = mapped_column(ForeignKey("data_genre.id"), primary_key=True)


class ReleaseTag(Base):
    __tablename__ = "data_releaseTag"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(20))


class Genre(Base):
    __tablename__ = "data_genre"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(20))


class DifficultyType(Base):
    __tablename__ = "data_difficultyType"

    id: Mapped[int] = mapped_column(primary_key=True)
    name: Mapped[str] = mapped_column(String(20))
    data: Mapped[str] = mapped_column(String(20))


class Difficulty(Base):
    __tablename__ = "data_difficulty"

    id: Mapped[str] = mapped_column(String(20), primary_key=True)
    level: Mapped[int] = mapped_column(Integer)
    levelDecimal: Mapped[int] = mapped_column(Integer)
    notesDesigner: Mapped[Optional[str]] = mapped_column(String(100))
    defaultBpm: Mapped[int] = mapped_column(Integer)

    difficultyTypeId: Mapped[int] = mapped_column(ForeignKey("data_difficultyType.id"))
    difficultyType: Mapped["DifficultyType"] = relationship()

    musicId: Mapped[str] = mapped_column(ForeignKey("data_music.id"))
    music: Mapped["Music"] = relationship()


class Music(Base):
    __tablename__ = "data_music"

    id: Mapped[str] = mapped_column(String(10), primary_key=True)
    name: Mapped[str] = mapped_column(String(100))
    sortName: Mapped[str] = mapped_column(String(100))
    jacketFile: Mapped[str] = mapped_column(String(100))
    artist: Mapped[str] = mapped_column(String(100))
    releaseDate: Mapped[Optional[str]] = mapped_column(String(8))

    genres: Mapped[List["Genre"]] = relationship(
        "Genre", secondary="data_musicGenres", backref="musics"
    )

    releaseTagId: Mapped[int] = mapped_column(ForeignKey("data_releaseTag.id"))
    releaseTag: Mapped["ReleaseTag"] = relationship()

    difficulties: Mapped[List["Difficulty"]] = relationship()

    def get_jacket_url(self) -> str:
        return f"{config.GITHUB_BASE_URL}jackets/{self.id}.png"

    def get_difficulties(self) -> Dict:
        levels = {
            d.difficultyType.data: f"{d.level}.{d.levelDecimal}"
            for d in self.difficulties
        }

        # Default to empty strings for missing difficulties
        levels = {
            "BASIC": levels.get("BASIC", ""),
            "ADVANCED": levels.get("ADVANCED", ""),
            "EXPERT": levels.get("EXPERT", ""),
            "MASTER": levels.get("MASTER", ""),
            "ULTIMA": levels.get("ULTIMA", ""),
            "WORLD'S END": levels.get("WORLD'S END", ""),
        }

        return levels

    def asdict(self) -> Dict:
        return {
            "ID": self.id,
            "JacketURL": self.get_jacket_url(),
            "Name": self.name,
            "NameRomanized": conv.do(self.name),
            "Artist": self.artist,
            "ArtistRomanized": conv.do(self.artist),
            "ReleaseDate": self.releaseDate,
            "ReleaseTag": self.releaseTag.name,
            "Genres": ", ".join([g.name for g in self.genres]),
            **self.get_difficulties(),
        }

    def to_row(self) -> List:
        return list(self.asdict().values())

    def get_row_headers(self) -> List[str]:
        return list(self.asdict().keys())
