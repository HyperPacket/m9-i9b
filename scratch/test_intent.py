import json
import re

def detect_shape(question: str):
    text = question.lower()
    
    if "but not" in text:
        return "q14"
    if "or any subtype" in text or "or any kind" in text:
        return "q13"
    if "optionally tagged" in text:
        return "q15"
    if "authors of" in text:
        return "q12"
    if "ingredients used in" in text:
        return "q11"
    if re.search(r"under \d+ minutes", text):
        return "q10"
    if "ranked by popularity" in text or "most popular" in text:
        return "q9"
    if "require " in text:
        return "q7"
    
    # by author
    if "by author" in text or "by " in text:
        if "use " in text or "with " in text:
            return "q8"
        return "q2"
        
    hierarchical = ["asian", "chinese"]
    is_hierarchical = any(h in text for h in hierarchical)
    
    has_cuisine = any(c in text for c in ["italian", "asian", "sichuan", "chinese"])
    has_ingredient = "use " in text or "with " in text
    
    if has_cuisine:
        if has_ingredient:
            return "q6" if is_hierarchical else "q5"
        else:
            return "q4" if is_hierarchical else "q3"
            
    if has_ingredient:
        return "q1"
        
    return None

def main():
    with open('data/eval_questions.jsonl') as f:
        for line in f:
            data = json.loads(line)
            q = data['question_text']
            expected = data['shape']
            actual = detect_shape(q)
            print(f"{'PASS' if expected == actual else 'FAIL'} | {expected} | {actual} | {q}")

if __name__ == "__main__":
    main()
