from abc import ABC, abstractmethod
#from tabulate import tabulate
from typing import Hashable


__all__ = ["AF"]


class AF(ABC):
    """Clase abstracta que representa un autómata finito."""

    def __init__(self):
        self.states = set()
        self.initial_state = None
        self.final_states = set()
        self.transitions = {}
        self.alphabet = set()

    def size(self):
        """Devuelve la cantidad de estados del autómata."""
        return len(self.states)

    def add_state(self, state: Hashable, final: bool = False):
        """
        Agrega un estado al autómata.
        El estado puede ser cualquier cosa, siempre y cuando sea hashable
        (https://docs.python.org/3.11/glossary.html#term-hashable)
        """
        if state in self.states:
            raise ValueError(f"El estado {state} ya pertenece al autómata.")
        self.states.add(state)
        self.transitions[state] = {}
        if final:
            self.final_states.add(state)

    def mark_initial_state(self, state: Hashable):
        """Marca un estado del autómata como inicial."""
        if state not in self.states:
            raise ValueError(f"El estado {state} no pertenece al autómata.")
        self.initial_state = state

    def normalize_states(self):
        """
        Normaliza los nombres de los estados según la convención q0, q1, q2, ...

        Modifica el autómata (no crea una copia) y devuelve el autómata modificado.
        """
        # Reconstrucción rápida y determinista del autómata renombrando todos
        # los estados de una sola vez en lugar de hacer renombres in-place
        # repetidos. Esto es más eficiente para autómatas grandes.

        if not self.states:
            return self

        # Orden determinista: inicial (si existe) primero, luego el resto en
        # el orden de iteración (estable en sets a partir de Python 3.7+ no
        # garantizado, pero sirve para consistencia local). Si se desea orden
        # estable entre ejecuciones, cambiar por sorted(self.states).
        ordered = []
        if self.initial_state is not None:
            ordered.append(self.initial_state)
        for s in self.states:
            if s != self.initial_state:
                ordered.append(s)

        # Mapeo viejo -> nuevo: q0, q1, q2, ...
        mapping = {old: f"q{i}" for i, old in enumerate(ordered)}

        # Reconstruir estructuras usando el mapeo
        new_states = set(mapping.values())
        new_transitions = {}
        for old_s in ordered:
            new_s = mapping[old_s]
            new_transitions[new_s] = {}
            for char, dest in self.transitions.get(old_s, {}).items():
                if isinstance(dest, set):
                    new_transitions[new_s][char] = {mapping[d] for d in dest}
                else:
                    new_transitions[new_s][char] = mapping[dest]

        new_final_states = {mapping[s] for s in self.final_states}
        new_initial = mapping[self.initial_state] if self.initial_state is not None else None

        # Asignar estructuras reconstruidas
        self.states = new_states
        self.transitions = new_transitions
        self.final_states = new_final_states
        self.initial_state = new_initial

        return self

    def transitions_table(self):
        """Genera una tabla con las transiciones del autómata."""

        header = ["Estado"] + self._get_extended_alphabet()
        table = []
        for state in self.transitions:
            row = [
                f"{state}{'*' if state in self.final_states else ('^' if state == self.initial_state else '')}"]
            row.extend(self._transitions_to_str(state).values())
            table.append(row)
        return tabulate(table, header, tablefmt="fancy_grid")

    def __str__(self):
        """Imprime el autómata."""
        return f"{self.__class__.__name__}<{self.states}, {self.alphabet}, δ, {self.initial_state}, {self.final_states}>"

    def _rename_state(self, old_name: Hashable, new_name: Hashable):
        """Renombra un estado del autómata."""
        if old_name != new_name:
            self.states.remove(old_name)
            self.states.add(new_name)
            if old_name == self.initial_state:
                self.initial_state = new_name
            if old_name in self.final_states:
                self.final_states.remove(old_name)
                self.final_states.add(new_name)
            self._rename_state_in_transitions(old_name, new_name)

    @abstractmethod
    def _rename_state_in_transitions(self, old_name: Hashable, new_name: Hashable):
        """Renombra un estado dentro de las transiciones del autómata."""
        pass

    @abstractmethod
    def _get_extended_alphabet(self) -> list[str]:
        """Obtiene el alfabeto extendido del autómata (incluyendo símbolos especiales)."""
        pass

    @abstractmethod
    def _transitions_to_str(self, state: Hashable) -> dict[Hashable, str]:
        """Devuelve las transiciones de un estado para cada símbolo como string."""
        pass
