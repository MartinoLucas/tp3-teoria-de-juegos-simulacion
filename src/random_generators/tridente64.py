from __future__ import annotations

from dataclasses import dataclass


MOD = 2**64
MASK = MOD - 1


def rotl64(x: int, r: int) -> int:
    """Rota circularmente a izquierda un entero de 64 bits."""
    x &= MASK
    return ((x << r) | (x >> (64 - r))) & MASK


def validar_estado(seed_a: int, seed_b: int, seed_c: int) -> None:
    """Valida las semillas iniciales del estado interno."""
    for label, value in (("A", seed_a), ("B", seed_b), ("C", seed_c)):
        if value < 0 or value > MASK:
            raise ValueError(
                f"La semilla {label} debe estar en el rango [0, 2**64 - 1]."
            )

    if seed_a == 0 and seed_b == 0 and seed_c == 0:
        raise ValueError("El estado inicial no puede ser todo cero.")


def validar_constantes(k1: int, k2: int, k3: int) -> None:
    """Valida las constantes internas del generador."""
    for label, value in (("K1", k1), ("K2", k2), ("K3", k3)):
        if value < 0 or value > MASK:
            raise ValueError(
                f"La constante {label} debe estar en el rango [0, 2**64 - 1]."
            )
        if value % 2 == 0:
            raise ValueError(f"La constante {label} debe ser impar.")


def normalizar_64(x: int) -> float:
    """Normaliza un entero de 64 bits al intervalo abierto (0, 1)."""
    return (x + 1) / (MOD + 1)


@dataclass
class TridenteRow:
    """Representa un valor generado por TRIDENTE-64."""

    index: int
    original_value: int
    normalized_value: float


class Tridente64:
    """
    Generador pseudoaleatorio propio TRIDENTE-64.

    Mantiene tres estados internos de 64 bits que evolucionan en paralelo.
    Es un diseño didactico y experimental para este trabajo practico.
    """

    def __init__(self, seed_a: int, seed_b: int, seed_c: int, k1: int, k2: int, k3: int):
        validar_estado(seed_a, seed_b, seed_c)
        validar_constantes(k1, k2, k3)
        self.a = seed_a & MASK
        self.b = seed_b & MASK
        self.c = seed_c & MASK
        self.k1 = k1 & MASK
        self.k2 = k2 & MASK
        self.k3 = k3 & MASK

    def next_int(self) -> int:
        """Genera el siguiente valor entero de 64 bits y actualiza el estado."""
        mezcla = (self.a + rotl64(self.b, 17) + self.c + self.k1) & MASK
        mezcla ^= mezcla >> 33
        mezcla = (mezcla * self.k2) & MASK
        mezcla ^= mezcla >> 29
        mezcla = (mezcla * self.k3) & MASK
        mezcla ^= mezcla >> 32

        x = mezcla & MASK

        nuevo_a = (self.b ^ rotl64(self.c, 23)) & MASK
        nuevo_b = (self.c + x + self.k2) & MASK
        nuevo_c = (self.a + rotl64(x, 41) + self.k3) & MASK

        self.a = nuevo_a
        self.b = nuevo_b
        self.c = nuevo_c

        return x

    def next_float(self) -> float:
        """Genera el siguiente valor normalizado en (0, 1)."""
        return normalizar_64(self.next_int())

    def generate(self, amount: int) -> list[tuple[int, int, float]]:
        """Genera una lista de tuplas: indice, valor original y valor normalizado."""
        if amount <= 0:
            raise ValueError("La cantidad a generar debe ser mayor que cero.")

        rows: list[tuple[int, int, float]] = []
        for index in range(1, amount + 1):
            original_value = self.next_int()
            rows.append((index, original_value, normalizar_64(original_value)))
        return rows
