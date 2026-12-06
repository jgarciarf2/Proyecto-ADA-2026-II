"""Logs de experimentos.casos (issue #58): log general, log.txt por caso y errores que no detienen la ejecución."""
import argparse
import glob
import os
import shutil

from experimentos.casos import _ejecutar
from experimentos.comun import RAIZ
from experimentos.registro import encabezado, log_general

CASO = os.path.join(RAIZ, "casos", "propios", "propio_01_basico.json")


def _opciones(rutas):
    return argparse.Namespace(rutas=rutas, sin_optimo=False, seleccion="ganancia", variante="base",
                              probabilidad_falla=0.0, semilla_fallas=0, alpha=0.5, generar_ejemplos=False)


def test_log_general_y_por_caso_con_un_archivo_malo(tmp_path, capsys):
    entrada, salida = tmp_path / "entrada", tmp_path / "salida"
    entrada.mkdir()
    shutil.copy(CASO, entrada / "bueno.json")
    (entrada / "malo.json").write_text('{"parametros": ', encoding="utf-8")
    a = _opciones([str(entrada)])
    cabecera = encabezado(f"python -m experimentos.casos {entrada}", vars(a))
    with log_general(str(salida), cabecera) as ruta:
        _ejecutar(a, str(salida), [], cabecera)

    general = open(ruta, encoding="utf-8").read()
    assert general.startswith("Fecha:") and "Versión:" in general
    assert "malo.json: no se pudo leer" in general          # el error queda registrado...
    assert "cumple" in general                              # ...y el caso bueno igual se resuelve

    logs = glob.glob(str(salida / "*" / "log.txt"))
    assert len(logs) == 1                                   # una carpeta, la del caso bueno
    por_caso = open(logs[0], encoding="utf-8").read()
    assert "Archivo:  bueno.json" in por_caso and "ronda 1" in por_caso
    assert "malo.json" not in por_caso                      # solo las líneas de su caso
    assert "ronda 1" in capsys.readouterr().out             # la consola sigue mostrando lo mismo
    assert os.path.exists(os.path.join(os.path.dirname(logs[0]), "resultado.json"))
