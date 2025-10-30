from regex import Char, Union, Star
from pprint import pprint

r = Star(Union(Char('a'), Char('b')))
print("=== AFND (to_afnd) ===")
af = r.to_afnd()
pprint({"states": af.states, "initial": af.initial_state, "finals": af.final_states, "alphabet": af.alphabet})
print("transitions:")
for s,t in af.transitions.items():
    print(" ", s, "->", {str(k): v for k,v in t.items()})

print("\n=== AFD (determinize) ===")
afd = af.determinize()
pprint({"states": afd.states, "initial": afd.initial_state, "finals": afd.final_states, "alphabet": afd.alphabet})
print("transitions:")
for s,t in afd.transitions.items():
    print(" ", s, "->", t)

print("\n=== AFD minimized (minimize) ===")
minafd = afd.minimize()
print("size:", minafd.size())
pprint({"states": minafd.states, "initial": minafd.initial_state, "finals": minafd.final_states})
print("transitions:")
for s,t in minafd.transitions.items():
    print(" ", s, "->", t)
