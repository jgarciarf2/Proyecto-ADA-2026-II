"""
Supuestos del modelo para los casos de la profesora, TODOS en un solo lugar.

Para un cambio pedido en la sustentación se edita únicamente la línea de SUPUESTOS
(al final) y se comprueba con ``python -m pytest``. La guía de cambios está en
sustentacion/guia_cambios.md. Con los valores por defecto el resultado es el de la entrega.
"""
from dataclasses import dataclass

from ada.parte2.influencia import INFLUENCIA, UtilidadConjunta
from ada.utilidades import UtilidadLog, UtilidadRaiz

TEXTO_REPARTO = {UtilidadLog: "aᵢ·ln(1 + x)", UtilidadRaiz: "aᵢ·√x"}


@dataclass(frozen=True)
class Supuestos:
    utilidad_reparto: type = UtilidadLog         # clase u(x) que recibe aᵢ: UtilidadLog o UtilidadRaiz
    conjunta: UtilidadConjunta = INFLUENCIA      # INFLUENCIA o SUMA (ada/parte2/influencia.py)
    exigir_cupo: bool = True                     # |S| <= k
    exigir_costos: bool = True                   # Σ cᵢ <= P
    exigir_tope: bool = True                     # presupuesto total de ruido por nodo

    def limites(self, caso):
        """(k, P) que realmente se aplican: sin la restricción, un valor que nunca estorba. O(N)."""
        return (caso.k if self.exigir_cupo else caso.N,
                caso.P if self.exigir_costos else sum(caso.costos))

    def texto_reparto(self):
        formula = TEXTO_REPARTO.get(self.utilidad_reparto, self.utilidad_reparto.__name__)
        return f"uᵢ(x) = {formula}"

    def texto_restricciones(self):
        activas = [t for t, si in (("|S| ≤ k", self.exigir_cupo), ("Σ cᵢ ≤ P", self.exigir_costos)) if si]
        if len(activas) == 2:
            return "grafo no dirigido; se exige |S| ≤ k y Σ cᵢ ≤ P a la vez"
        return f"grafo no dirigido; se exige {activas[0] if activas else 'ningún límite de selección'}"


# >>> Para cambiar un supuesto: p. ej. Supuestos(utilidad_reparto=UtilidadRaiz, exigir_costos=False)
SUPUESTOS = Supuestos()
