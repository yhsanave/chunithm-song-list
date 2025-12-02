from typing import List, Optional
from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship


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
