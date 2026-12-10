"""Deja la base de datos de la empresa como estaba hasta final de noviembre."""
from __future__ import annotations

import json
import sys
import time

import psycopg

from empresa.generador import PUBLICACION, generar
from lib.conexion import pg

ESQUEMA = """
create table if not exists usuarios (
    id    int primary key,
    email text not null,
    plan  text not null,
    alta  date not null
);
create table if not exists eventos (
    id         bigserial primary key,
    usuario_id int not null references usuarios(id),
    tipo       text not null,
    ts         timestamptz not null,
    payload    jsonb not null
);
"""


def conectar(intentos: int = 30):
    for _ in range(intentos):
        try:
            return pg()
        except psycopg.OperationalError:
            time.sleep(2)
    raise SystemExit("No consigo conectar con Postgres.")


def insertar_eventos(con, eventos) -> None:
    with con.cursor() as cur, cur.copy("copy eventos (usuario_id, tipo, ts, payload) from stdin") as copia:
        for ts, uid, tipo, payload in eventos:
            copia.write_row((uid, tipo, ts, json.dumps(payload)))


def main() -> None:
    con = conectar()
    if "--reset" in sys.argv:
        con.execute("drop table if exists eventos; drop table if exists usuarios;")
    con.execute(ESQUEMA)
    if con.execute("select count(*) from usuarios").fetchone()[0]:
        print("La empresa ya está en marcha. (make reset para empezar de cero)")
        return
    usuarios, eventos = generar()
    with con.cursor() as cur:
        cur.executemany("insert into usuarios values (%s, %s, %s, %s)", usuarios)
    insertar_eventos(con, [e for e in eventos if e[0] < PUBLICACION])
    con.commit()
    print(f"Reservia lista: {len(usuarios)} usuarios y datos hasta el 30 de noviembre.")


if __name__ == "__main__":
    main()
