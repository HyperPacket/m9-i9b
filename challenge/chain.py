"""GraphCypherQAChain-style helper for the live-LLM Tier 3 path.

Triple-stated Tier 3 scoring methodology (verbatim in
integration-task-spec.md, the published Integration Guide Tier 3
section, and this docstring):

- The 15 canonical eval questions in data/eval_questions.jsonl are scored by
  exact-result-set equivalence against the deterministic mapper's output on
  the same fixture graph (the deterministic mapper is the gold).
- A Tier 3 answer is correct iff the executed Cypher returns exactly the
  same set of result rows as the deterministic mapper for that question;
  row order matters only for the two ranked questions (#9, #12) where
  ORDER BY is in the canonical shape.
- A Tier 3 answer that raises UnsupportedCypherError (allowlist rejection)
  counts as incorrect for that question but is REPORTED SEPARATELY in the autograder summary
  so learners can distinguish "LLM emitted unsafe Cypher"
  from "LLM emitted safe-but-wrong Cypher".
- Aggregation: report per-question correctness plus an overall accuracy
  (correct / 15). No partial credit on rows.
"""

from __future__ import annotations

from typing import Any

from .allowlist import UnsupportedCypherError, validate_query_shape
from .few_shots import EXAMPLE_PAIRS, SCHEMA_PREAMBLE


# Graceful import — langchain_neo4j is optional (not installed in CI).
# When unavailable, set the symbol to None and let callers decide whether
# to skip with a clear reason or use a fake.
try:
    from langchain_neo4j import GraphCypherQAChain  # type: ignore
    LANGCHAIN_AVAILABLE = True
except ImportError:
    GraphCypherQAChain = None  # type: ignore
    LANGCHAIN_AVAILABLE = False


def build_prompt(question: str) -> str:
    import json
    parts = [SCHEMA_PREAMBLE]
    for ex in EXAMPLE_PAIRS:
        parts.append(f"Q: {ex['q']}\nCypher: {ex['cypher']}\nParams: {json.dumps(ex['params'])}")
    parts.append(f"Q: {question}\nCypher:")
    return "\n\n".join(parts)


def run_chain(driver, llm_client, question: str) -> dict[str, Any]:
    import json
    prompt = build_prompt(question)
    response = llm_client.invoke(prompt)
    content = response.content if hasattr(response, "content") else str(response)
    
    if "Params:" in content:
        cypher, params_str = content.split("Params:", 1)
        cypher = cypher.strip()
        if cypher.startswith("Cypher:"):
            cypher = cypher[7:].strip()
        try:
            params = json.loads(params_str.strip())
        except Exception:
            params = {}
    else:
        cypher = content.strip()
        if cypher.startswith("Cypher:"):
            cypher = cypher[7:].strip()
        params = {}
        
    try:
        validate_query_shape(cypher)
    except UnsupportedCypherError as e:
        return {
            "question": question,
            "cypher": cypher,
            "params": params,
            "rows": [],
            "rejected": True,
            "rejection_reason": str(e)
        }
        
    with driver.session() as session:
        result = session.run(cypher, **params)
        rows = [row.data() for row in result]
        
    return {
        "question": question,
        "cypher": cypher,
        "params": params,
        "rows": rows,
        "rejected": False,
        "rejection_reason": None
    }
