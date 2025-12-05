from typing import Hashable
from tlengrep.automata.af import AF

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
        if len(self.states) <= 1:
            return self

        # Copiamos el alfabeto a lista para orden fijo
        alfabeto = list(self.alphabet)

        # Determinar si hace falta crear un estado trampa (si hay transiciones
        # faltantes). Solo lo creamos si efectivamente hay símbolos sin
        # transición desde algún estado.
        need_trap = False
        for s in list(self.states):
            for a in alfabeto:
                if a not in self.transitions.get(s, {}):
                    need_trap = True
                    break
            if need_trap:
                break

        trap = None
        if need_trap:
            # crear un nombre único para el trap
            trap = "TRAP"
            i = 0
            base = trap
            while trap in self.states:
                i += 1
                trap = f"{base}_{i}"
            self.add_state(trap)
            # inicializar transitions del trap hacia sí mismo para cada símbolo
            self.transitions[trap] = {a: trap for a in alfabeto}

            # Para cada estado existente, completar transiciones faltantes hacia trap
            for s in list(self.states):
                if s == trap:
                    continue
                for a in alfabeto:
                    if a not in self.transitions.get(s, {}):
                        self.transitions.setdefault(s, {})[a] = trap

        # --- Partición inicial ---
        grupo = {}
        for estado in self.states:
            grupo[estado] = 0 if estado in self.final_states else 1

        # --- Iterar refinando grupos ---
        while True:
            nuevas_particiones = {}
            for estado in self.states:
                # Construyo la "firma" del estado (a qué grupo va cada símbolo)
                firma = tuple(
                    grupo.get(self.transitions[estado].get(a, None), None)
                    for a in alfabeto
                )
                clave = (grupo[estado], firma)
                if clave not in nuevas_particiones:
                    nuevas_particiones[clave] = []
                nuevas_particiones[clave].append(estado)

            # Nuevo mapeo estado → grupo
            nuevo_grupo = {}
            for i, estados in enumerate(nuevas_particiones.values()):
                for e in estados:
                    nuevo_grupo[e] = i

            # Si no cambió la partición, terminamos
            if nuevo_grupo == grupo:
                break
            grupo = nuevo_grupo

        # --- Construir AFD minimizado ---
        afd = AFD()
        afd.alphabet = set(alfabeto)

        # Crear los nuevos estados (uno por grupo)
        for i in set(grupo.values()):
            afd.add_state(f"q{i}")

        # Marcar inicial
        afd.mark_initial_state(f"q{grupo[self.initial_state]}")

        # Marcar finales
        for f in self.final_states:
            afd.final_states.add(f"q{grupo[f]}")

        # Crear transiciones entre grupos
        for s in self.states:
            for a, dest in self.transitions[s].items():
                if dest is not None:
                    origen = f"q{grupo[s]}"
                    destino = f"q{grupo[dest]}"
                    afd.add_transition(origen, destino, a)

        afd.normalize_states()
        return afd

        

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
