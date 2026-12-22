"""Generate handout results and diagnostic traces."""
from pathlib import Path
import argparse
import json
import sys
from unittest.mock import patch

from src import features, rules
from src.evaluator import compare
from src.predictor import default_profile, predict

ROOT = Path(__file__).resolve().parent
MODELS = ("M3", "M4 main", "M4 alt")


def read(name):
    return json.loads((ROOT / "data" / (name + ".json")).read_text(encoding="utf-8"))


def run(ex, model):
    if model == "M3":
        return predict(ex, "M3")
    return predict(ex, "M4", default_profile(ex, model.split()[-1]))


def status(predictions, key):
    return predictions.get(key, {}).get("status", "MISSING")


def previous(ex):
    """M4 without PRON-02 and SRC-01 (v3)."""
    with patch.object(rules, "DISABLED", rules.DISABLED | {"PRON-02", "SRC-01"}):
        return run(ex, "M4 main")


def v4(ex):
    """M4 with the person-only register check (v4)."""
    def broad_check(form, first_person):
        blocked = any(dp.get("person") == 1 and not dp.get("reflexive")
                      for dp in ex["nominals"].values())
        return not blocked, "v4 comparison"
    with patch.object(rules, "DISABLED", rules.DISABLED | {"SRC-01"}), patch.object(rules,"PRON_02",broad_check):
        return run(ex, "M4 main")


def register_probe(form, de_se):
    """C&P (84) and (85), embedded mình."""
    return dict(id="register_probe",language="vi",
                sentence=f"Lúc đó {form} nghĩ là mình sẽ thắng",
                tree=f"[IP Lúc đó [DP:i {form}] [VP [V nghĩ] [CP là [IP [DP:r mình] [VP sẽ [V thắng]]]]]]",
                nominals=dict(i=dict(form=form,person=1,number="sg",animate=True),
                              r=dict(form="mình",reflexive=True)),
                scenario=dict(de_se=dict(i=de_se)),context={},tests={})


def speaker_rows(records):
    return [
        ("Control", "CP2026_81", "sp", "(81)", "ACCEPTED"),
        ("7b", records["7b"], "j", "(11b)", "REJECTED"),
        ("7b", records["7b"], "sp", "(82a)", "REJECTED"),
        ("9b", records["9b"], "k", "(16b)", "REJECTED"),
        ("9b", records["9b"], "sp", "(16b) discussed at (82b)", "REJECTED"),
        ("4b", records["4b"], "j", "(83)", "ACCEPTED"),
        ("4b", records["4b"], "sp", "(83), pronoun only", "REJECTED")]


def audit(records, examples, ref, predictions):
    out = ["# Perspective and blocking in *ziji* and *mình*", "", "## Development data", ""]
    counts = {m: 0 for m in MODELS}
    rows = []
    for num, key in records.items():
        by_model = predictions[key]
        scored = {m: compare(by_model[m], ref[key])[0] for m in MODELS}
        for m in MODELS:
            counts[m] += sum(row[-1] == "match" for row in scored[m])
        for idx, mark in ref[key].items():
            label = examples[key]["nominals"][idx]["form"]
            cells = [num, key, idx, label, mark]
            cells.extend(status(by_model[m], idx) for m in MODELS)
            rows.append("| " + " | ".join(cells) + " |")
    out.append(f"{len(records)} examples, {len(rows)} labeled readings.")
    out.append("")
    for m in MODELS:
        out.append(f"* {m} matches {counts[m]}/{len(rows)}.")
    out += ["", "## Five contrasts from Table 4", "",
            "| Example | Reading i | M3 | M4 main | M4 alt |",
            "|---|---|---|---|---|"]
    for n in ("6a","7b","8b","9b","10a"):
        k = records[n]
        target = examples[k]["nominals"]["i"]["form"]
        cells = [n, target] + [status(predictions[k][m],"i") for m in MODELS]
        out.append("| " + " | ".join(cells) + " |")
    out += ["", "## All scored handout readings", "",
            "| Example | Record | Index | Candidate | Gold | M3 | M4 main | M4 alt |",
            "|---|---|---|---|---|---|---|---|"] + rows
    out += ["", "## Unlabeled candidates (M4 main)", "",
            "| Example | Candidate | Status |", "|---|---|---|"]
    for n, k in records.items():
        pred = predictions[k]["M4 main"]
        _, unscored = compare(pred, ref[k])
        for c in unscored:
            who = "sp (pronominal speaker)" if c == "sp" else examples[k]["nominals"][c]["form"]
            out.append(f"| {n} | {who} | {status(pred,c)} |")
    prior = {k: previous(e) for k,e in examples.items()}
    v4_results = {k: v4(e) for k,e in examples.items()}
    out += ["", "## Speaker reference", "",
            "Three indexed readings overlap with the handout. Four independent `sp` readings are scored separately.", "",
            "| Example | Candidate | C&P §4.5.1 | Expected | v3 | v4 | v4.1 |",
            "|---|---|---|---|---|---|---|"]
    hits = [0,0,0]
    for n,k,index,citation,expected in speaker_rows(records):
        old = status(prior[k],index)
        actual = status(predictions[k]["M4 main"], index)
        hits[0] += old == expected
        v4_status = status(v4_results[k],index)
        hits[1] += v4_status == expected
        hits[2] += actual == expected
        out.append(f"| {n} | {index} | {citation} | {expected} | {old} | {v4_status} | {actual} |")
    out += ["", f"Speaker checks (M4 main) | v3 {hits[0]}/7 | v4 {hits[1]}/7 | v4.1 {hits[2]}/7", "",
            "Example (9b) uses the future marker in C&P (16b), discussed under (82).", "",
            "### Register effects on `sp`", "",
            "| Item | Changed candidate | v3 | v4 and v4.1 | Bound tao reading in v4.1 |",
            "|---|---|---|---|---|"]
    for n,k in records.items():
        now = predictions[k]["M4 main"]
        if {ix:p["status"] for ix,p in now.items()} != {ix:p["status"] for ix,p in v4_results[k].items()}:
            raise ValueError("Unexpected v4 to v4.1 change in handout " + n)
        for ix in sorted(prior[k].keys() | now.keys()):
            a,b = status(prior[k],ix),status(now,ix)
            if a == b:
                continue
            bound = [j for j,dp in examples[k]["nominals"].items() if dp["form"]=="tao"]
            label = ", ".join(f"{j} {status(now,j)}" for j in bound)
            out.append(f"| {n} | {ix} | {a} | {b} | {label} |")
    out += ["", "## Register and de se (C&P (84), (85))", "",
            "The target is the embedded *mình* in the *nghĩ* variant.", "",
            "| Source | Matrix DP | de se | v4 sp | v4.1 sp | v4.1 bound i |",
            "|---|---|---|---|---|---|"]
    for src,form,ds in [("(84)","mình",False),("(85)","tao",False),("(85)","tao",True)]:
        ex = register_probe(form,ds)
        old = v4(ex)
        new = run(ex,"M4 main")
        out.append(f"| {src} | {form} | {ds} | {status(old,'sp')} | {status(new,'sp')} | {status(new,'i')} |")
    out += ["", "## Mandarin diagnostics (unscored in the handout)", "",
            "| H&L record | Target | Gold | v4 main | v4.1 main | v4.1 alt |", "|---|---|---|---|---|---|"]
    for k in examples:
        if k in records.values() or not k.startswith("HL2001_"):
            continue
        vals = [k,"i",ref[k]["i"],status(v4_results[k],"i")] + [status(predictions[k][m],"i") for m in MODELS[1:]]
        out.append("| " + " | ".join(vals) + " |")
    out.append("")
    return out


def contrasts(mapping, examples):
    from copy import deepcopy
    plain = examples[mapping["4b"]]
    marked = examples[mapping["10a"]]
    if plain["tree"] != marked["tree"] or plain["nominals"] != marked["nominals"]:
        raise ValueError("Context comparison requires identical trees and nominals")
    topic_only = deepcopy(plain)
    topic_only["context"]["topic"] = "i"
    text_only = deepcopy(marked)
    text_only["context"].pop("topic")
    orig = features.competitors

    def with_deixis(ex, t, a, r, domain, kinds):
        return orig(ex, t, a, r, domain, kinds | {"deictic"})

    def outcome(e):
        return status(run(e, "M4 main"), "i")

    gesture = examples[mapping["8b"]]
    base = outcome(gesture)
    with patch.object(features, "competitors", with_deixis):
        widened = outcome(gesture)
    return ["## Topic and deixis manipulations", "",
            "| Test | M4 main for i |", "|---|---|",
            f"| (4b), original | {outcome(plain)} |",
            f"| (4b), only topic = i added | {outcome(topic_only)} |",
            f"| (10a), preceding question retained but topic annotation removed | {outcome(text_only)} |",
            f"| (10a), original | {outcome(marked)} |",
            f"| (8b), original | {base} |",
            f"| (8b), add deictic competitors to the Vietnamese check | {widened} |", ""]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--trace", nargs="+", help="Handout numbers such as 7b or record IDs such as HL2001_79")
    args = parser.parse_args()
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    records = read("handout")
    data = read("inputs")
    all_examples = {e["id"]: e for e in data}
    probes = read("probes")
    selection = list(records.values()) + probes
    if len(records) != 19 or len(probes) != 8 or len(set(selection)) != 27:
        raise ValueError("Handout and probe IDs must be distinct")
    examples = {k: all_examples[k] for k in selection}
    if len(all_examples) != len(data) or len(set(records.values())) != len(records):
        raise ValueError("Duplicate ID")
    if not set(records.values()) <= set(examples):
        raise ValueError("Missing input record")
    predictions = {k: {m: run(e,m) for m in MODELS} for k,e in examples.items()}
    if args.trace:
        for n in args.trace:
            k = records.get(n, n)
            if k not in examples:
                parser.error(f"Unknown record {n}")
            print(f"\n{n}  {k}  {examples[k]['sentence']}")
            for m in MODELS:
                for idx,pred in predictions[k][m].items():
                    print(m, idx, pred["status"])
                    for rid, value, note in pred["trace"]:
                        print(f"    {rid}  {value}  {note}")
        return
    ref = read("gold")
    if set(ref) != set(all_examples) or sum(len(ref[k]) for k in records.values()) != 42:
        raise ValueError("Mismatched record IDs")
    lines = audit(records, examples, ref, predictions) + contrasts(records, examples)
    output = ROOT / "results"
    output.mkdir(exist_ok=True)
    (output / "replication.md").write_text("\n".join(lines),encoding="utf-8")
    (output / "predictions.json").write_text(json.dumps(predictions,indent=2,ensure_ascii=False)+"\n",encoding="utf-8")
    print("\n".join(lines[4:lines.index("## All scored handout readings")]).rstrip())
    print(next(x for x in lines if x.startswith("Speaker checks")))
    print("results/replication.md")


if __name__ == "__main__":
    main()
