
import sqlite3

from pathlib import Path
from contextlib import closing
from datetime import datetime


# ==========================================
# DATABASE CONFIGURATION
# ==========================================

DATABASE_PATH = (
    Path(__file__).resolve().parent
    / "research.db"
)


# ==========================================
# DATABASE CONNECTION
# ==========================================

def get_connection():

    connection = sqlite3.connect(
        DATABASE_PATH,
        timeout=15
    )

    connection.row_factory = sqlite3.Row

    connection.execute(
        "PRAGMA foreign_keys = ON"
    )

    return connection


# ==========================================
# INITIALIZE DATABASE
# ==========================================

def initialize_database():

    with closing(get_connection()) as connection:

        with connection:

            cursor = connection.cursor()

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS
                research_sessions (

                    id INTEGER PRIMARY KEY
                    AUTOINCREMENT,

                    topic TEXT NOT NULL,

                    created_at TEXT NOT NULL,

                    report TEXT,

                    evaluation_score REAL,

                    sufficient INTEGER NOT NULL,

                    execution_time REAL

                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS
                research_sources (

                    id INTEGER PRIMARY KEY
                    AUTOINCREMENT,

                    session_id INTEGER NOT NULL,

                    title TEXT,

                    url TEXT NOT NULL,

                    relevance_score REAL,

                    FOREIGN KEY (session_id)
                    REFERENCES research_sessions(id)
                    ON DELETE CASCADE

                )
            """)

            cursor.execute("""
                CREATE TABLE IF NOT EXISTS
                research_evidence (

                    id INTEGER PRIMARY KEY
                    AUTOINCREMENT,

                    source_id INTEGER NOT NULL,

                    evidence TEXT NOT NULL,

                    FOREIGN KEY (source_id)
                    REFERENCES research_sources(id)
                    ON DELETE CASCADE

                )
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_research_topic
                ON research_sessions(topic)
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_source_session
                ON research_sources(session_id)
            """)

            cursor.execute("""
                CREATE INDEX IF NOT EXISTS
                idx_evidence_source
                ON research_evidence(source_id)
            """)

    print("Database initialized successfully.")

    print("Database location:", DATABASE_PATH)


# ==========================================
# SAVE RESEARCH SESSION
# ==========================================

def save_research_session(
    topic,
    report,
    findings,
    evaluation,
    execution_time
):

    initialize_database()

    created_at = datetime.now().isoformat(
        timespec="seconds"
    )

    with closing(get_connection()) as connection:

        with connection:

            cursor = connection.cursor()

            # Save main research session

            cursor.execute("""
                INSERT INTO research_sessions (
                    topic,
                    created_at,
                    report,
                    evaluation_score,
                    sufficient,
                    execution_time
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                topic,
                created_at,
                report,
                evaluation.get("overall_score"),
                int(evaluation.get("sufficient", False)),
                execution_time
            ))

            session_id = cursor.lastrowid

            # Save research sources

            for source in findings:

                relevance = source.get(
                    "relevance", {}
                )

                relevance_score = relevance.get(
                    "score"
                )

                cursor.execute("""
                    INSERT INTO research_sources (
                        session_id,
                        title,
                        url,
                        relevance_score
                    )
                    VALUES (?, ?, ?, ?)
                """, (
                    session_id,
                    source.get("title", ""),
                    source["url"],
                    relevance_score
                ))

                source_id = cursor.lastrowid

                # Save evidence for each source

                for item in source.get("claims", []):

                    evidence = item.get(
                        "evidence", ""
                    ).strip()

                    if not evidence:
                        continue

                    cursor.execute("""
                        INSERT INTO research_evidence (
                            source_id,
                            evidence
                        )
                        VALUES (?, ?)
                    """, (
                        source_id,
                        evidence
                    ))

    print("\nResearch saved to SQLite.")

    print("Research session ID:", session_id)

    return session_id


# ==========================================
# GET RESEARCH HISTORY
# ==========================================

def get_research_history(limit=20):

    with closing(get_connection()) as connection:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                rs.id,
                rs.topic,
                rs.created_at,
                rs.evaluation_score,
                rs.sufficient,
                rs.execution_time,

                (
                    SELECT COUNT(*)
                    FROM research_sources
                    WHERE session_id = rs.id
                ) AS source_count

            FROM research_sessions AS rs

            ORDER BY rs.id DESC

            LIMIT ?
        """, (limit,))

        rows = cursor.fetchall()

        history = []

        for row in rows:

            item = dict(row)

            item["sufficient"] = bool(
                item["sufficient"]
            )

            history.append(item)

        return history


# ==========================================
# GET COMPLETE RESEARCH SESSION
# ==========================================

def get_research_session(session_id):

    with closing(get_connection()) as connection:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT *
            FROM research_sessions
            WHERE id = ?
        """, (session_id,))

        session = cursor.fetchone()

        if session is None:
            return None

        result = dict(session)

        result["sufficient"] = bool(
            result["sufficient"]
        )

        cursor.execute("""
            SELECT *
            FROM research_sources
            WHERE session_id = ?
            ORDER BY id
        """, (session_id,))

        sources = cursor.fetchall()

        result["sources"] = []

        for citation_id, source in enumerate(
            sources,
            start=1
        ):

            source_data = dict(source)

            source_data["citation_id"] = citation_id

            cursor.execute("""
                SELECT evidence
                FROM research_evidence
                WHERE source_id = ?
                ORDER BY id
            """, (source["id"],))

            evidence_rows = cursor.fetchall()

            source_data["evidence"] = [
                row["evidence"]
                for row in evidence_rows
            ]

            result["sources"].append(
                source_data
            )

        return result


# ==========================================
# SEARCH PREVIOUS RESEARCH
# ==========================================

def search_research_history(keyword, limit=20):

    with closing(get_connection()) as connection:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT
                id,
                topic,
                created_at,
                evaluation_score,
                sufficient,
                execution_time

            FROM research_sessions

            WHERE instr(
                lower(topic),
                lower(?)
            ) > 0

            ORDER BY id DESC

            LIMIT ?
        """, (
            keyword,
            limit
        ))

        rows = cursor.fetchall()

        results = []

        for row in rows:

            item = dict(row)

            item["sufficient"] = bool(
                item["sufficient"]
            )

            results.append(item)

        return results


# ==========================================
# DATABASE INFORMATION
# ==========================================

def show_database_info():

    with closing(get_connection()) as connection:

        cursor = connection.cursor()

        cursor.execute("""
            SELECT name
            FROM sqlite_master
            WHERE type = 'table'
            AND name NOT LIKE 'sqlite_%'
            ORDER BY name
        """)

        tables = cursor.fetchall()

        print("\nDATABASE INFORMATION")
        print("=" * 50)

        for table in tables:

            print("Table:", table["name"])

        print("=" * 50)

        print("Total tables:", len(tables))

        cursor.execute("""
            SELECT COUNT(*)
            FROM research_sessions
        """)

        print(
            "Total research sessions:",
            cursor.fetchone()[0]
        )

        cursor.execute("""
            SELECT COUNT(*)
            FROM research_sources
        """)

        print(
            "Total research sources:",
            cursor.fetchone()[0]
        )

        cursor.execute("""
            SELECT COUNT(*)
            FROM research_evidence
        """)

        print(
            "Total evidence items:",
            cursor.fetchone()[0]
        )


# ==========================================
# STANDALONE TEST
# ==========================================

if __name__ == "__main__":

    initialize_database()

    show_database_info()

    history = get_research_history()

    print("\nRESEARCH HISTORY")
    print("=" * 50)

    if not history:

        print("No previous research found.")

    else:

        for item in history:

            print("Session ID:", item["id"])
            print("Topic:", item["topic"])
            print("Date:", item["created_at"])
            print("Score:", item["evaluation_score"])
            print("Sources:", item["source_count"])
            print("Sufficient:", item["sufficient"])
            print("-" * 50)
