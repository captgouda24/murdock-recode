"""Variable-by-variable agreement between the Ethnographic Atlas (EA) and the
Standard Cross-Cultural Sample (SCCS) for the 186 SCCS societies.

Inputs: D-PLACE CLDF copies in data/dplace/ea and data/dplace/sccs.
Crosswalk: both society tables carry D-PLACE's `xd_id`; all 186 SCCS societies match one EA society.

Two kinds of pair:
  * derived     - SCCS variables 201-292 are the EA codes copied into the SCCS ("[Note, identical to EAxxx]").
                  Agreement should be ~100%; anything less shows re-pinpointing or later corrections.
  * independent - SCCS variables coded separately for the SCCS from pinpointed sources
                  (Murdock & Morrow 1970, Murdock & Wilson 1972, Tuden & Marshall 1972, Murdock & Provost
                  1973a,b, Murdock 1970 kin terms, Broude & Greene 1976, Frayser 1985, Paige & Paige 1981,
                  White 1989). Categories differ, so both sides are mapped onto a common, coarser scale
                  (the HARMONISE table below). Several of these were coded by Murdock himself or his
                  collaborators, so they are a test of coding consistency more than an outside check.

Outputs:
  data/processed/ea_sccs_agreement.csv   one row per pair
  data/processed/ea_sccs_confusion/      one CSV per independent pair (and per imperfect derived pair)
"""
import csv, os, re, collections, math

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EA = os.path.join(ROOT, "data/dplace/ea")
SC = os.path.join(ROOT, "data/dplace/sccs")
OUT = os.path.join(ROOT, "data/processed")
CONF = os.path.join(OUT, "ea_sccs_confusion")


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def load(d):
    vars_ = {r["ID"]: r for r in read(os.path.join(d, "variables.csv"))}
    socs = {r["ID"]: r for r in read(os.path.join(d, "societies.csv"))}
    vals = collections.defaultdict(list)  # (soc, var) -> [(code suffix, label)]
    for r in read(os.path.join(d, "data.csv")):
        cid = r["Code_ID"] or ""
        suf = cid.split("-", 1)[1] if "-" in cid else ""
        vals[(r["Soc_ID"], r["Var_ID"])].append((suf, r["Value"].strip(), r["year"], r["sub_case"]))
    return vars_, socs, vals


ea_vars, ea_socs, ea_vals = load(EA)
sc_vars, sc_socs, sc_vals = load(SC)
xd2ea = {}
for s in ea_socs.values():
    xd2ea.setdefault(s["xd_id"], []).append(s["ID"])
cross = {}
for s in sc_socs.values():
    m = xd2ea.get(s["xd_id"], [])
    if len(m) == 1:
        cross[s["ID"]] = m[0]
N_MATCHED = len(cross)


def first(vals, key):
    """The society's value for a variable; NA/missing -> None. Multiple rows (sub-cases): take the first."""
    v = vals.get(key)
    if not v:
        return None, 0
    suf, lab, _, _ = v[0]
    if suf in ("", "NA") or lab in ("", "NA", "Missing data"):
        return None, len(v)
    return (suf, lab), len(v)


# ---------- harmonisation: functions from (code suffix, label) to a common category (or None = drop) ----------
def by_code(mapping):
    return lambda c: mapping.get(c[0])


def by_label(mapping):
    return lambda c: mapping.get(c[1])


def ea_pct3(c):  # EA001-005 decile codes 0-9 (0-5%, 6-15%, ...): low <=15, mid 16-55, high >=56
    k = int(c[0])
    return 0 if k <= 1 else (1 if k <= 5 else 2)


def sc_food(c):  # Murdock & Morrow food-source codes, by label
    l = c[1].lower()
    if "> 50" in l or "primarily" in l:
        return 2
    if "< 50" in l:
        return 1
    if "none" in l or "not food" in l or "< 10" in l or "non-food" in l:
        return 0
    return None


def sc_food11(c):  # SCCS11 labels carry a letter prefix and are offset from their descriptions; use code order
    return {"1": 0, "2": 0, "3": 0, "4": 1, "5": 1, "6": 2}.get(c[0], sc_food(c))


SEX5 = {"1": 1, "2": 2, "3": 3, "4": 3, "5": 4, "6": 5, "7": 3}  # EA044-054; 8 unspecified, 9 absent -> drop
SC_SEX5 = {"Males Exclusively": 1, "Males Predominantly": 2, "Equally": 3,
           "Females Predominantly": 4, "Females Exclusively": 5}


def sc_sex(c):
    return SC_SEX5.get(c[1])


# (ea var, sccs var, ordinal?, ea harmoniser, sccs harmoniser, common scale description, source of SCCS code)
HARMONISE = [
    ("EA001", "SCCS11", True, ea_pct3, sc_food11, "dependence: low (<=15%/<10%) | mid | high (>50%)", "Murdock & Morrow 1970"),
    ("EA002", "SCCS9", True, ea_pct3, sc_food, "dependence: low | mid | high", "Murdock & Morrow 1970"),
    ("EA003", "SCCS7", True, ea_pct3, sc_food, "dependence: low | mid | high", "Murdock & Morrow 1970"),
    ("EA004", "SCCS5", True, ea_pct3, sc_food, "dependence: low | mid | high", "Murdock & Morrow 1970"),
    ("EA005", "SCCS3", True, ea_pct3, sc_food, "dependence: low | mid | high", "Murdock & Morrow 1970"),
    ("EA028", "SCCS151", True, by_code({"1": 0, "2": 1, "3": 2, "4": 2, "5": 3, "6": 3}),
     by_code({"1": 0, "2": 1, "3": 1, "4": 2, "5": 3}), "agriculture: none | minor | primary extensive | intensive",
     "Murdock & Provost 1973 (scale 3)"),
    ("EA029", "SCCS4", False, by_code({"2": "nonfood", "3": "tree/veg", "4": "tree/veg", "5": "roots", "6": "cereals"}),
     by_label({"Non-Food": "nonfood", "Tree or Vine": "tree/veg", "Roots": "roots", "Cereals": "cereals"}),
     "principal crop", "Murdock & Morrow 1970"),
    ("EA030", "SCCS150", True, by_code({"1": 1, "2": 2, "3": 3, "4": 4, "5": 5, "6": 5, "7": 5, "8": 5}),
     by_code({"1": 1, "2": 2, "3": 3, "4": 4, "5": 5}), "fixity: nomadic..sedentary (5)", "Murdock & Provost 1973 (scale 2)"),
    ("EA030", "SCCS61", True, by_code({"1": 1, "2": 2, "3": 3, "4": 4, "5": 5, "6": 5, "7": 5, "8": 5}),
     by_code({"1": 1, "2": 2, "3": 3, "4": 3, "5": 4, "6": 5}), "fixity: nomadic..sedentary (5)", "Murdock & Wilson 1972"),
    ("EA031", "SCCS63", True, by_code({str(i): i for i in range(1, 9)}),
     by_code({str(i): i for i in range(1, 9)}), "mean community size, same 8 bins", "Murdock & Wilson 1972"),
    ("EA033", "SCCS157", True, by_code({"1": 0, "2": 1, "3": 2, "4": 3, "5": 3}),
     by_code({"1": 0, "2": 0, "3": 1, "4": 2, "5": 3}), "levels above community: 0 | 1 | 2 | 3+",
     "Murdock & Provost 1973 (scale 9)"),
    ("EA033", "SCCS83", True, by_code({"1": 0, "2": 1, "3": 2, "4": 3, "5": 3}),
     by_code({"1": 0, "2": 1, "3": 2, "4": 3}), "levels of sovereignty: 0 | 1 | 2 | 3+", "Tuden & Marshall 1972"),
    ("EA066", "SCCS158", True, by_code({"1": 0, "2": 0, "3": 1, "4": 1, "5": 2}),
     by_code({"1": 0, "2": 0, "3": 1, "4": 1, "5": 2}), "stratification: none/wealth/slaves only | two classes | complex",
     "Murdock & Provost 1973 (scale 10)"),
    ("EA043", "SCCS70", False, by_code({"1": "patri", "2": "double", "3": "matri", "5": "ambi", "6": "bilateral"}),
     by_code({"1": "matri", "2": "double", "3": "patri", "4": "ambi", "5": "bilateral"}),
     "descent (EA quasi-lineages, mixed dropped)", "Murdock & Wilson 1972"),
    ("EA012", "SCCS69", False,
     by_code({"1": "avunc", "3": "avunc", "4": "avunc", "2": "ambi", "5": "matri/uxori", "9": "matri/uxori",
              "6": "neo", "8": "patri/viri", "10": "patri/viri"}),
     by_code({"1": "matri/uxori", "2": "avunc", "3": "patri/viri", "4": "ambi", "5": "neo"}),
     "marital residence (EA 'separate' dropped)", "Murdock & Wilson 1972"),
    ("EA009", "SCCS79", True, by_code({"7": 0, "1": 1, "2": 2, "3": 3, "4": 3, "5": 3, "6": 3}),
     by_code({"1": 0, "2": 1, "3": 2, "4": 3}), "polyandry | monogamy | limited polygyny | general polygyny",
     "Murdock & Wilson 1972"),
    ("EA008", "SCCS68", True, by_code({"1": 0, "2": 0, "3": 0, "4": 0, "5": 0, "6": 1, "7": 1, "8": 2}),
     by_code({"1": 0, "2": 0, "3": 0, "4": 0, "5": 1, "6": 1, "7": 1, "8": 1, "9": 1, "10": 2, "11": 2, "12": 2}),
     "family: nuclear | stem/small extended | large extended", "Murdock & Wilson 1972"),
    ("EA040", "SCCS6", False, by_code({"1": "none/small", "2": "pigs", "3": "sheep/goats", "4": "equine", "5": "deer",
                                       "6": "camelids", "7": "bovine"}),
     by_code({"1": "none/small", "2": "pigs", "3": "sheep/goats", "4": "equine", "5": "deer", "6": "camelids",
              "7": "bovine"}), "predominant domestic animal", "Murdock & Morrow 1970"),
    ("EA072", "SCCS77", False, by_code({"1": "patri", "2": "matri", "3": "appointed", "4": "seniority",
                                        "6": "election", "7": "consensus", "9": "no office"}),
     by_code({"1": "no office", "2": "appointed", "3": "seniority", "5": "consensus", "6": "election",
              "7": "patri", "8": "matri"}), "local headman succession (EA 'influence', SCCS divination dropped)",
     "Murdock & Wilson 1972"),
    ("EA027", "SCCS643", False, by_code({"1": "Crow", "2": "Descriptive", "3": "Eskimo", "4": "Hawaiian",
                                         "5": "Iroquois", "6": "Omaha", "7": "Sudanese"}),
     by_code({"1": "Hawaiian", "2": "Iroquois", "3": "Eskimo", "4": "Omaha", "5": "Crow", "6": "Descriptive",
              "7": "Sudanese"}), "cousin terminology", "Murdock 1970 (kin term patterns)"),
    ("EA078", "SCCS165", True, by_code({"2": 2, "3": 1, "4": 1, "5": 0, "6": 0}),
     by_code({"1": 0, "2": 0, "3": 1, "4": 1, "5": 2, "6": 2}), "premarital sex, girls: permissive | conditional | strict",
     "Broude & Greene 1976"),
    ("EA078", "SCCS961", True, by_code({"2": 2, "3": 1, "4": 1, "5": 0, "6": 0}),
     by_code({"1": 0, "2": 0, "3": 1, "5": 1, "6": 2, "7": 2}), "premarital sex: permissive | conditional | strict",
     "Frayser 1985"),
    ("EA037", "SCCS562", False, by_code({"1": "absent", **{str(i): "present" for i in range(2, 11)}}),
     by_code({"1": "absent", "2": "present"}), "male genital operation (SCCS lumps super/subincision with absent)",
     "Paige & Paige 1981"),
    ("EA006", "SCCS1195", False, by_code({"7": "dowry", "6": "none", "3": "gift/token", "4": "gift/token",
                                          "1": "brideprice/service", "2": "brideprice/service", "5": "exchange"}),
     by_code({"0": "dowry", "1": "none", "2": "gift/token", "3": "brideprice/service", "4": "exchange"}),
     "marriage payment (White's code is probably recoded from the EA)", "White 1989 (likely EA-based)"),
]
SEXPAIRS = [("EA044", "SCCS140", "metal working"), ("EA045", "SCCS128", "weaving"), ("EA046", "SCCS134", "leather"),
            ("EA047", "SCCS136", "pottery"), ("EA048", "SCCS147", "boat building"), ("EA049", "SCCS148", "house building"),
            ("EA050", "SCCS99", "gathering (vegetal)"), ("EA051", "SCCS106", "hunting (large land fauna)"),
            ("EA052", "SCCS104", "fishing"), ("EA053", "SCCS114", "animal husbandry (large animals)"),
            ("EA054", "SCCS111", "agriculture (crop tending)")]
for e, s, what in SEXPAIRS:
    HARMONISE.append((e, s, True, by_code(SEX5), sc_sex, f"sex division of labour, {what}: males only..females only (5)",
                      "Murdock & Provost 1973"))
POSSIBLY_DERIVED = {"SCCS1195"}


# ---------- statistics ----------
def kappa(pairs, cats, weighted):
    n = len(pairs)
    if n == 0:
        return None
    idx = {c: i for i, c in enumerate(cats)}
    k = len(cats)
    if k < 2:
        return None
    obs = [[0] * k for _ in range(k)]
    for a, b in pairs:
        obs[idx[a]][idx[b]] += 1
    ra = [sum(r) for r in obs]
    cb = [sum(obs[i][j] for i in range(k)) for j in range(k)]

    def w(i, j):
        return abs(i - j) / (k - 1) if weighted else (0 if i == j else 1)
    do = sum(w(i, j) * obs[i][j] for i in range(k) for j in range(k)) / n
    de = sum(w(i, j) * ra[i] * cb[j] for i in range(k) for j in range(k)) / n / n
    return None if de == 0 else 1 - do / de


def collect(ev, sv, fe, fs):
    out, multi = [], 0
    for sc_soc, ea_soc in cross.items():
        a, na = first(ea_vals, (ea_soc, ev))
        b, nb = first(sc_vals, (sc_soc, sv))
        multi += (na > 1) or (nb > 1)
        if a is None or b is None:
            continue
        ha, hb = fe(a), fs(b)
        if ha is None or hb is None:
            continue
        out.append((ha, hb, sc_soc))
    return out, multi


def confusion(pairs, cats, path):
    c = collections.Counter((a, b) for a, b, _ in pairs)
    with open(path, "w", newline="") as f:
        w = csv.writer(f)
        w.writerow(["EA \\ SCCS"] + [str(x) for x in cats])
        for a in cats:
            w.writerow([str(a)] + [c[(a, b)] for b in cats])


def main():
    os.makedirs(CONF, exist_ok=True)
    rows = []
    # derived pairs
    for sv, v in sc_vars.items():
        m = re.search(r"identical to (EA\d+)", v["Name"])
        if not m:
            continue
        ev = m.group(1)
        ordinal = ea_vars[ev]["type"] == "Ordinal"
        conv = (lambda c: int(c[0])) if ordinal else (lambda c: c[0])
        pairs, multi = collect(ev, sv, conv, conv)
        cats = sorted({a for a, _, _ in pairs} | {b for _, b, _ in pairs}, key=lambda x: (str(type(x)), x if ordinal else int(x) if x.isdigit() else x))
        agree = sum(a == b for a, b, _ in pairs) / len(pairs) if pairs else None
        rows.append(dict(ea_var=ev, ea_name=ea_vars[ev]["Name"], sccs_var=sv,
                         sccs_name=re.sub(r"\s*\[Note.*", "", v["Name"]), kind="derived (copied from EA)",
                         sccs_source="EA codes as published for the SCCS", common_scale="identical codes",
                         ordinal=int(ordinal), n_both=len(pairs), n_categories=len(cats),
                         agreement=agree, kappa=kappa([(a, b) for a, b, _ in pairs], cats, False),
                         weighted_kappa=kappa([(a, b) for a, b, _ in pairs], cats, True) if ordinal else None,
                         societies_with_subcases=multi,
                         disagreeing_societies=";".join(sc_socs[s]["Name"] for a, b, s in pairs if a != b)[:500]))
        if agree is not None and agree < 1:
            confusion(pairs, cats, os.path.join(CONF, f"{ev}_{sv}.csv"))
    # independent pairs
    for ev, sv, ordinal, fe, fs, scale, src in HARMONISE:
        pairs, multi = collect(ev, sv, fe, fs)
        cats = sorted({a for a, _, _ in pairs} | {b for _, b, _ in pairs}, key=str) if not ordinal else \
            sorted({a for a, _, _ in pairs} | {b for _, b, _ in pairs})
        agree = sum(a == b for a, b, _ in pairs) / len(pairs) if pairs else None
        rows.append(dict(ea_var=ev, ea_name=ea_vars[ev]["Name"], sccs_var=sv, sccs_name=sc_vars[sv]["Name"],
                         kind="possibly derived" if sv in POSSIBLY_DERIVED else "independent (coded separately)",
                         sccs_source=src, common_scale=scale, ordinal=int(ordinal), n_both=len(pairs),
                         n_categories=len(cats), agreement=agree,
                         kappa=kappa([(a, b) for a, b, _ in pairs], cats, False),
                         weighted_kappa=kappa([(a, b) for a, b, _ in pairs], cats, True) if ordinal else None,
                         societies_with_subcases=multi,
                         disagreeing_societies=";".join(sc_socs[s]["Name"] for a, b, s in pairs if a != b)[:500]))
        confusion(pairs, cats, os.path.join(CONF, f"{ev}_{sv}.csv"))
    fields = list(rows[0].keys())
    with open(os.path.join(OUT, "ea_sccs_agreement.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        for r in rows:
            w.writerow({k: (f"{v:.3f}" if isinstance(v, float) else v) for k, v in r.items()})
    print(f"SCCS societies matched to EA: {N_MATCHED}/186; pairs: {len(rows)}")


if __name__ == "__main__":
    main()
