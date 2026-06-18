# Integration 9B — Learner Notes

Document your design choices and what you learned. The TA rubric
references this file directly — incomplete or perfunctory answers reduce
your score.

## 1. Intents you handled and how you classified them

Describe your `detect_shape` rules. Which question shapes were easy to
discriminate, which were ambiguous, and how did you handle the
ambiguities? Cite at least one specific question from
`data/eval_questions.jsonl` where two shapes were plausible candidates.

> Question shapes with unique cue words like "ranked by popularity" (Q9) or "under <N> minutes" (Q10) were very easy to detect using basic string matching or regexes. A notable ambiguity was between Q5 and Q6 for "Find Sichuan recipes that use ginger" versus "Find Chinese recipes that use ginger". Both contain a cuisine and an ingredient, but Chinese is a hierarchical taxonomy root and Sichuan is a leaf node. I handled this by defining `HIERARCHICAL_CUISINES = {"asian", "chinese", "european", "world"}` and using it to route to Q6 if true, or Q5 otherwise.

## 2. A question that worked end-to-end

Pick one of the 15 canonical questions, walk through the pipeline:
what `detect_shape` returned, what `extract_slots` returned, the
compiled Cypher (with $param placeholders), the bound params dict, and
the rows the driver returned. Paste the actual CLI output.

> For "Find Italian recipes":
> 1. `detect_shape` returned `ShapeId.Q3`
> 2. `extract_slots` returned `{"cuisine": "Italian"}`
> 3. Cypher: `MATCH (r:Recipe)-[:OF_CUISINE]->(:Cuisine {name: $cuisine}) RETURN r.name AS recipe ORDER BY r.name LIMIT 50`
> 4. Params: `{"cuisine": "Italian"}`
> CLI Output:
> `{'recipe': 'Bolognese'}`
> `{'recipe': 'Lasagna'}`
> `{'recipe': 'Margherita Pizza'}`
> `{'recipe': 'Risotto'}`

## 3. A failure mode you diagnosed

Either a question that you initially mis-classified (and why), or an
adversarial / off-template question and what your `UnsupportedQueryError`
message told the caller. If you implemented Tier 3, you may also use a
case where the LLM emitted unsafe Cypher and your allowlist rejected it
— describe the prompt, the Cypher returned, and the clause that
triggered the rejection.

> I diagnosed the failure mode of the Tier 3 LLM emitting unsafe Cypher, specifically adversarial deletion commands like "delete all recipes". The LLM produced `MATCH (r:Recipe) DETACH DELETE r`, which violated the constraint because it included `DELETE`. The allowlist threw `UnsupportedCypherError`, rejecting the query prior to execution.

## 4. A design tradeoff between the deterministic mapper and the Tier 3 chain

When would you prefer the deterministic mapper over the LLM chain in
production, and vice versa? Cite a concrete dimension (latency,
auditability, schema-coverage cost, distribution-shift robustness,
operational risk) for each side. Both implementations are first-class —
your answer should reflect that, not pick a winner.

> The deterministic mapper is highly preferable for latency and operational risk because it is extremely fast and executes predictable Cypher strings, ensuring zero Cypher injection vulnerability by offloading parameters entirely. The live-LLM Tier 3 chain is preferable for schema-coverage cost and distribution-shift robustness, as it adapts well to edge cases and flexible phrasings without requiring engineers to manually map out regex paths for an ever-expanding vocabulary or schema.
