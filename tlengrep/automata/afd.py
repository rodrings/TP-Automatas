from typing import Hashable
from automata.af import AF

__all__ = ["AFD"]


class AFD(AF):
    """Autómata finito determinístico."""

    def add_transition(self, state1: Hashable, state2: Hashable, char: str):
        """Agrega una transición al autómata."""
        if state1 not in self.states:
            raise ValueError(f"El estado {state1} no pertenece al autómata.")
        if state2 not in self.states:
            raise ValueError(f"El estado {state2} no pertenece al autómata.")
        self.transitions[state1][char] = state2
        self.alphabet.add(char)

    def complete(self):
        t = "t"     # Estado trampa
        self.add_state(t)
        for a in self.alphabet:
            self.add_transition(t, t, a)    # Completo t con transiciones a si mismo

        for q in self.states:   # Para cada estado
            for a in self.alphabet: # Para cada simbolo del alfabeto
                if self.transitions[q][a] is None:  # Si no hay una transicion desde q por a
                    self.add_transition(q, t, a)    # La añado y la mando a t
        
        self.normalize_states()

    def minimize(self):
        """Minimiza el autómata determinístico usando el algoritmo clásico de partición."""

        # Si no hay estados o solo hay uno, no hay nada que minimizar
        if len(self.states) <= 1:
            return self

        #  Partición inicial: finales y no finales
        P = [set(self.final_states), self.states - self.final_states]

        #  Función auxiliar: dado un estado, devuelve en qué grupo está
        def grupo_de(estado):
            for i, grupo in enumerate(P):
                if estado in grupo:
                    return i
            return None

        #  Refinamos hasta que la partición no cambie
        cambio = True
        while cambio:
            cambio = False
            nueva_P = []
            for grupo in P:
                # Subdividimos este grupo según las transiciones que llevan a otros grupos
                represent = next(iter(grupo))  # tomamos un representante
                subgrupos = {}  # key = firma de transiciones, value = conjunto de estados

                for estado in grupo:
                    # Creamos una firma: para cada símbolo, a qué grupo va
                    firma = tuple(
                        grupo_de(self.transitions[estado].get(simbolo))
                        if simbolo in self.transitions[estado] else None
                        for simbolo in sorted(self.alphabet)
                    )
                    subgrupos.setdefault(firma, set()).add(estado)

                # Si se dividió en más de un subconjunto, hubo cambio
                if len(subgrupos) > 1:
                    cambio = True

                nueva_P.extend(subgrupos.values())

            P = nueva_P

        #  Construimos el nuevo AFD mínimo
        afd_min = AFD()
        # Creamos un nuevo estado por grupo
        representativos = {frozenset(grupo): f"Q{i}" for i, grupo in enumerate(P)}

        # Agregamos los estados al nuevo autómata
        for grupo, nombre in representativos.items():
            es_final = any(e in self.final_states for e in grupo)
            afd_min.add_state(nombre, final=es_final)
            # el inicial si corresponde
            if self.initial_state in grupo:
                afd_min.mark_initial_state(nombre)

        #  Agregamos transiciones entre los nuevos estados
        for grupo, nombre in representativos.items():
            represent = next(iter(grupo))
            for simbolo in self.alphabet:
                if simbolo in self.transitions[represent]:
                    destino = self.transitions[represent][simbolo]
                    # buscamos el grupo al que pertenece ese destino
                    for g2, nombre2 in representativos.items():
                        if destino in g2:
                            afd_min.add_transition(nombre, nombre2, simbolo)
                            break

        afd_min.alphabet = set(self.alphabet)
        return afd_min

    
    # lo hicimos nosotros, los pibes cantina
    def acepta(self,word:str)-> bool: 
            # ej: de transitions ( dict de dicts) -> {'q0': {'a': 'q1', 'b': 'q0'}}

        """Devuelve True si el autómata acepta la palabra dada, False en caso contrario."""
        current_state = self.initial_state
        for char in word:
            if char not in self.alphabet:
                return False
            # si el estado ni tiene al char en sus transiciones:
            if char not in self.transitions[current_state]:
                return False
            # o bien si lo tiene, avanzo al siguiente estado
            current_state = self.transitions[current_state][char]
            #si llegamos a uno final devolvemos
        return current_state in self.final_states      


    def _rename_state_in_transitions(self, old_name: Hashable, new_name: Hashable):
        """Renombra un estado dentro de las transiciones del autómata."""
        self.transitions[new_name] = self.transitions[old_name]
        del self.transitions[old_name]
        for state in self.transitions:
            for char in self.transitions[state]:
                if self.transitions[state][char] == old_name:
                    self.transitions[state][char] = new_name

    def _get_extended_alphabet(self) -> list[str]:
        """Obtiene el alfabeto extendido del autómata (incluyendo símbolos especiales)."""
        return list(self.alphabet)

    def _transitions_to_str(self, state: Hashable) -> dict[Hashable, str]:
        """Devuelve las transiciones de un estado para cada símbolo como string."""
        transitions = {}
        for char in self._get_extended_alphabet():
            if char in self.transitions[state]:
                transitions[char] = self.transitions[state][char]
            else:
                transitions[char] = "-"
        return transitions
