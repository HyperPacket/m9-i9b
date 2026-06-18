"""End-to-end NL-question pipeline against the recipe KG.

Wires `mapper.detect_shape → mapper.extract_slots → mapper.compile_to_cypher
→ driver.session().run(cypher, **params)` into one function. Raises
`UnsupportedQueryError` (fail-loud) when the question is off-template.
"""

from mapper import (
    detect_shape,
    extract_slots,
    compile_to_cypher,
    UnsupportedQueryError,
)

def answer(driver, question: str) -> list[dict]:
    shape = detect_shape(question)
    if shape is None:
        raise UnsupportedQueryError(question)
    slots = extract_slots(question, shape)
    cypher, params = compile_to_cypher(shape, slots)
    with driver.session() as session:
        result = session.run(cypher, **params)
        return [row.data() for row in result]
