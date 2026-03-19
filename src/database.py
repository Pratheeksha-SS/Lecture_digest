#database.py
import json
import os
from datetime import datetime
from typing import List, Optional

# Try to import SQLAlchemy, but provide file-based fallback if not available
try:
    from sqlalchemy import create_engine, Column, Integer, String, Text, DateTime
    from sqlalchemy.ext.declarative import declarative_base
    from sqlalchemy.orm import sessionmaker
    HAS_SQLALCHEMY = True
except Exception:
    HAS_SQLALCHEMY = False

# Create data folder if not exists (used by both storage modes)
if not os.path.exists("data"):
    os.makedirs("data")


class SimpleLecture:
    """Simple data class for lectures when SQLAlchemy isn't available."""

    def __init__(self, title: str, transcript: str, summary: str, file_path: str, questions: str = None, examples: str = None):
        self.id = None  # Will be set when saved
        self.title = title
        self.transcript = transcript
        self.summary = summary
        self.questions = questions  # JSON string
        self.examples = examples    # JSON string
        self.file_path = file_path
        self.created_at = datetime.now()


class SimpleDB:
    """File-based storage when SQLAlchemy isn't available."""

    def __init__(self):
        self.json_path = "data/lectures.json"
        self._ensure_file()
        self._load()

    def _ensure_file(self):
        if not os.path.exists(self.json_path):
            with open(self.json_path, "w") as f:
                json.dump({"lectures": [], "next_id": 1}, f)

    def _load(self):
        with open(self.json_path) as f:
            self.data = json.load(f)

    def _save(self):
        with open(self.json_path, "w") as f:
            json.dump(self.data, f, default=str)

    def add(self, lecture):
        lecture.id = self.data["next_id"]
        self.data["next_id"] += 1
        self.data["lectures"].append({
            "id": lecture.id,
            "title": lecture.title,
            "transcript": lecture.transcript,
            "summary": lecture.summary,
            "questions": lecture.questions,
            "examples": lecture.examples,
            "file_path": lecture.file_path,
            "created_at": lecture.created_at.isoformat()
        })
        self._save()

    def query(self, Lecture):
        """Takes Lecture class for SQLAlchemy compatibility."""

        class QueryResult:
            def __init__(self, data, db_instance):
                self.data = data
                self.db = db_instance
                self.filtered_ids = None

            def order_by(self, _):
                return self

            def all(self):
                lectures = self.data["lectures"]
                if self.filtered_ids is not None:
                    lectures = [l for l in lectures if l["id"] in self.filtered_ids]

                result = []
                for l in lectures:
                    lecture = SimpleLecture(
                        title=l["title"],
                        transcript=l["transcript"],
                        summary=l["summary"],
                        file_path=l["file_path"],
                        questions=l.get("questions"),
                        examples=l.get("examples")
                    )
                    lecture.id = l["id"]
                    lecture.created_at = datetime.fromisoformat(l["created_at"])
                    result.append(lecture)
                return result

            def filter(self, condition):
                # Simple filter for id == value
                if hasattr(condition, 'left') and hasattr(condition, 'right'):
                    # Assuming condition is like Lecture.id == lec.id
                    if hasattr(condition.left, 'key') and condition.left.key == 'id':
                        self.filtered_ids = [condition.right.value]
                return self

            def delete(self):
                if self.filtered_ids:
                    for id in self.filtered_ids:
                        self.db.delete_by_id(id)

        return QueryResult(self.data, self)

    def delete_by_id(self, id):
        self.data["lectures"] = [l for l in self.data["lectures"] if l["id"] != id]
        self._save()

    def commit(self):
        self._save()

    def close(self):
        pass


if HAS_SQLALCHEMY:
    # SQLAlchemy mode - use full database engine
    engine = create_engine("sqlite:///data/lectures.db", echo=False)
    Base = declarative_base()

    class Lecture(Base):
        __tablename__ = "lectures"

        id = Column(Integer, primary_key=True)
        title = Column(String(200))
        transcript = Column(Text)
        summary = Column(Text)
        questions = Column(Text)  # JSON string of questions list
        examples = Column(Text)   # JSON string of examples list
        file_path = Column(String(300))
        created_at = Column(DateTime, default=datetime.now)

    # Create tables
    Base.metadata.create_all(engine)
    SessionLocal = sessionmaker(bind=engine)

else:
    # Simple mode - use file storage
    Lecture = SimpleLecture
    SessionLocal = SimpleDB
