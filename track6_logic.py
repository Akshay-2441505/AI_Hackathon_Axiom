"""Propositional knowledge base over a single implicit patient `x`.

Rules are written with explicit predicate notation (Fever(x), Cough(x), ...)
to match the hackathon doc's FOL-style syntax, but are evaluated
propositionally against one patient - there is no unification/multi-object
binding here, just a faithful *notation* over a single-patient KB.

Negation-as-failure (NAF): a premise can be negated, e.g. ¬Rash(x). Under the
closed-world assumption, a negated symptom premise is satisfied whenever that
symptom was NOT selected as present. To keep this sound without a full
stratified-negation solver, negation is only ever applied to base SYMPTOMS
(leaf facts fixed at query time), never to derived conditions - so a
negative premise's truth value can never flip mid-inference.
"""

SYMPTOMS = [
    "Fever",
    "Cough",
    "Fatigue",
    "SoreThroat",
    "Rash",
    "ShortnessOfBreath",
    "Headache",
    "RunnyNose",
]

# Each rule: (premises: tuple of (predicate_name, negated), conclusion)
RULES = [
    ((("Fever", False), ("Cough", False)),
     "RespiratoryInfection"),

    ((("Fever", False), ("Rash", False)),
     "Measles"),

    ((("Fatigue", False), ("SoreThroat", False), ("ShortnessOfBreath", True)),
     "Flu"),

    ((("ShortnessOfBreath", False), ("Cough", False)),
     "Pneumonia"),

    ((("Fever", False), ("Headache", False), ("Rash", True)),
     "Malaria"),

    ((("RunnyNose", False), ("SoreThroat", False), ("Fever", True)),
     "CommonCold"),

    ((("RespiratoryInfection", False), ("ShortnessOfBreath", False)),
     "SevereRespiratoryInfection"),

    ((("Fever", False), ("Fatigue", False), ("Headache", False), ("Rash", False)),
     "Dengue"),

    ((("Headache", False), ("Fatigue", False), ("Fever", True), ("Cough", True)),
     "Migraine"),

    ((("Fever", False), ("Cough", False), ("ShortnessOfBreath", False), ("Fatigue", False)),
     "Covid19Suspected"),
]

CONDITIONS = sorted({concl for _, concl in RULES})


def lit_str(name, negated):
    """Formats a predicate literal, e.g. ('Rash', True) -> '¬Rash(x)'."""
    p = f"{name}(x)"
    return f"¬{p}" if negated else p


def _rule_str(premises, conclusion):
    return f"{' ∧ '.join(lit_str(n, neg) for n, neg in premises)} → {conclusion}(x)"


def forward_chaining(known_symptoms):
    """Returns (derived_conditions, trace_lines, ranked_conditions, specificity).

    ranked_conditions orders derived conditions by rule specificity (number of
    premises in the rule that fired it) descending, giving a simple
    differential-diagnosis ordering when multiple conditions are derived.
    """
    facts = set(known_symptoms)
    trace = [f"Initial facts: {', '.join(f'{s}(x)' for s in sorted(facts)) if facts else '(none)'}"]

    specificity = {}
    changed = True
    while changed:
        changed = False
        for premises, conclusion in RULES:
            if conclusion in facts:
                continue
            satisfied = True
            for name, negated in premises:
                present = name in facts
                if negated and present:
                    satisfied = False
                    break
                if not negated and not present:
                    satisfied = False
                    break
            if satisfied:
                facts.add(conclusion)
                specificity[conclusion] = max(specificity.get(conclusion, 0), len(premises))
                trace.append(f"Rule fired: {_rule_str(premises, conclusion)}  (new fact: {conclusion}(x))")
                changed = True

    derived = facts - set(known_symptoms)
    ranked = sorted(derived, key=lambda c: (-specificity.get(c, 0), c))

    if derived:
        ranking_str = ", ".join(f"{c}(x) [specificity {specificity[c]}]" for c in ranked)
        trace.append(f"Differential diagnosis (ranked by rule specificity): {ranking_str}")
    else:
        trace.append("No conditions could be derived from the given symptoms.")

    return derived, trace, ranked, specificity


def _prove_literal(name, negated, known_symptoms, depth, visited):
    indent = "  " * depth
    if negated:
        trace = [f"{indent}Goal: prove '¬{name}(x)' (negation as failure)"]
        if name in known_symptoms:
            trace.append(f"{indent}  '{name}(x)' IS a known symptom -> ¬{name}(x) is FALSE")
            return False, trace
        trace.append(f"{indent}  '{name}(x)' not present among known symptoms (closed-world) -> ¬{name}(x) is TRUE")
        return True, trace
    return _prove(name, known_symptoms, depth, visited)


def _prove(goal, known_symptoms, depth, visited):
    indent = "  " * depth
    trace = [f"{indent}Goal: prove '{goal}(x)'"]

    if goal in known_symptoms:
        trace.append(f"{indent}  '{goal}(x)' is a known symptom -> TRUE")
        return True, trace

    if goal in visited:
        trace.append(f"{indent}  Already checking '{goal}(x)' (avoiding cycle) -> FALSE")
        return False, trace
    visited = visited | {goal}

    matching_rules = [r for r in RULES if r[1] == goal]
    if not matching_rules:
        trace.append(f"{indent}  No rule concludes '{goal}(x)' and it is not a known symptom -> FALSE")
        return False, trace

    for premises, _ in matching_rules:
        trace.append(f"{indent}  Trying rule: {_rule_str(premises, goal)}")
        all_true = True
        for name, negated in premises:
            sub_result, sub_trace = _prove_literal(name, negated, known_symptoms, depth + 2, visited)
            trace.extend(sub_trace)
            if not sub_result:
                all_true = False
                break
        if all_true:
            trace.append(f"{indent}  All premises satisfied -> '{goal}(x)' is TRUE")
            return True, trace

    trace.append(f"{indent}  No rule fully satisfied -> '{goal}(x)' is FALSE")
    return False, trace


def backward_chaining(goal, known_symptoms):
    """Recursively proves `goal` from known_symptoms + rules.

    Returns (result: bool, trace_lines: list[str]).
    """
    return _prove(goal, known_symptoms, 0, set())
