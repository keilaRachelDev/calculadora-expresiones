"""Calculadora grafica (usa evaluador.py: cola + pilas + arbol).

Uso:  python3 calculadora.py
Escribe con el teclado o con los botones. Enter o "=" para calcular.
"""
import tkinter as tk
from evaluador import tokenizar, construir_arbol, evaluar, postfija

TEMAS = {
    "claro": dict(bg="#F5F7FA", panel="#FFFFFF", display="#FFFFFF", texto="#16213E",
                  muted="#5B6577", num="#E8ECF2", num_t="#16213E", op="#F2A541",
                  eq="#148F8B", clear="#E4572E", nodo_op="#16213E", nodo_op_t="#FFFFFF",
                  hoja="#F2A541", hoja_t="#16213E", linea="#9AA5B5", ok="#15803D", err="#B91C1C"),
    "oscuro": dict(bg="#0F172A", panel="#1E293B", display="#0B1220", texto="#F1F5F9",
                   muted="#94A3B8", num="#334155", num_t="#F1F5F9", op="#F2A541",
                   eq="#148F8B", clear="#E4572E", nodo_op="#38BDF8", nodo_op_t="#0F172A",
                   hoja="#F2A541", hoja_t="#0F172A", linea="#64748B", ok="#4ADE80", err="#F87171"),
}
TECLAS = [["C", "(", ")", "/"], ["7", "8", "9", "*"], ["4", "5", "6", "-"],
          ["1", "2", "3", "+"], ["0", ".", "DEL", "="]]


def formato(v):
    return str(int(v)) if v == int(v) else str(round(v, 6))


def analizar(texto):
    """Devuelve (arbol, valor) o lanza ValueError / ZeroDivisionError."""
    try:
        arbol = construir_arbol(tokenizar(texto))
    except IndexError:
        raise ValueError("Expresion mal formada")
    return arbol, evaluar(arbol)


def posiciones(nodo, prof, pos, cont):
    if nodo is None:
        return
    posiciones(nodo.izq, prof + 1, pos, cont)
    pos[id(nodo)] = (cont[0], prof)
    cont[0] += 1
    posiciones(nodo.der, prof + 1, pos, cont)


def pasos(nodo, lista=None):
    """Operadores en el orden en que se calculan (recorrido postorden)."""
    if lista is None:
        lista = []
    if nodo.izq is not None:
        pasos(nodo.izq, lista)
        pasos(nodo.der, lista)
        lista.append(nodo)
    return lista


def texto_pasos(arbol):
    orden = pasos(arbol)
    if not orden:
        return "No hay operaciones: es solo un número."
    return "\n".join(f"{i}.  {formato(evaluar(n.izq))} {n.valor} {formato(evaluar(n.der))} = {formato(evaluar(n))}"
                     for i, n in enumerate(orden, 1))


class App:
    def __init__(self, root):
        self.root, self.tema, self.arbol, self.num = root, "claro", None, {}
        self.widgets = []                       # (widget, rol)
        root.title("Calculadora de expresiones")
        root.geometry("1000x720")
        root.minsize(860, 660)
        self.construir()
        self.aplicar_tema()
        self.entrada.focus_set()

    def reg(self, w, rol):
        self.widgets.append((w, rol))
        return w

    def construir(self):
        r = self.root
        top = self.reg(tk.Frame(r), "bg"); top.pack(fill="x", padx=18, pady=(14, 4))
        self.reg(tk.Label(top, text="Calculadora de expresiones", font=("Arial", 20, "bold")), "titulo").pack(side="left")
        self.btn_tema = tk.Button(top, text="Modo oscuro", font=("Arial", 11, "bold"), relief="flat",
                                  bd=0, padx=14, pady=6, takefocus=0, command=self.cambiar_tema)
        self.btn_tema.pack(side="right")
        cuerpo = self.reg(tk.Frame(r), "bg"); cuerpo.pack(fill="both", expand=True, padx=18, pady=10)
        izq = self.reg(tk.Frame(cuerpo, padx=14, pady=14), "panel"); izq.pack(side="left", fill="y")
        der = self.reg(tk.Frame(cuerpo, padx=14, pady=14), "panel"); der.pack(side="left", fill="both", expand=True, padx=(14, 0))

        # --- calculadora (izquierda)
        self.entrada = self.reg(tk.Entry(izq, font=("Courier", 22, "bold"), width=17, justify="right",
                                         relief="flat", bd=8), "entry")
        self.entrada.pack(fill="x")
        self.entrada.bind("<KeyRelease>", lambda e: self.actualizar(False))
        self.entrada.bind("<Return>", lambda e: self.actualizar(True))
        self.entrada.bind("<Escape>", lambda e: self.limpiar())
        self.resultado = self.reg(tk.Label(izq, text=" ", font=("Arial", 22, "bold"), anchor="e"), "panel_t")
        self.resultado.pack(fill="x", pady=(8, 8))
        teclado = self.reg(tk.Frame(izq), "panel"); teclado.pack()
        for i, fila in enumerate(TECLAS):
            for j, t in enumerate(fila):
                rol = "clear" if t == "C" else "eq" if t == "=" else "op" if t in "/*-+" else "num"
                b = tk.Button(teclado, text=t, font=("Arial", 17, "bold"), width=4, height=2, relief="flat",
                              bd=0, takefocus=0, command=lambda t=t: self.tecla(t))
                b.grid(row=i, column=j, padx=4, pady=4)
                self.widgets.append((b, "btn_" + rol))

        # --- arbol (derecha)
        self.reg(tk.Label(der, text="Árbol de la expresión", font=("Arial", 15, "bold"), anchor="w"), "panel_t").pack(fill="x")
        self.post = self.reg(tk.Label(der, text=" ", font=("Arial", 12), anchor="w"), "panel_m")
        self.post.pack(fill="x", pady=(2, 8))
        self.card = self.reg(tk.Frame(der, padx=14, pady=10, highlightthickness=1), "card")
        self.card.pack(side="bottom", fill="x", pady=(10, 0))
        self.reg(tk.Label(self.card, text="Paso a paso", font=("Arial", 14, "bold"), anchor="w"), "card_t").pack(fill="x")
        self.pasos_lbl = self.reg(tk.Label(self.card, text=" ", font=("Courier", 14), anchor="w", justify="left"), "card_t")
        self.pasos_lbl.pack(fill="x", pady=(4, 4))
        self.nota = self.reg(tk.Label(self.card, text=" ", font=("Arial", 11), anchor="w", justify="left",
                                      wraplength=520), "card_m")
        self.nota.pack(fill="x")
        self.canvas = self.reg(tk.Canvas(der, highlightthickness=0, height=240), "display")
        self.canvas.pack(fill="both", expand=True)
        self.canvas.bind("<Configure>", lambda e: self.dibujar())

    # ---- acciones
    def tecla(self, t):
        if t == "C":
            self.limpiar()
        elif t == "DEL":
            self.entrada.delete(len(self.entrada.get()) - 1, tk.END)
            self.actualizar(False)
        elif t == "=":
            self.actualizar(True)
        else:
            self.entrada.insert(tk.END, t)
            self.actualizar(False)
        self.entrada.focus_set()

    def limpiar(self):
        self.entrada.delete(0, tk.END)
        self.arbol = None
        self.borrar_pasos()
        self.resultado.config(text=" ")
        self.post.config(text=" ")
        self.dibujar()

    def actualizar(self, mostrar_error):
        texto = self.entrada.get().strip()
        if not texto:
            return self.limpiar()
        c = TEMAS[self.tema]
        try:
            self.arbol, valor = analizar(texto)
            self.resultado.config(text="= " + formato(valor), fg=c["ok"])
            self.post.config(text="Postfija: " + " ".join(postfija(self.arbol)))
            self.poner_pasos()
        except ZeroDivisionError:
            self.error("Division entre cero", mostrar_error)
        except ValueError as e:
            self.error(str(e), mostrar_error)
        self.dibujar()

    def poner_pasos(self):
        orden = pasos(self.arbol)
        self.num = {id(n): i for i, n in enumerate(orden, 1)}
        self.pasos_lbl.config(text=texto_pasos(self.arbol))
        self.nota.config(text="Se calcula primero lo que está más abajo en el árbol. "
                              "Los números en los círculos verdes marcan este mismo orden." if orden else " ")

    def borrar_pasos(self):
        self.num = {}
        self.pasos_lbl.config(text=" ")
        self.nota.config(text=" ")

    def error(self, msg, mostrar):
        self.arbol = None
        self.borrar_pasos()
        self.post.config(text=" ")
        self.resultado.config(text="Error: " + msg if mostrar else "...",
                              fg=TEMAS[self.tema]["err" if mostrar else "muted"])

    # ---- dibujo del arbol
    def dibujar(self):
        cv, c = self.canvas, TEMAS[self.tema]
        cv.delete("all")
        if self.arbol is None:
            cv.create_text(cv.winfo_width() // 2, cv.winfo_height() // 2,
                           text="Escribe una operación", fill=c["muted"], font=("Arial", 14))
            return
        pos = {}
        posiciones(self.arbol, 0, pos, [0])
        n = len(pos)
        niveles = max(p[1] for p in pos.values()) + 1
        m = 40
        dx = min(80, (max(cv.winfo_width(), 300) - 2 * m) / max(1, n - 1)) if n > 1 else 0
        dy = min(90, (max(cv.winfo_height(), 200) - 2 * m - 20) / max(1, niveles - 1)) if niveles > 1 else 0
        ox = (cv.winfo_width() - dx * (n - 1)) / 2 if n > 1 else cv.winfo_width() / 2
        xy = lambda nd: (ox + pos[id(nd)][0] * dx, m + pos[id(nd)][1] * dy)
        rad = 22

        def lineas(nd):
            if nd.izq is None:
                return
            for h in (nd.izq, nd.der):
                cv.create_line(*xy(nd), *xy(h), fill=c["linea"], width=2)
                lineas(h)

        def nodos(nd):
            x, y = xy(nd)
            hoja = nd.izq is None
            cv.create_oval(x - rad, y - rad, x + rad, y + rad, outline="",
                           fill=c["hoja"] if hoja else c["nodo_op"])
            cv.create_text(x, y, text=formato(nd.valor) if hoja else nd.valor, font=("Arial", 15, "bold"),
                           fill=c["hoja_t"] if hoja else c["nodo_op_t"])
            if not hoja:
                cv.create_oval(x + rad - 11, y - rad - 7, x + rad + 7, y - rad + 11, fill=c["eq"], outline="")
                cv.create_text(x + rad - 2, y - rad + 2, text=str(self.num.get(id(nd), "")),
                               fill="#FFFFFF", font=("Arial", 9, "bold"))
                cv.create_text(x, y + rad + 12, text="= " + formato(evaluar(nd)),
                               fill=c["muted"], font=("Arial", 10))
                nodos(nd.izq)
                nodos(nd.der)

        lineas(self.arbol)
        nodos(self.arbol)

    # ---- temas
    def cambiar_tema(self):
        self.tema = "oscuro" if self.tema == "claro" else "claro"
        self.aplicar_tema()
        self.actualizar(False)

    def aplicar_tema(self):
        c = TEMAS[self.tema]
        self.root.config(bg=c["bg"])
        for w, rol in self.widgets:
            if rol == "bg":
                w.config(bg=c["bg"])
            elif rol == "panel":
                w.config(bg=c["panel"])
            elif rol == "titulo":
                w.config(bg=c["bg"], fg=c["texto"])
            elif rol == "panel_t":
                w.config(bg=c["panel"], fg=c["texto"])
            elif rol == "panel_m":
                w.config(bg=c["panel"], fg=c["muted"])
            elif rol == "card":
                w.config(bg=c["display"], highlightbackground=c["linea"])
            elif rol == "card_t":
                w.config(bg=c["display"], fg=c["texto"])
            elif rol == "card_m":
                w.config(bg=c["display"], fg=c["muted"])
            elif rol == "display":
                w.config(bg=c["display"])
            elif rol == "entry":
                w.config(bg=c["display"], fg=c["texto"], insertbackground=c["texto"])
            elif rol.startswith("btn_"):
                k = rol[4:]
                fondo = c[k]
                w.config(bg=fondo, activebackground=fondo,
                         fg=c["num_t"] if k == "num" else "#FFFFFF" if k != "op" else "#16213E",
                         activeforeground=c["num_t"] if k == "num" else "#FFFFFF" if k != "op" else "#16213E")
        self.btn_tema.config(text="Modo claro" if self.tema == "oscuro" else "Modo oscuro",
                             bg=c["op"], fg="#16213E", activebackground=c["op"])


if __name__ == "__main__":
    ventana = tk.Tk()
    App(ventana)
    ventana.mainloop()
