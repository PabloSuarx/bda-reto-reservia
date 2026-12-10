"""Simulador de Reservia. No es parte del reto: es "la empresa"."""
from __future__ import annotations

import random
import uuid
from datetime import date, datetime, timedelta, timezone

UTC = timezone.utc
INICIO = date(2026, 9, 1)
FIN = date(2026, 12, 31)
PUBLICACION = datetime(2026, 12, 1, tzinfo=UTC)  # sale la versión 4.0.0
N_USUARIOS, N_QA = 2000, 30
PLANES = ["basico", "plus", "premium"]
MOTIVOS = ["precio", "no_lo_uso", "otra_app", "mudanza"]
RIESGO_DIARIO = 1 - (1 - 0.06) ** (1 / 30)


def generar():
    rng = random.Random(42)
    usuarios, eventos = [], []

    def evento(uid, dia, tipo, motivo=None):
        ts = datetime(dia.year, dia.month, dia.day, tzinfo=UTC) + timedelta(seconds=rng.randrange(86400))
        nueva = ts >= PUBLICACION
        payload = {
            "event_id": str(uuid.UUID(int=rng.getrandbits(128), version=4)),
            "app_version": "4.0.0" if nueva else "3.8.2",
        }
        if tipo == "suscripcion_cancelada":
            if nueva:
                tipo = "subscription_cancelled"
                payload["reason"] = motivo
            else:
                payload["motivo"] = motivo
        fila = (ts, uid, tipo, payload)
        eventos.append(fila)
        if rng.random() < 0.04:  # el cliente reintenta y llega dos veces
            eventos.append(fila)

    dias = [INICIO + timedelta(days=i) for i in range((FIN - INICIO).days + 1)]
    for uid in range(1, N_USUARIOS + 1):
        if uid <= N_QA:
            email, plan, alta = f"qa{uid:02d}@reservia.test", "premium", date(2026, 1, 15)
        else:
            email = f"cliente{uid}@mail.example"
            plan = rng.choices(PLANES, [5, 3, 2])[0]
            if rng.random() < 0.88:
                alta = date(2026, 3, 1) + timedelta(days=rng.randrange(180))
            else:
                alta = INICIO + timedelta(days=rng.randrange(91))
        usuarios.append((uid, email, plan, alta))

        activo = True
        for d in dias:
            if d < alta or not activo:
                continue
            if d == alta and uid > N_QA:
                evento(uid, d, "suscripcion_alta")
            if uid <= N_QA:  # pruebas automáticas del equipo de QA
                for _ in range(rng.randrange(0, 12)):
                    evento(uid, d, "reserva_creada")
                if rng.random() < 0.10:
                    evento(uid, d, "suscripcion_cancelada", rng.choice(MOTIVOS))
                continue
            if rng.random() < 0.12:
                evento(uid, d, "reserva_creada")
            if rng.random() < 0.03:
                evento(uid, d, "reserva_cancelada")
            if rng.random() < RIESGO_DIARIO:
                activo = False
                if rng.random() < 0.7:
                    evento(uid, d, "suscripcion_cancelada", rng.choice(MOTIVOS))
                # el 30 % restante se va sin cancelar: simplemente deja de venir
    eventos.sort(key=lambda e: e[0])
    return usuarios, eventos
