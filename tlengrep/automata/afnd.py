from enum import Enum
from typing import Hashable, Union

from automata.af import AF
from automata.afd import AFD


__all__ = ["AFND"]


class SpecialSymbol(Enum):
    Lambda = "λ"


class AFND(AF):
    """Autómata finito no determinístico (con transiciones lambda)."""

    

    def add_transition(self, state1: Hashable, state2: Hashable, char: Union[str, SpecialSymbol]):
        """Agrega una transición al autómata."""
        if state1 not in self.states:
            raise ValueError(f"El estado {state1} no pertenece al autómata.")
        if state2 not in self.states:
            raise ValueError(f"El estado {state2} no pertenece al autómata.")
        if char not in self.transitions[state1]:
            self.transitions[state1][char] = set()
        self.transitions[state1][char].add(state2)
        if char is not SpecialSymbol.Lambda:
            self.alphabet.add(char)

    def clausura_lambda(self, states):

        """
        Devuelve el conjunto de estados alcanzables desde 'states' mediante transiciones lambda.
        Inicialmente, cada estado se considera alcanzable desde sí mismo (sin moverse).
        """
        conj = set(states)
        # usamos una pila para ir popeando los estdos, inicialemente con los estados dados y luego vamos acumulando a medida que econtramos nuevos conjuntos 
        stack = list(states)
        while stack:
            s = stack.pop()
            # busca todas las transiciones lambda desde el estado s
            for nxt in self.transitions.get(s, {}).get(SpecialSymbol.Lambda, set()):
                if nxt not in conj:
                    conj.add(nxt)
                    stack.append(nxt)
        return conj


    def determinize(self) -> AFD:
        """Determiniza el autómata."""
        afd = AFD()
        # clausura lambda del inicial del AFND
        clausura_ini = frozenset(self.clausura_lambda({self.initial_state}))
        afd.add_state(clausura_ini)
        afd.mark_initial_state(clausura_ini)

        # Si el conjunto inicial contiene algún estado final del AFND, también es final
        if any(s in self.final_states for s in clausura_ini):
            afd.final_states.add(clausura_ini)

        pendientes = [clausura_ini]
        afd.alphabet = set(self.alphabet)  # copiamos el alfabeto (sin λ)

        # Mientras haya conjuntos 
        while pendientes:
            actual = pendientes.pop()

            for simbolo in self.alphabet:
                # alcanzables por 'simbolo' desde cualquiera en 'actual'
                alcanzables = set()
                for estado in actual:
                    # unimos
                    alcanzables |= self.transitions.get(estado, {}).get(simbolo, set())

                # Clausura lambda de esos estados alcanzables
                nuevo_conjunto = frozenset(self.clausura_lambda(alcanzables))

                if not nuevo_conjunto:
                    continue  # no hay transición válida para ese símbolo

                # Si este conjunto no existe aún, lo agregamos al AFD
                if nuevo_conjunto not in afd.states:
                    afd.add_state(nuevo_conjunto)
                    # apliamos para procesar luego
                    pendientes.append(nuevo_conjunto)

                    # Si contiene algún estado final del AFND, también es final
                    if any(s in self.final_states for s in nuevo_conjunto):
                        afd.final_states.add(nuevo_conjunto)

                # Agregamos la transición al AFD
                afd.add_transition(actual, nuevo_conjunto, simbolo)

        afd.normalize_states()
        return afd
        

    def _rename_state_in_transitions(self, old_name: Hashable, new_name: Hashable):
        """Renombra un estado dentro de las transiciones del autómata."""
        self.transitions[new_name] = self.transitions[old_name]
        del self.transitions[old_name]
        for state in self.transitions:
            for char in self.transitions[state]:
                if old_name in self.transitions[state][char]:
                    self.transitions[state][char].remove(old_name)
                    self.transitions[state][char].add(new_name)

    def _get_extended_alphabet(self) -> list[str]:
        """Obtiene el alfabeto extendido del autómata (incluyendo símbolos especiales)."""
        return list(self.alphabet) + [SpecialSymbol.Lambda]

    def _transitions_to_str(self, state: Hashable) -> dict[Hashable, str]:
        """Devuelve las transiciones de un estado para cada símbolo como string."""
        transitions = {}
        for char in self._get_extended_alphabet():
            if char in self.transitions[state]:
                transitions[char] = ",".join(self.transitions[state][char])
            else:
                transitions[char] = "-"
        return transitions
