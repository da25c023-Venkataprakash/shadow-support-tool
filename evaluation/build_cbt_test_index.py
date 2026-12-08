# Builds the CBT index from the current knowledge file into data/chroma_cbt_test (same texts as knowledge.py),
# so it can be tested while the bot keeps its own index open.
import sys; sys.path.insert(0, ".")
from knowledge import CBT, build
texts = [(t, tid) for tid, c in CBT.items()
         for t in [c["When to use"]] + [l[2:].strip() for l in c["Student phrasings"].splitlines() if l.startswith("- ")]]
print(build("data/chroma_cbt_test", texts), "texts from", len(CBT), "techniques")
