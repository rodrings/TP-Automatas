import re
from os.path import dirname, basename, join
import glob
import importlib
import pytest

from regex import Lambda, Char, Star, Union

#Creamos los tests y los corremos para todos los regex dados por la catedra.

case_names = [
    basename(filename)[:-3]
    for filename in
    glob.glob(join(dirname(__file__), "../regexes/*.py"))
]
case_names.sort()
cases = []
for case_name in case_names:
    regex_module = importlib.import_module(f"tests.regexes.{case_name}")
    cases.append({
        "name": case_name,
        "regex": regex_module.__regex__,
        "should_match": regex_module.__should_match__,
        "min_afnd_size": regex_module.__min_afd_size__,
    })


@pytest.mark.parametrize("case", cases, ids=lambda case: f"{case['name']}:{case['regex']}")
def test_union_star(case, strings):
    """Para cada regex R pruebo su unión con `a*`.

    Verificamos si:
    - La unión acepta cadenas que debería aceptar R o `a*`.
    - El tamaño mínimo del AFD de la unión no supera la suma de los mínimos.
    """
    regex = case["regex"]
    should_match = case["should_match"]

    other = Star(Char('a'))
    union_expr = Union(regex, other)

    for s in strings:
        if isinstance(should_match, str):
            exp = re.fullmatch(should_match, s) is not None
        else:
            exp = should_match(s)

        exp = exp or other.match(s)
        assert union_expr.match(s) == exp, (
            f"Para {case['name']} la unión con a* falla en '{s}': esperado {exp}"
        )

    min_union = union_expr.to_afnd().determinize().minimize().size()
    min_r = case["min_afnd_size"]
    min_other = other.to_afnd().determinize().minimize().size()
    tol = 2
    assert min_union <= (min_r + min_other + tol), (
        f"Union({case['name']}, a*) tiene tamaño mínimo {min_union}, "
        f"mayor que minR+minOther+{tol} = {min_r + min_other + tol}"
    )


@pytest.mark.parametrize("case", cases, ids=lambda case: f"{case['name']}:{case['regex']}")
def test_union_regexs(case, strings):
    """Para cada R pruebo la unión
    con `a*` usando las cadenas provistas por la fixture `strings`.d
    """
    regex = case["regex"]
    should_match = case["should_match"]

    other = Star(Char('a'))
    union_expr = Union(regex, other)

    for s in strings:
        if isinstance(should_match, str):
            exp = re.fullmatch(should_match, s) is not None
        else:
            exp = should_match(s)

        exp = exp or other.match(s)
        assert union_expr.match(s) == exp, (
            f"Para {case['name']} la unión con a* falla en '{s}': esperado {exp}"
        )
