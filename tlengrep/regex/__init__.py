from abc import ABC, abstractmethod

from automata import AFND
from automata.afnd import SpecialSymbol


__all__ = [
    "RegEx",
    "Empty",
    "Lambda",
    "Char",
    "Union",
    "Concat",
    "Star",
    "Plus"
]


class RegEx(ABC):
    """Clase abstracta para representar expresiones regulares."""

    @abstractmethod
    def naive_match(self, word: str) -> bool:
        """
        Indica si la expresión regular acepta la cadena dada.
        Implementación recursiva, poco eficiente.
        """
        pass

    def match(self, word: str) -> bool:
        """Indica si la expresión regular acepta la cadena dada."""
        afnd = self.to_afnd()
        afd = afnd.determinize()
        return afd.acepta(word)
    # faltaria hacer el metodo acepta

    @abstractmethod
    def to_afnd(self) -> AFND:
        """Convierte la expresión regular a un AFND."""
        pass

    @abstractmethod
    def _atomic(self) -> bool:
        """
        (Interno) Indica si la expresión regular es atómica. Útil para
        implementar la función __str__.
        """
        pass


class Empty(RegEx):
    """Expresión regular que denota el lenguaje vacío (∅)."""

    def naive_match(self, word: str):
        return False

    def to_afnd(self) -> AFND:
        afnd = AFND()
        s0 = "q0"
        s1 = "q1"
        afnd.add_state(s0)
        afnd.add_state(s1,True) 
        # no se si es (s1, Final = True) o si es (s1, True)
        afnd.mark_initial_state(s0)
        return afnd

    def _atomic(self):
        return True

    def __str__(self):
        return "∅"


class Lambda(RegEx):
    """Expresión regular que denota el lenguaje de la cadena vacía (Λ)."""

    def naive_match(self, word: str):
        return word == ""

    def to_afnd(self) -> AFND:
        afnd = AFND()
        s0 = "q0"
        afnd.add_state(s0,True)
        afnd.mark_initial_state(s0)
        return afnd

    def _atomic(self):
        return True

    def __str__(self):
        return "λ"


class Char(RegEx):
    """Expresión regular que denota el lenguaje de un determinado carácter."""

    def __init__(self, char: str):
        assert len(char) == 1
        self.char = char

    def naive_match(self, word: str):
        return word == self.char

    def to_afnd(self) -> AFND:
        afnd = AFND()
        s0 = "q0"
        s1 = "q1"
        afnd.add_state(s0)
        afnd.add_state(s1,True)
        afnd.mark_initial_state(s0)
        afnd.add_transition(s0, s1, self.char)
        return afnd

    def _atomic(self):
        return True

    def __str__(self):
        return self.char


class Concat(RegEx):
    """Expresión regular que denota la concatenación de dos expresiones regulares."""

    def __init__(self, exp1: RegEx, exp2: RegEx):
        self.exp1 = exp1
        self.exp2 = exp2

    def naive_match(self, word: str):
        for i in range(len(word) + 1):
            if self.exp1.naive_match(word[:i]) and self.exp2.naive_match(word[i:]):
                return True
        return False

    def to_afnd(self) -> AFND:
        afnd1 = self.exp1.to_afnd()
        afnd2 = self.exp2.to_afnd()

        #Le agregamos un sufijo a los estados de la segunda parte de la expresion para hacer que no choquen con los del primero
        sufijo = "_2"
        renombrados = {}
        for s in list(afnd2.states):
            new_name = f"{s}{sufijo}"
            while new_name in afnd1.states or new_name in renombrados.values():
                new_name += "_"
            renombrados[s] = new_name

        #Aca agregamos los nuevos nombres a los estados de la segunda parte
        for old, new in renombrados.items():
            if old != new:
                afnd2._rename_state(old, new)

        #Hacemos una copia de los estados finales de afnd1
        originales_finales = afnd1.final_states.copy()

        # Ahora unimos afnd2 en afnd1 
        for s in afnd2.states:
            afnd1.add_state(s, final=(s in afnd2.final_states))

        # Copiamos las transiciones y alfabeto
        for s, trans in afnd2.transitions.items():
            afnd1.transitions[s] = afnd1.transitions.get(s, {})
            for c, dest in trans.items():
                afnd1.transitions[s][c] = set(dest) if isinstance(dest, set) else dest

        

        # Conectamos solo los finales originales de afnd1 con el inicial renombrado de afnd2 y sacamos los finales de afnd1
        for state in originales_finales:
            afnd1.add_transition(state, afnd2.initial_state, SpecialSymbol.Lambda)
            if state in afnd1.final_states:
                afnd1.final_states.remove(state)


        afnd1.alphabet |= afnd2.alphabet
        afnd1.final_states = set(afnd2.final_states)

        afnd1.normalize_states()
        return afnd1

    def _atomic(self):
        return False

    def __str__(self):
        return f"{f'({self.exp1})' if not self.exp1._atomic() else self.exp1}" \
            f"{f'({self.exp2})' if not self.exp2._atomic() else self.exp2}"


class Union(RegEx):
    """Expresión regular que denota la unión de dos expresiones regulares."""

    def __init__(self, exp1: RegEx, exp2: RegEx):
        self.exp1 = exp1
        self.exp2 = exp2

    def naive_match(self, word: str):
        return self.exp1.naive_match(word) or self.exp2.naive_match(word)

    def to_afnd(self) -> AFND:
        afnd1 = self.exp1.to_afnd()
        afnd2 = self.exp2.to_afnd()

        
        # Normalizamos ambos autómatas antes de combinarlos
        afnd1.normalize_states()
    
        afnd = AFND()

        # Nuevo estado inicial
        s0 = "q0"
        s1 = "q1"
        afnd.add_state(s0)
        afnd.add_state(s1,True)
        afnd.mark_initial_state(s0)

        afnd.add_transition(s0, afnd1.initial_state, SpecialSymbol.Lambda)
        afnd.add_transition(s0, afnd2.initial_state, SpecialSymbol.Lambda)

        finales1 = afnd1.final_states
        finales2 = afnd2.final_states

        for f in finales1 | finales2:
            afnd.add_transition(f, s1, SpecialSymbol.Lambda)

        #  Agregamos los estados
        for s in afnd1.states | afnd2.states:
            if s not in afnd.states:
                afnd.add_state(s, final=(s in afnd1.final_states or s in afnd2.final_states))

        #  Copiamos las transiciones del afnd1
        for s, trans in afnd1.transitions.items():
            afnd.transitions[s] = afnd.transitions.get(s, {})
            afnd.transitions[s].update(trans)

        #  Copiamos las transiciones del afnd2
        for s, trans in afnd2.transitions.items():
            afnd.transitions[s] = afnd.transitions.get(s, {})
            afnd.transitions[s].update(trans)

        #  Combinamos alfabetos
        afnd.alphabet |= afnd1.alphabet | afnd2.alphabet


        # Normalizamos el autómata final
        return afnd
    
    def _atomic(self):
        return False

    def __str__(self):
        return f"{f'({self.exp1})' if not self.exp1._atomic() else self.exp1}" \
            f"|{f'({self.exp2})' if not self.exp2._atomic() else self.exp2}"


class Star(RegEx):
    """Expresión regular que denota la clausura de Kleene de otra expresión regular."""

    def __init__(self, exp: RegEx):
        self.exp = exp

    def naive_match(self, word: str):
        if word == "" or self.exp.naive_match(word):
            return True
        for i in range(1, len(word) + 1):
            if self.exp.naive_match(word[:i]) and self.naive_match(word[i:]):
                return True
        return False

    def to_afnd(self) -> AFND:
        af_sub = self.exp.to_afnd()
        af_sub.normalize_states()

        af = AFND()
        s0 = "q0"
        s_final = "qf"
        af.add_state(s0)
        af.add_state(s_final,True)
        af.mark_initial_state(s0)

        # Copiamos estados y transiciones del sub-AFND
        for s in af_sub.states:
            af.add_state(s, final=(s in af_sub.final_states))

        af.transitions.update(af_sub.transitions)
        af.alphabet |= af_sub.alphabet

        # Conectamos con λ
        af.add_transition(s0, s_final, SpecialSymbol.Lambda)
        af.add_transition(s0, af_sub.initial_state, SpecialSymbol.Lambda)

        for f in af_sub.final_states:
            af.add_transition(f, s_final, SpecialSymbol.Lambda)
            af.add_transition(f, af_sub.initial_state, SpecialSymbol.Lambda)
        

        return af

    def _atomic(self):
        return False

    def __str__(self):
        return f"({self.exp})*" if not self.exp._atomic() else f"{self.exp}*"


class Plus(RegEx):
    """Expresión regular que denota la clausura positiva de otra expresión regular."""

    def __init__(self, exp: RegEx):
        self.exp = exp

    def naive_match(self, word: str):
        if self.exp.naive_match(word):
            return True
        for i in range(1, len(word) + 1):
            if self.exp.naive_match(word[:i]) and self.naive_match(word[i:]):
                return True
        return False

    def to_afnd(self) -> AFND:
           # E+ = E E*
        return Concat(self.exp, Star(self.exp)).to_afnd()

    def _atomic(self) -> bool:
        return False

    def __str__(self):
        return f"({self.exp})+" if not self.exp._atomic() else f"{self.exp}+"
