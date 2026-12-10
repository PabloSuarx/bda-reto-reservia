# Reservia · «Se nos está yendo la gente»

🇬🇧 [English version](README.md)

Es lunes por la mañana. Acabas de entrar como **ingeniero/a de datos** en **Reservia**, una app de reservas por suscripción (móvil + web, ~2.000 clientes) con equipos repartidos por Asia, Europa y América. Te ha tocado a ti porque en Europa es por la mañana y Dirección ha visto el problema nada más empezar la jornada. Te recibe con una frase:

> «Se nos está yendo la gente. Quiero un informe mensual de bajas y que me lo creas tú antes de enseñármelo a mí.»

Hoy no vas a montar un clúster. Vas a construir, con infraestructura de verdad, el camino **del dato bruto a la decisión**, y a comprobar que se aguanta cuando la empresa cambia.

⏱ **Duración:** 80–100 min · 👤 individual o en parejas · 🐍 Python

---

## 0 · Arranque (5 min)

**Opción A (recomendada): GitHub Codespaces.** Haz **Fork → Create fork** o **Use this template → Create a new repository**. Si usas la plantilla, tu copia no trae el historial de commits: léelo en el [repo original](https://github.com/RicardoGuzmanVelasco/bda-reto-reservia/commits). Después, en tu copia, **Code → Codespaces → Create codespace**. Espera 1-2 min, hasta que veas una terminal con el prompt. **Mientras esperas:** lee el historial de commits del repo. Después, avisa en clase de que lo has hecho y de qué te ha llamado la atención.

Comprueba que el setup ha terminado. En la terminal, ejecuta:

```bash
python -m company.seed
```

- Si ves `The company is already running.` o `Reservia is ready: …`, está listo.
- Si ves `ModuleNotFoundError`, aún no ha terminado. Espera un minuto y repite. Si sigue fallando, abre la paleta de comandos (Ctrl+Shift+P o Cmd+Shift+P), ejecuta **Codespaces: View Creation Log** y avisa al profesor.

**Opción B: en tu máquina** (Docker con Compose). Haz un fork o una copia desde la plantilla, clónalo y ejecuta:

```bash
docker compose up -d
docker compose exec workspace bash
pip install -r requirements.txt && python -m company.seed
```

**Mientras Docker hace el setup:** lee el historial de commits del repo. Después, avisa en clase de que lo has hecho y de qué te ha llamado la atención.

**El entorno**

| Servicio | Qué es | Cómo se llega |
|---|---|---|
| `postgres` | La base de datos de la aplicación (la «producción» de Reservia) | desde Python: `lib.connection` |
| `storage` | Almacén de objetos compatible con S3, para el lago de datos | consola web en el puerto **9001** (usuario `reservia`, clave `reservia-secret`) |
| `workspace` | Tu terminal, con Python 3.12 y las librerías (`polars`, `psycopg`, `boto3`) | donde ejecutas todo |

**Reglas del juego**
- Trabajas en `challenges/` y en los ficheros de respuestas. La carpeta `company/` **es la empresa, no el reto**: no la toques.
- `lib/connection.py` ya trae lo necesario: `query("select …")` (devuelve un DataFrame de polars), `s3()`, `upload_parquet(df, bucket, key)` y `read_parquet(bucket, key)`.
- `make check` ejecuta todos los tests; `make challenge N=3` solo los del reto 3. **Los tests son tu «hecho»**: cuando pasan, has acabado ese reto.

---

## Reto 1 · Conoce la base de datos (10 min)

Antes de tocar nada, mira qué hay.

1. Averigua cuántos **usuarios** hay, qué **planes** existen y la fecha del **primer evento** registrado.
2. Rellena `answers.json`.
3. Apunta (en un papel o en un fichero) **todo lo que te llame la atención**. Lo vas a necesitar.

Ejecuta con `python -m challenges.challenge1_explore` · Tests: `make challenge N=1`

<details><summary>Pista</summary>

Mira las columnas de las dos tablas, y para `events` también los valores distintos de `event_type` y cómo es el `payload` (un JSON en texto).
</details>

---

## Reto 2 · Ingesta: Postgres → almacén en Parquet (20 min)

Nadie hace análisis encima de la base de datos de producción. Tu primer trabajo es **sacar los datos tal cual** y guardarlos en el almacén, en un formato pensado para analizar.

Implementa `ingest()` en `challenges/challenge2_ingest.py` para que deje:

- `raw/users.parquet`
- `raw/events.parquet`

El bucket `raw` **todavía no existe**. Créalo tú (desde la consola web o desde Python) y comprueba el resultado en la consola.

«Tal cual» significa tal cual: ni filtros ni arreglos. Eso viene después.

Tests: `make challenge N=2`

<details><summary>Pista</summary>

`s3().create_bucket(Bucket="raw")` crea el bucket y `buckets()` lista los que hay. Para no romper al ejecutarlo dos veces, comprueba antes si existe.
</details>

---

## Reto 3 · Datos en los que se pueda confiar + una métrica (25 min)

Dirección quiere **el churn mensual**. Esta es la definición acordada con producto:

- **Baja**: una cancelación de la suscripción de un cliente real.
- **Base** del mes: clientes reales dados de alta *antes del día 1* del mes y que *no* se hubieran dado de baja antes de ese día.
- **Churn** del mes = bajas del mes / base del mes.

Implementa en `challenges/challenge3_clean.py`:

1. `clean(events, users)`: devuelve solo los eventos en los que puedes confiar.
2. `monthly_churn(events, users)`: una fila por mes con las columnas `month` (`'YYYY-MM'`), `base`, `churned` y `rate`.

Antes de calcular nada, **desconfía de los datos**: apunta en `DEFINITION.md` qué problemas has encontrado y qué has hecho con cada uno.

Tests: `make challenge N=3`

<details><summary>Pista 1</summary>

No todo evento con «cancel» en el nombre es una baja.
</details>
<details><summary>Pista 2</summary>

Si una cifra te sale demasiado redonda, demasiado alta o demasiado buena, busca por qué.
</details>

---

## Reto 4 · Un solo comando (10 min)

Si el informe depende de que te acuerdes de ejecutar cinco cosas en orden, no es un informe: es una tarde. En `challenges/challenge4_pipeline.py` el esqueleto ya hace la ingesta y la lectura. Completa el `TODO`:

**limpiar → comprobar → churn → guardar → informe**

- Guarda en el bucket `clean` (créalo): `events.parquet` y `monthly_churn.parquet`.
- Escribe `report.md` con la tabla del churn mensual.

(`check` es del reto 5; de momento no hace nada.)

Ejecuta con `python -m challenges.challenge4_pipeline` · Tests: `make challenge N=4`

---

## Reto 5 · Llega la versión 4.0 (30 min)

Es martes. Producto avisa por el chat: *«Hemos sacado la versión 4.0 de la app. Todo bien, ¿no?»*

Para simularlo:

```bash
make release
```

Vuelve a ejecutar tu pipeline completo y **mira el informe**. Piensa en cómo reaccionaría Dirección al leerlo y en lo que tú harías si te lo creyeras.

Ahora tienes dos trabajos:

**5a · El guardián** (`challenges/challenge5_quality.py`). Implementa `check(events)`, que recibe los eventos ya limpios. Con datos sanos no hace nada; si algo no cuadra, **lanza una excepción cuyo mensaje explique qué ha pasado**. Tu pipeline debe pararse con un error claro antes que publicar un número falso.

**5b · El arreglo.** Haz que el pipeline vuelva a funcionar con la versión 4.0 sin perder el histórico anterior. Tests: `make challenge N=5` y `make challenge N=6`.

<details><summary>Pista</summary>

Compara los datos de antes y después del 1 de diciembre. ¿Qué ha cambiado exactamente? Y para el guardián: ¿qué podría vigilar que hoy te habría avisado, sin dar falsas alarmas con los datos anteriores?
</details>

---

## Cierre (5 min, en voz alta)

1. ¿Cuál fue el problema que **tú solo no habrías visto** sin el guardián?
2. ¿Qué parte de todo esto habría bastado con una hoja de cálculo? ¿Cuál no?
3. ¿Qué decisión puede tomar Dirección con vuestro informe… y con qué confianza?
4. ¿Hay gente que se va **sin cancelar**? ¿Cómo la medirías?

`make reset` deja la empresa como el primer día si quieres repetir.
