"""Los CSV de evidencia se escriben en UTF-8 con BOM (issue #44)."""
import csv

from experimentos.comun import guardar_csv


def test_guardar_csv_conserva_tildes_y_simbolos(tmp_path):
    ruta = tmp_path / "verificacion.csv"
    filas = [{"restriccion": "ronda 1: garantía V1 (f(S) ≥ cota · OPT)",
              "cumple": True,
              "detalle": "régimen mixto (k = 5 < kₘₐₓ(P) = 7); cota 1/⌈k/3⌉ = 0.5000; ningún nodo"}]
    guardar_csv(ruta, filas)

    assert ruta.read_bytes().startswith(b"\xef\xbb\xbf")        # BOM: Excel la reconoce como UTF-8
    with open(ruta, encoding="utf-8-sig", newline="") as fh:
        leidas = list(csv.DictReader(fh))
    assert list(leidas[0]) == ["restriccion", "cumple", "detalle"]   # el BOM no se pega al encabezado
    assert leidas[0]["restriccion"] == filas[0]["restriccion"]
    assert leidas[0]["detalle"] == filas[0]["detalle"]


def test_guardar_csv_sin_filas_escribe_el_encabezado(tmp_path):
    ruta = tmp_path / "vacio.csv"
    guardar_csv(ruta, [], columnas=["ronda", "nodo"])
    assert ruta.read_text(encoding="utf-8-sig") == "ronda,nodo\n"
