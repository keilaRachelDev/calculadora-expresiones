# Calculadora de expresiones con cola, pila y árbol binario

**Curso:** INF 222 Estructura de Datos, Semestre 2026-2, Universidad de Panamá
**Integrantes:** Keila Hurtado, Cristian Madrid
**Tema:** Tema 7, Evaluador de expresiones matemáticas

---

## 1. ¿Qué es este proyecto?
Es una calculadora que recibe un problema escrito como texto, por ejemplo `3 + 4 * (2 - 1)`, y entrega:

1. el **resultado** (`7`);
2. el **árbol de la expresión**, dibujado;
3. una tarjeta **paso a paso** con el orden exacto en que se resolvió cada operación.

No usa `eval()` ni librerías de cálculo. Todo el cálculo se hace con estructuras de datos del curso: una **cola**, **pilas** y un **árbol binario**.

## 2. El problema que resuelve
Cualquier calculadora moderna, como la del celular o la del computador, responde `3 + 4 × 2 = 11` correctamente. Pero para un programa, `3 + 4 * 2` es solo **texto**: una cadena de caracteres sin significado. No sabe qué operador pesa más, ni qué hacen los paréntesis. Alguien tiene que programar cómo convertir ese texto en una operación ordenada.

La pregunta es: **¿cómo hace un programa para interpretar una fórmula escrita como texto y decidir en qué orden resolverla?**

Resolverlo exige **recordar qué operaciones quedaron pendientes** y **decidir cuál se calcula primero**. Una lista simple no alcanza, y por eso se necesitan estructuras de datos. Este proyecto reconstruye esa lógica y, además, **muestra el razonamiento** (el árbol y el paso a paso), que una calculadora común da por hecho y esconde.

## 3. ¿Para qué sirve y quién lo usaría?
| Quién | Para qué le sirve |
|---|---|
| **Estudiantes** de matemática y programación | Ver *cómo* se resuelve una expresión, no solo el resultado. El paso a paso y el árbol enseñan la precedencia y los paréntesis. |
| **Docentes** | Mostrar en clase por qué `3 + 4 * 2` es 11, y cómo se representa una fórmula como árbol. |
| **Programadores** | Es la pieza que hay detrás de las hojas de cálculo, apps de presupuesto, motores de reportes e intérpretes: todo programa que recibe una fórmula escrita por el usuario debe interpretarla así. |

**Por qué es útil:** una calculadora común da la respuesta pero oculta el razonamiento. Esta muestra el razonamiento, y eso ayuda a entender y a detectar errores de escritura.

## 4. Cómo funciona, paso a paso
Ejemplo: `3 + 4 * 2`

### Paso 1: Tokenizar (se usa una COLA)
El texto se corta en piezas llamadas *tokens*: `3`, `+`, `4`, `*`, `2`. Se guardan en una **cola**, para procesarlas en el mismo orden en que se escribieron (primero en entrar, primero en salir). Si aparece algo inválido, como `$`, se avisa con un error.

### Paso 2: Construir el árbol (se usan PILAS)
Se sacan los tokens de la cola uno por uno, con dos **pilas**:
- **pila de operandos:** guarda los números o subárboles ya listos;
- **pila de operadores:** guarda los operadores que *esperan su turno*.

La regla: cuando llega un operador nuevo, se compara con el que está en el tope de la pila. Si el del tope tiene **prioridad mayor o igual** (`* /` valen 2, `+ -` valen 1), ese se aplica primero. Si no, el nuevo espera encima. Los paréntesis actúan como barrera: `(` se apila y `)` obliga a resolver todo hasta el `(`.

| Token | Qué pasa | Operandos | Operadores |
|---|---|---|---|
| `3` | Va a operandos | [3] | [ ] |
| `+` | Pila vacía, se apila | [3] | [+] |
| `4` | Va a operandos | [3, 4] | [+] |
| `*` | Pesa más que `+`, así que espera encima | [3, 4] | [+, *] |
| `2` | Va a operandos | [3, 4, 2] | [+, *] |
| fin | Se vacía la pila: primero `*` arma (4 \* 2), luego `+` arma (3 + (4 \* 2)) | [árbol] | [ ] |

### Paso 3: El árbol binario
Cada vez que se "aplica" un operador, se crea un **nodo** con ese operador y dos hijos (izquierdo y derecho). Los números son las **hojas**. El resultado:

```
      +
     / \
    3   *
       / \
      4   2
```
El `*` queda **más abajo**, y por eso se calcula primero.

### Paso 4: Evaluar (recorrido postorden)
Se recorre el árbol en **postorden**: primero el hijo izquierdo, luego el derecho y al final el nodo. Es recursivo:
1. `4 * 2 = 8`
2. `3 + 8 = 11`

Ese mismo recorrido, escrito en fila, es la forma **postfija**: `3 4 2 * +`.

### Paso 5: Mostrar el resultado
La calculadora gráfica muestra el resultado, el árbol (con círculos numerados que indican el orden de cálculo) y la tarjeta **Paso a paso**.

## 5. Cómo ejecutarlo
Requiere **Python 3**, sin librerías externas. La versión gráfica necesita `tkinter` (en Linux: `sudo apt install python3-tk`).

Desde la terminal, dentro de la carpeta del proyecto:

```
python3 calculadora.py     # calculadora gráfica (recomendada)
python3 evaluador.py       # versión de texto, en la terminal
```

**Calculadora gráfica (`calculadora.py`):**
- Se escribe con el teclado o con los botones. `=` o Enter calcula, `C` limpia, `DEL` borra el último carácter.
- El resultado aparece **en vivo** mientras se escribe.
- Botón de **modo claro / modo oscuro**.
- Dibuja el árbol, con el resultado parcial bajo cada operador, y la tarjeta Paso a paso.

**Versión de texto (`evaluador.py`):**
```
> 3 + 4 * 2
11
> postfija
3 4 2 * +
> salir
```

Operadores soportados: `+ - * /`, paréntesis, números enteros y decimales.

## 6. Estructuras de datos y por qué

| Estructura | Dónde se usa | Rol | Por qué esta y no otra |
|---|---|---|---|
| **Cola** (`deque`) | `tokenizar()` | Guarda los tokens en orden | Los tokens deben leerse en el orden en que se escribieron: FIFO. |
| **Pila** (lista con `append` y `pop`) | `construir_arbol()` | Operadores pendientes y operandos | Hay que comparar con el operador pendiente **más reciente**: LIFO. Sin pila no funcionan la precedencia ni los paréntesis. |
| **Árbol binario** (`Nodo`) | `construir_arbol()`, `evaluar()` | Jerarquía de la fórmula | Una lista no puede mostrar qué operación depende de cuál. Evaluar es un recorrido postorden. |

## 7. Complejidad (Big-O)
`n` = cantidad de tokens.

| Operación | Complejidad |
|---|---|
| Encolar, desencolar, apilar, desapilar | O(1) |
| Tokenizar | O(n) |
| Construir el árbol | O(n): cada token entra y sale de una pila una vez |
| Evaluar el árbol (postorden) | O(n): cada nodo se visita una vez |
| Generar el paso a paso | O(n²) en el peor caso, porque se evalúa cada subárbol para mostrar su resultado; es un recurso de visualización y no afecta el cálculo principal |

## 8. Casos borde (cómo probarlos)
| Se escribe | Resultado |
|---|---|
| `3 / 0` | Error: Division entre cero |
| `(3 + 4` | Error: Parentesis sin cerrar |
| `3 + 4)` | Error: Expresion mal formada |
| `3 +` o `* 3` | Error: Expresion mal formada |
| `3 4` | Error: Expresion mal formada |
| `2 $ 3` | Error: Caracter no valido: $ |
| (vacío) | En la versión de texto: Error: Expresion mal formada. En la gráfica, se limpia la pantalla. |

En la calculadora gráfica, el error en rojo aparece al pulsar `=` o Enter; mientras se escribe solo se muestra el resultado cuando la expresión ya es válida.

## 9. Estructura del proyecto
```
evaluador.py      Lógica: tokenizar, construir_arbol, evaluar, postfija
calculadora.py    Ventana gráfica: botones, modo claro/oscuro, árbol, paso a paso
README.md         Este documento
```
`calculadora.py` usa las funciones de `evaluador.py`, por eso ambos deben estar en la misma carpeta.

## 10. Limitaciones
No soporta potencia (`^`), números negativos con signo (`-5`), variables ni funciones. La evaluación es recursiva, así que expresiones encadenadas extremadamente largas podrían llegar al límite de recursión de Python.

## 11. Declaración de uso de IA

- **Herramienta:** Claude (Anthropic).
- **Para qué la usamos:** comparar el tema que elegimos con otras opciones de la guía, generar el código base y explicarnos el funcionamiento de las dos pilas.
- **Cómo verificamos la salida:** ejecutamos el programa y probamos a mano expresiones normales (`3 + 4 * 2`, `(3 + 4) * 2`) y casos borde (`3 / 0`, `(3 + 4`, `3 +`).
- **Qué cambiamos o aportamos nosotros:** decidir el tema, diseñar la interfaz gráfica sencilla y añadirle los modos claro y oscuro, cambiar textos, ajustar el reparto de la charla.
- **Qué entendemos y podemos explicar:** el programa, sus procesos y su función.
