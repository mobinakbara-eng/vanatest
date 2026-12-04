import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__))
WORKD = os.path.abspath(sys.argv[1]); sys.argv = sys.argv[:2] + ["x"]
_s = open(os.path.join(HERE, "vana_s4.py")).read()
exec(compile(_s[:_s.rindex('if __name__ == "__main__":')], "vana_s4.py", "exec"))
out = dict(total=TOTAL, pieces=[dict(o=p["o"], d=dur(p), r=p["r"]) for p in PIECES],
           phrases=[[dict(w=disp(tok), raw=tok, t=t, key=is_key(tok)) for tok, t in ph] for ph in PHRASES],
           fs=[dict(a=a, b=b) for a, b in FS])
json.dump(out, open(os.path.join(WORKD, "v10_words.json"), "w"), ensure_ascii=False, indent=1)
print(len(out["phrases"]), "phrases", round(TOTAL, 2))
for ph in out["phrases"]: print(round(ph[0]["t"], 2), " ".join(("*" + w["w"] + "*") if w["key"] else w["w"] for w in ph))
