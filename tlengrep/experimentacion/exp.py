import sys
import os

# Obtiene la ruta del directorio actual del script
current_dir = os.path.dirname(os.path.abspath(__file__))

# Obtiene la ruta del directorio padre (la carpeta 'proyecto')
parent_dir = os.path.dirname(current_dir)

# Agrega el directorio padre al sys.path
sys.path.append(parent_dir)



import time
import random
from pathlib import Path
import matplotlib.pyplot as plt

from automata import AFND
from regex import Char, Concat, Union, Star

path_acepta = Path("./strings_para_experimentacion/strings_aceptados.txt")

# Este regex debería aceptar palabras del estilo aaabbbbb22222
test_regex =  Concat(Concat(Star(Char('a')), Star(Char('b'))), 
                         Union(Star(Char('1')), Union(Star(Char('2')), Star(Char('3')))))

afd = test_regex.to_afnd().determinize()

strings = open(path_acepta, 'r', encoding='utf-8').readlines()

mediciones_acepta = []
mediciones_match = []
mediciones_naive_match = []

for s in strings:


    init_time = time.perf_counter()
    afd.acepta(s)
    end_time = time.perf_counter()

    mediciones_acepta.append(end_time - init_time)

    init_time = time.perf_counter()
    test_regex.match(s)
    end_time = time.perf_counter()

    mediciones_match.append(end_time - init_time)

    init_time = time.perf_counter()
    test_regex.naive_match(s)
    end_time = time.perf_counter()

    mediciones_naive_match.append(end_time - init_time)

tamaños = list(range(1,101))

plt.plot(tamaños, mediciones_acepta, label='Match con autómata cacheado', color='red')
plt.plot(tamaños, mediciones_match, label='Match sin autómata cacheado', color='purple')
plt.plot(tamaños, mediciones_naive_match, label='Naive match', color='green')

plt.title('Comparación de tiempos de ejecución entre nuestra\n implementación y el naive match.')
plt.xlabel('Cantidad de caracteres del string')
plt.ylabel('Tiempo de ejecución del algoritmo (en segundos)')
plt.grid(True)
plt.legend()

plt.show()
plt.savefig("output.png")