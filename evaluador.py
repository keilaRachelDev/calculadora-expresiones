"""Evaluador de expresiones (version simple). Operadores: + - * /  y parentesis.

Estructuras:  COLA (tokens)  +  PILA (operadores y operandos)  +  ARBOL binario.
Uso:  python3 evaluador.py     (comandos: postfija, salir)
"""
from collections import deque

PRIORIDAD = {"+": 1, "-": 1, "*": 2, "/": 2}


class Nodo:                                   # nodo del ARBOL
    def __init__(self, valor, izq=None, der=None):
        self.valor, self.izq, self.der = valor, izq, der


def tokenizar(texto):                         # texto -> COLA de tokens
    cola, numero = deque(), ""
    for c in texto + " ":
        if c.isdigit() or c == ".":
            numero += c
            continue
        if numero:
            cola.append(float(numero))
            numero = ""
        if c in "+-*/()":
            cola.append(c)
        elif not c.isspace():
            raise ValueError(f"Caracter no valido: {c}")
    return cola


def aplicar(operadores, operandos):           # une 2 operandos con 1 operador
    op = operadores.pop()
    if op == "(":
        raise ValueError("Parentesis sin cerrar")
    der = operandos.pop()
    izq = operandos.pop()
    operandos.append(Nodo(op, izq, der))


def construir_arbol(cola):                    # COLA -> ARBOL, usando PILAS
    operadores, operandos = [], []            # las dos PILAS
    while cola:
        t = cola.popleft()
        if isinstance(t, float):
            operandos.append(Nodo(t))
        elif t == "(":
            operadores.append(t)
        elif t == ")":
            while operadores and operadores[-1] != "(":
                aplicar(operadores, operandos)
            operadores.pop()                  # quita el "("
        else:                                 # + - * /
            while (operadores and operadores[-1] != "("
                   and PRIORIDAD[operadores[-1]] >= PRIORIDAD[t]):
                aplicar(operadores, operandos)
            operadores.append(t)
    while operadores:
        aplicar(operadores, operandos)
    if len(operandos) != 1:
        raise ValueError("Expresion mal formada")
    return operandos[0]


def evaluar(nodo):                            # recorrido POSTORDEN recursivo
    if nodo.izq is None:
        return nodo.valor
    a, b = evaluar(nodo.izq), evaluar(nodo.der)
    if nodo.valor == "+": return a + b
    if nodo.valor == "-": return a - b
    if nodo.valor == "*": return a * b
    if b == 0:
        raise ZeroDivisionError
    return a / b


def postfija(nodo):                           # mismo recorrido, escrito en fila
    if nodo.izq is None:
        return [str(int(nodo.valor)) if nodo.valor == int(nodo.valor) else str(nodo.valor)]
    return postfija(nodo.izq) + postfija(nodo.der) + [nodo.valor]


if __name__ == "__main__":
    ultimo = None
    print("Evaluador de expresiones. Escribe una operacion, 'postfija' o 'salir'.")
    while True:
        texto = input("> ").strip()
        if texto == "salir":
            break
        if texto == "postfija":
            print(" ".join(postfija(ultimo)) if ultimo else "Aun no hay expresion.")
            continue
        try:
            ultimo = construir_arbol(tokenizar(texto))
            r = evaluar(ultimo)
            print(int(r) if r == int(r) else r)
        except ZeroDivisionError:
            print("Error: division entre cero")
        except (ValueError, IndexError) as e:
            print("Error:", e if isinstance(e, ValueError) else "Expresion mal formada")
