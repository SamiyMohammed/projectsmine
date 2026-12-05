import re

NEGATORS = {"not", "no", "never", "dont", "isnt", "wasnt", "didnt", "cant", "wont"}

def tag_negation(text):
    text = text.lower()
    text = re.sub(r"n't", " not", text)
    words = re.findall(r"[a-z']+", text)
    result = []
    negate = False
    for w in words:
        if w in {".", "!", "?", ","}:
            negate = False
            continue
        if negate:
            result.append("NOT_" + w)
        else:
            result.append(w)
        if w in NEGATORS:
            negate = True
    return " ".join(result)