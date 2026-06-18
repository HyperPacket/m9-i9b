"""Slot extraction — fill the named slots a shape's Cypher template needs.

Each shape in `shapes.CANONICAL_CYPHER` carries `$param` placeholders.
Your `extract_slots(question, shape)` returns a dict whose keys are the
parameter names the template expects, e.g.:

  ShapeId.Q1 → {"ingredient": "ginger"}
  ShapeId.Q5 → {"cuisine": "Sichuan", "ingredient": "ginger"}
  ShapeId.Q9 → {"cuisine": "Italian"}
  ShapeId.Q10 → {"max_minutes": 30}
  ShapeId.Q14 → {"ingredient": "ginger", "exclude_ingredient": "garlic"}

See `data/eval_questions.jsonl` for the gold (question_text, shape, slots)
triples used by the autograder.
"""

from .shapes import ShapeId
import re
import spacy

nlp = spacy.load("en_core_web_sm")

CUISINES = ['World', 'Asian', 'Chinese', 'Sichuan', 'Cantonese', 'European', 'Italian', 'Tuscan']
INGREDIENTS = ['spice', 'peppercorn', 'szechuanPeppercorn', 'herb', 'basil', 'ginger', 'garlic', 'tomato']

def extract_slots(question: str, shape: ShapeId) -> dict:
    slots = {}
    text_lower = question.lower()
    
    def find_in_text(vocab):
        for item in vocab:
            if item.lower() in text_lower:
                return item
        return None
        
    if shape == ShapeId.Q1:
        slots["ingredient"] = find_in_text(INGREDIENTS)
    elif shape == ShapeId.Q2:
        doc = nlp(question)
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                slots["author"] = ent.text
    elif shape == ShapeId.Q3:
        slots["cuisine"] = find_in_text(CUISINES)
    elif shape == ShapeId.Q4:
        slots["cuisine"] = find_in_text(CUISINES)
    elif shape == ShapeId.Q5:
        slots["cuisine"] = find_in_text(CUISINES)
        slots["ingredient"] = find_in_text(INGREDIENTS)
    elif shape == ShapeId.Q6:
        slots["cuisine"] = find_in_text(CUISINES)
        slots["ingredient"] = find_in_text(INGREDIENTS)
    elif shape == ShapeId.Q7:
        match = re.search(r"require\s+(.+)\s+technique", text_lower)
        if match:
            slots["technique"] = match.group(1)
        elif "wok" in text_lower:
            slots["technique"] = "wok"
    elif shape == ShapeId.Q8:
        doc = nlp(question)
        for ent in doc.ents:
            if ent.label_ == "PERSON":
                slots["author"] = ent.text
        slots["ingredient"] = find_in_text(INGREDIENTS)
    elif shape == ShapeId.Q9:
        slots["cuisine"] = find_in_text(CUISINES)
    elif shape == ShapeId.Q10:
        match = re.search(r"under (\d+)\s*minutes", text_lower)
        if match:
            slots["max_minutes"] = int(match.group(1))
    elif shape == ShapeId.Q11:
        slots["cuisine"] = find_in_text(CUISINES)
    elif shape == ShapeId.Q12:
        slots["cuisine"] = find_in_text(CUISINES)
    elif shape == ShapeId.Q13:
        slots["ingredient"] = find_in_text(INGREDIENTS)
    elif shape == ShapeId.Q14:
        parts = text_lower.split("but not")
        if len(parts) == 1:
            parts = text_lower.split("without")
            
        ing_pos = None
        for i in INGREDIENTS:
            if i.lower() in parts[0]:
                ing_pos = i
                break
        ing_neg = None
        if len(parts) > 1:
            for i in INGREDIENTS:
                if i.lower() in parts[1]:
                    ing_neg = i
                    break
        slots["ingredient"] = ing_pos
        slots["exclude_ingredient"] = ing_neg
    elif shape == ShapeId.Q15:
        match = re.search(r"tagged with\s+(.+)\s+technique", text_lower)
        if match:
            slots["technique"] = match.group(1)
        elif "wok" in text_lower:
            slots["technique"] = "wok"
            
    return slots
