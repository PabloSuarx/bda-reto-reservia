"""Producto publica la versión 4.0.0 de la app: llegan los eventos de diciembre."""
from __future__ import annotations

from empresa.generador import PUBLICACION, generar
from empresa.sembrar import conectar, insertar_eventos


def main() -> None:
    con = conectar()
    ya = con.execute("select count(*) from eventos where ts >= %s", (PUBLICACION,)).fetchone()[0]
    if ya:
        print("La versión 4.0.0 ya está publicada.")
        return
    _, eventos = generar()
    nuevos = [e for e in eventos if e[0] >= PUBLICACION]
    insertar_eventos(con, nuevos)
    con.commit()
    print(f"Versión 4.0.0 publicada. Han llegado {len(nuevos)} eventos nuevos.")


if __name__ == "__main__":
    main()
