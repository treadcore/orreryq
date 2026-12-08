#!/usr/bin/env python3
"""usspell.py REPORT.md [--fix] [--unknown] -- a report's words in US English, and the words a dictionary does not know.

Paul, 6 December 2026: "The output presented should be corrected, proper English with US spelling. Always." And on 7
December, for every report: "fixing grammar and spelling. Of all the lab reports." (docs/film-directive.md, "The words".)

--fix   changes the British spellings this file knows to their US forms (colour, centre, licence, grey, -ise verbs,
        travelled, spelt, learnt, whilst ...), case kept, in the prose only: never inside code, a code span, a link's
        address, a file name or the References (a cited title keeps its own spelling). It prints every change.
--unknown  lists the words macOS's own US dictionary (NSSpellChecker, en_US) does not know, with how often each comes,
        for a person or Claude to read: most are the project's own words (treadcore, crucible); the rest are typos.
Grammar is a reader's work, not this file's: it finds what a list can find.
"""
import collections
import json
import re
import subprocess
import sys

WORDS = {  # British: US. Each entry also covers -s, -ed, -ing, -er and capitalized forms where they exist.
    "colour": "color", "colours": "colors", "coloured": "colored", "colouring": "coloring", "colourful": "colorful", "colourless": "colorless",
    "behaviour": "behavior", "behaviours": "behaviors", "behavioural": "behavioral", "favour": "favor", "favours": "favors", "favoured": "favored",
    "favourite": "favorite", "favourites": "favorites", "favourable": "favorable", "honour": "honor", "honours": "honors", "honoured": "honored",
    "labour": "labor", "neighbour": "neighbor", "neighbours": "neighbors", "neighbouring": "neighboring", "armour": "armor", "armoured": "armored",
    "harbour": "harbor", "humour": "humor", "rumour": "rumor", "vapour": "vapor", "flavour": "flavor", "odour": "odor", "endeavour": "endeavor",
    "centre": "center", "centres": "centers", "centred": "centered", "centring": "centering", "metre": "meter", "metres": "meters",
    "kilometre": "kilometer", "kilometres": "kilometers", "centimetre": "centimeter", "millimetre": "millimeter", "millimetres": "millimeters",
    "litre": "liter", "litres": "liters", "fibre": "fiber", "fibres": "fibers", "theatre": "theater", "calibre": "caliber", "sabre": "saber",
    "licence": "license", "licences": "licenses", "licenced": "licensed", "defence": "defense", "defences": "defenses", "offence": "offense",
    "pretence": "pretense", "grey": "gray", "greys": "grays", "greyed": "grayed", "greying": "graying", "greyish": "grayish",
    "analyse": "analyze", "analysed": "analyzed", "analysing": "analyzing", "analyser": "analyzer", "paralyse": "paralyze", "catalyse": "catalyze",
    "catalogue": "catalog", "catalogues": "catalogs", "catalogued": "cataloged", "programme": "program", "programmes": "programs",
    "travelled": "traveled", "travelling": "traveling", "traveller": "traveler", "levelled": "leveled", "levelling": "leveling",
    "modelled": "modeled", "modelling": "modeling", "labelled": "labeled", "labelling": "labeling", "cancelled": "canceled",
    "cancelling": "canceling", "signalled": "signaled", "signalling": "signaling", "totalled": "totaled", "totalling": "totaling",
    "fuelled": "fueled", "fuelling": "fueling", "channelled": "channeled", "tunnelled": "tunneled", "marshalled": "marshaled",
    "marshalling": "marshaling", "counselled": "counseled", "dialled": "dialed", "dialling": "dialing", "fulfil": "fulfill", "fulfils": "fulfills",
    "enrol": "enroll", "instalment": "installment", "skilful": "skillful", "wilful": "willful", "spelt": "spelled", "learnt": "learned",
    "whilst": "while", "judgement": "judgment", "judgements": "judgments", "ageing": "aging", "aluminium": "aluminum", "tyre": "tire",
    "tyres": "tires", "sceptical": "skeptical", "artefact": "artifact", "artefacts": "artifacts", "mould": "mold", "storey": "story",
    "storeys": "stories", "draught": "draft", "manoeuvre": "maneuver", "manoeuvres": "maneuvers", "plough": "plow", "cheque": "check",
    "jewellery": "jewelry", "pyjamas": "pajamas", "moustache": "mustache", "cosy": "cozy", "gaol": "jail", "kerb": "curb",
    "focussed": "focused", "focussing": "focusing", "benefitted": "benefited", "benefitting": "benefiting",
    "emphasise": "emphasize", "emphasised": "emphasized", "emphasises": "emphasizes", "emphasising": "emphasizing",
    "hypothesise": "hypothesize", "hypothesised": "hypothesized",
}
ISE = ("organis", "recognis", "realis", "optimis", "minimis", "maximis", "prioritis", "summaris", "normalis", "initialis", "serialis",
       "deserialis", "synchronis", "visualis", "finalis", "criticis", "apologis", "authoris", "categoris", "characteris",
       "customis", "memoris", "utilis", "standardis", "specialis", "stabilis", "generalis", "symbolis", "randomis", "parallelis",
       "tokenis", "vectoris", "quantis", "materialis", "localis", "centralis", "capitalis", "penalis", "mobilis", "neutralis",
       "familiaris", "harmonis", "itemis", "jeopardis", "legitimis", "maximis", "modernis", "monetis", "patronis", "personalis",
       "polaris", "rationalis", "regularis", "revolutionis", "sanitis", "scrutinis", "sterilis", "subsidis", "theoris", "trivialis",
       "unrecognis", "reorganis", "resynchronis", "agonis", "baptis", "colonis", "commercialis", "digitis", "dramatis",
       "economis", "energis", "equalis", "fertilis", "formalis", "fossilis", "globalis", "hospitalis", "idealis", "immunis",
       "industrialis", "internalis", "italicis", "legalis", "liberalis", "marginalis", "mechanis", "metabolis", "minimis", "naturalis",
       "nationalis", "operationalis", "pasteuris", "plagiaris", "popularis", "pressuris", "privatis", "publicis", "radicalis",
       "recognis", "socialis", "specialis", "summaris", "terroris", "tantalis", "virtualis", "containeris", "templatis", "parametris",
       "discretis", "linearis", "binaris", "canonicalis", "categoris", "conceptualis", "contextualis", "decentralis", "desensitis",
       "factoris", "generalis", "homogenis", "incentivis", "initialis", "maximis", "memoris", "normalis", "operationalis", "optimis",
       "prioritis", "rasteris", "regularis", "reinitialis", "resynchronis", "sensitis", "serialis", "stabilis", "symbolis")
ISE_END = {"e": "e", "es": "es", "ed": "ed", "ing": "ing", "ation": "ation", "ations": "ations", "er": "er", "ers": "ers", "able": "able"}


def case_like(src, dst):
    if src.isupper():
        return dst.upper()
    if src[0].isupper():
        return dst[0].upper() + dst[1:]
    return dst


def us(word):
    low = word.lower()
    if low in WORDS:
        return case_like(word, WORDS[low])
    for stem in ISE:
        if low.startswith(stem) and low[len(stem):] in ISE_END:
            return case_like(word, stem[:-1] + "z" + low[len(stem):])
    return None


def prose_spans(text):
    """(start, end) of the stretches that are prose: not fenced code, not a code span, not a link's address, not a
    path, not the References, not a marker comment or an !html line."""
    out, pos = [], 0
    refs = re.search(r"^## References\s*$", text, re.M)
    end_all = refs.start() if refs else len(text)
    fence = re.compile(r"^```.*?^```[^\n]*$", re.S | re.M)
    blocks = [(m.start(), m.end()) for m in fence.finditer(text[:end_all])]
    # An indented listing is code too (8 December: calber-power-cut's `line::colour` became `line::color`): lines
    # of four spaces or a tab after a blank line, the first not an item of a list.
    blocks += [(m.start(1), m.end(1)) for m in re.finditer(r"\n\n((?:(?: {4}|\t)(?![ \t]*(?:[-*+]|\d+[.)])\s)[^\n]*\n?)+)", text[:end_all])]
    cuts = []
    for a, b in blocks:
        cuts.append((a, b))
    for m in re.finditer(r"`[^`\n]*`|\]\([^)]*\)|https?://\S+|<!--.*?-->|^!html\(.*?\)$|<[^>\n]+>|(?:[\w.-]+/)+[\w.-]+|\b[\w-]+\.(?:py|rs|cu|md|json|html|sh|tsv|toml|txt|mp4|png|svg|wav|vtt|log|jsonl|csv)\b",
                         text[:end_all], re.M):
        cuts.append((m.start(), m.end()))
    cuts.sort()
    for a, b in cuts:
        if a > pos:
            out.append((pos, a))
        pos = max(pos, b)
    if pos < end_all:
        out.append((pos, end_all))
    return out


def fix(text):
    changes = collections.Counter()
    pieces, last = [], 0
    for a, b in prose_spans(text):
        pieces.append(text[last:a])

        def rep(m):
            w = m.group(0)
            u = us(w)
            if u and u != w:
                changes["%s -> %s" % (w, u)] += 1
                return u
            return w
        pieces.append(re.sub(r"(?<![\w_./-])[A-Za-z]+(?![\w_/])", rep, text[a:b]))
        last = b
    pieces.append(text[last:])
    return "".join(pieces), changes


JXA = r"""
ObjC.import('AppKit');
function run(argv) {
  var sc = $.NSSpellChecker.sharedSpellChecker; sc.setLanguage('en_US');
  var words = JSON.parse(argv[0]), bad = [];
  for (var i = 0; i < words.length; i++) {
    var r = sc.checkSpellingOfStringStartingAt(words[i], 0);
    if (r.location != $.NSNotFound) bad.push(words[i]);
  }
  return JSON.stringify(bad);
}
"""


def unknown(text):
    counts = collections.Counter()
    for a, b in prose_spans(text):
        for m in re.finditer(r"(?<![\w_./-])[A-Za-z][a-z]+(?:'[a-z]+)?(?![\w_/])", text[a:b]):
            w = m.group(0)
            if len(w) > 2 and not re.search(r"[A-Z].*[A-Z]", w):
                counts[w] += 1
    words = sorted(counts)
    bad = []
    for k in range(0, len(words), 400):
        r = subprocess.run(["osascript", "-l", "JavaScript", "-e", JXA, json.dumps(words[k:k + 400])], capture_output=True, text=True)
        if r.returncode:
            raise SystemExit("usspell: the dictionary did not answer: %s" % r.stderr[-300:])
        bad += json.loads(r.stdout.strip() or "[]")
    return [(w, counts[w]) for w in bad]


def main(a):
    if not a:
        print(__doc__)
        sys.exit(2)
    for path in [x for x in a if not x.startswith("--")]:
        text = open(path).read()
        if "--fix" in a:
            new, ch = fix(text)
            if new != text:
                open(path, "w").write(new)
            print("%s: %d US spellings%s" % (path, sum(ch.values()), (": " + "; ".join("%s (%d)" % kv for kv in sorted(ch.items()))) if ch else ""))
            text = new
        if "--unknown" in a:
            bad = unknown(text)
            print("%s: %d words the US dictionary does not know: %s" % (path, len(bad), ", ".join("%s%s" % (w, " x%d" % n if n > 1 else "") for w, n in bad)))


if __name__ == "__main__":
    main(sys.argv[1:])
