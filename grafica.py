"""Version grafica del evaluador (extra). Usa evaluador.py y dibuja el arbol.

Uso:  python3 grafica.py      (necesita tkinter: sudo apt install python3-tk)
"""
import tkinter as tk
from evaluador import tokenizar, construir_arbol, evaluar, postfija

NAVY, AMBER, GRIS = "#16213E", "#F2A541", "#5B6577"


def formato(v):
    return str(int(v)) if v == int(v) else str(round(v, 4))


def posiciones(nodo, prof, pos, cont):
    """x = orden inorden (izq, nodo, der); y = profundidad."""
    if nodo is None:
        return
    posiciones(nodo.izq, prof + 1, pos, cont)
    pos[id(nodo)] = (cont[0], prof)
    cont[0] += 1
    posiciones(nodo.der, prof + 1, pos, cont)


def dibujar(canvas, raiz):
    canvas.delete("all")
    pos = {}
    posiciones(raiz, 0, pos, [0])
    dx, dy, m = 80, 90, 50
    xy = lambda n: (m + pos[id(n)][0] * dx, m + pos[id(n)][1] * dy)

    def lineas(n):
        if n.izq is None:
            return
        for h in (n.izq, n.der):
            canvas.create_line(*xy(n), *xy(h), fill=GRIS, width=2)
            lineas(h)

    def nodos(n):
        x, y = xy(n)
        hoja = n.izq is None
        canvas.create_oval(x - 24, y - 24, x + 24, y + 24,
                           fill=AMBER if hoja else NAVY, outline="")
        canvas.create_text(x, y, text=formato(n.valor) if hoja else n.valor,
                           fill=NAVY if hoja else "white", font=("Arial", 18, "bold"))
        if not hoja:   # resultado parcial de ese subarbol
            canvas.create_text(x, y + 38, text="= " + formato(evaluar(n)),
                               fill=GRIS, font=("Arial", 11))
            nodos(n.izq)
            nodos(n.der)

    lineas(raiz)
    nodos(raiz)
    ancho = m * 2 + (len(pos) - 1) * dx
    canvas.config(scrollregion=(0, 0, ancho, 600))


def calcular(entrada, resultado, canvas, post):
    try:
        raiz = construir_arbol(tokenizar(entrada.get()))
        valor = evaluar(raiz)
        resultado.config(text="Resultado: " + formato(valor), fg="#15803D")
        post.config(text="Postfija (postorden): " + " ".join(postfija(raiz)))
        dibujar(canvas, raiz)
    except ZeroDivisionError:
        resultado.config(text="Error: division entre cero", fg="#B91C1C")
    except (ValueError, IndexError) as e:
        msg = str(e) if isinstance(e, ValueError) else "Expresion mal formada"
        resultado.config(text="Error: " + msg, fg="#B91C1C")


def main():
    ventana = tk.Tk()
    ventana.title("Evaluador de expresiones")
    ventana.geometry("900x560")
    tk.Label(ventana, text="Evaluador de expresiones", font=("Arial", 22, "bold"),
             fg=NAVY).pack(pady=(12, 4))
    fila = tk.Frame(ventana)
    fila.pack(pady=6)
    entrada = tk.Entry(fila, font=("Courier", 20), width=26)
    entrada.insert(0, "3 + 4 * (2 - 1)")
    entrada.pack(side="left", padx=6)
    resultado = tk.Label(ventana, text="", font=("Arial", 18, "bold"))
    post = tk.Label(ventana, text="", font=("Arial", 13), fg=GRIS)
    canvas = tk.Canvas(ventana, bg="white", height=330)
    boton = tk.Button(fila, text="Calcular", font=("Arial", 14, "bold"),
                      command=lambda: calcular(entrada, resultado, canvas, post))
    boton.pack(side="left")
    entrada.bind("<Return>", lambda e: boton.invoke())
    resultado.pack()
    post.pack()
    canvas.pack(fill="both", expand=True, padx=12, pady=10)
    boton.invoke()
    ventana.mainloop()


if __name__ == "__main__":
    main()
