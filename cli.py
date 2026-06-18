"""Command-line entry point: python cli.py "Find Italian recipes"

Connects to Neo4j (env vars or local docker-compose defaults), routes the
question through the pipeline, and pretty-prints the top results. Exit 0
on success, 1 if the pipeline raises UnsupportedQueryError, 2 on any
other error.
"""

from __future__ import annotations

import os
import sys

from neo4j import GraphDatabase

from mapper import UnsupportedQueryError
from pipeline import answer


NEO4J_URI = os.environ.get("NEO4J_URI", "bolt://localhost:7687")
NEO4J_USER = os.environ.get("NEO4J_USER", "neo4j")
NEO4J_PASSWORD = os.environ.get("NEO4J_PASSWORD", "testtest")


def main(argv: list[str]) -> int:
    if len(argv) < 2:
        print("Usage: python cli.py <question>", file=sys.stderr)
        return 2

    question = argv[1]
    driver = GraphDatabase.driver(NEO4J_URI, auth=(NEO4J_USER, NEO4J_PASSWORD))
    
    try:
        rows = answer(driver, question)
        if not rows:
            print("(no results)")
        else:
            for row in rows:
                print(row)
    except UnsupportedQueryError as e:
        print(str(e), file=sys.stderr)
        return 1
    finally:
        driver.close()

    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
