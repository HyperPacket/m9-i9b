"""Intent classifier — map NL question to a canonical ShapeId.

This file is your responsibility. Read the 15 supported shapes in
`shapes.ShapeId` and `shapes.CANONICAL_CYPHER`, then implement
`detect_shape` so that each of the 15 canonical eval questions in
`data/eval_questions.jsonl` is classified to the gold shape, and
adversarial / off-template questions return None.

The deterministic mapper is the production-discipline arm of M9B; a
classifier that returns the wrong shape on a supported question is a
real bug, and a classifier that returns a confident answer on an
off-template question is the silent-failure mode the Reading warns
against. Prefer None over a false positive.
"""

from .shapes import ShapeId
import re

HIERARCHICAL_CUISINES = {"asian", "chinese", "european", "world"}
ALL_CUISINES = {"asian", "chinese", "european", "world", "sichuan", "cantonese", "italian", "tuscan"}
ALL_INGREDIENTS = {"spice", "peppercorn", "szechuanpeppercorn", "herb", "basil", "ginger", "garlic", "tomato"}

def detect_shape(question: str) -> ShapeId | None:
    text = question.lower()
    
    if "but not" in text:
        return ShapeId.Q14
    if "or any subtype" in text or "or any kind" in text:
        return ShapeId.Q13
    if "optionally tagged" in text:
        return ShapeId.Q15
    if "authors of" in text:
        return ShapeId.Q12
    if "ingredients used in" in text:
        return ShapeId.Q11
    if re.search(r"under \d+\s*minutes", text):
        return ShapeId.Q10
    if "ranked by popularity" in text or "most popular" in text:
        return ShapeId.Q9
    if "require" in text:
        return ShapeId.Q7
        
    if "by author" in text or "by " in text:
        if "use " in text or "with " in text:
            return ShapeId.Q8
        return ShapeId.Q2
        
    is_hierarchical = any(h in text for h in HIERARCHICAL_CUISINES)
    has_cuisine = any(c in text for c in ALL_CUISINES)
    has_ingredient = "use " in text or "with " in text
    
    if has_cuisine:
        if has_ingredient:
            return ShapeId.Q6 if is_hierarchical else ShapeId.Q5
        else:
            return ShapeId.Q4 if is_hierarchical else ShapeId.Q3
            
    if has_ingredient:
        return ShapeId.Q1
        
    return None
