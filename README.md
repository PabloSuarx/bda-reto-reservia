# Reservia · «Se nos está yendo la gente»

Es lunes por la mañana. Acabas de entrar como **ingeniero/a de datos** en **Reservia**, una app de reservas por suscripción (móvil + web, ~2.000 clientes). Dirección te recibe con una frase:

> «Se nos está yendo la gente. Quiero un informe mensual de bajas y que me lo creas tú antes de enseñármelo a mí.»

Hoy no vas a montar un clúster. Vas a construir, con infraestructura de verdad, el camino **del dato bruto a la decisión**, y a comprobar que se aguanta cuando la empresa cambia.

⏱ **Duración:** 80–100 min · 👤 individual o en parejas · 🐍 Python

---

## 0 · Arranque (5 min)

**Opción A (recomendada): GitHub Codespaces.** Botón verde **Use this template → Create a new repository** (o *Fork*), luego **Code → Codespaces → Create codespace**. Espera a que termine de construir (1-2 min): la terminal acabará mostrando `Reservia lista: …`.

**Opción B: en tu máquina** (Docker con Compose):

```bash
docker compose up -d
docker compose exec workspace bash
pip install -r requirements.txt && python -m empresa.sembrar
```

**El entorno**

| Servicio | Qué es | Cómo se llega |
|---|---|---|
| `postgres` | La base de datos de la aplicación (la «producción» de Reservia) | desde Python: `lib.conexion` |
| `storage` | Almacén de objetos compatible con S3, para el lago de datos | consola web en el puerto **9001** (usuario `reservia`, clave `reservia-secret`) |
| `workspace` | Tu terminal, con Python 3.12 y las librerías (`polars`, `psycopg`, `boto3`) | donde ejecutas todo |

**Reglas del juego**
- Trabajas en `retos/` y en los ficheros de respuestas. La carpeta `empresa/` **es la empresa, no el reto**: no la toques.
- `lib/conexion.py` ya trae lo necesario: `leer("select …")` (devuelve un DataFrame de polars), `s3()`, `subir_parquet(df, bucket, clave)` y `leer_parquet(bucket, clave)`.
- `make check` ejecuta todos los tests; `make reto N=3` solo los del reto 3. **Los tests son tu «hecho»**: cuando pasan, has acabado ese reto.

---

## Reto 1 · Conoce la base de datos (10 min)

Antes de tocar nada, mira qué hay.

1. Averigua cuántos **usuarios** hay, qué **planes** existen y la fecha del **primer evento** registrado.
2. Rellena `respuestas.json`.
3. Apunta (en un papel o en un fichero) **todo lo que te llame la atención**. Lo vas a necesitar.

Ejecuta con `python -m retos.reto1_explorar` · Tests: `make reto N=1`

<details><summary>Pista</summary>

Mira las columnas de las dos tablas, y para `eventos` también los valores distintos de `tipo` y cómo es el `payload` (un JSON en texto).
</details>

---

## Reto 2 · Ingesta: Postgres → almacén en Parquet (20 min)

Nadie hace análisis encima de la base de datos de producción. Tu primer trabajo es **sacar los datos tal cual** y guardarlos en el almacén, en un formato pensado para analizar.

Implementa `ingestar()` en `retos/reto2_ingesta.py` para que deje:

- `raw/usuarios.parquet`
- `raw/eventos.parquet`

El bucket `raw` **todavía no existe**. Créalo tú (desde la consola web o desde Python) y comprueba el resultado en la consola.

«Tal cual» significa tal cual: ni filtros ni arreglos. Eso viene después.

Tests: `make reto N=2`

<details><summary>Pista</summary>

`s3().create_bucket(Bucket="raw")` crea el bucket y `buckets()` lista los que hay. Para no romper al ejecutarlo dos veces, comprueba antes si existe.
</details>

---

## Reto 3 · Datos en los que se pueda confiar + una métrica (25 min)

Dirección quiere **el churn mensual**. Esta es la definición acordada con producto:

- **Baja**: una cancelación de la suscripción de un cliente real.
- **Base** del mes: clientes reales dados de alta *antes del día 1* del mes y que *no* se hubieran dado de baja antes de ese día.
- **Churn** del mes = bajas del mes / base del mes.

Implementa en `retos/reto3_limpiar.py`:

1. `limpiar(eventos, usuarios)`: devuelve solo los eventos en los que puedes confiar.
2. `churn_mensual(eventos, usuarios)`: una fila por mes con las columnas `mes` (`'AAAA-MM'`), `base`, `bajas` y `tasa`.

Antes de calcular nada, **desconfía de los datos**: apunta en `DEFINICION.md` qué problemas has encontrado y qué has hecho con cada uno.

Tests: `make reto N=3`

<details><summary>Pista 1</summary>

No todo evento con «cancel» en el nombre es una baja.
</details>
<details><summary>Pista 2</summary>

Si una cifra te sale demasiado redonda, demasiado alta o demasiado buena, busca por qué.
</details>

---

## Reto 4 · Un solo comando (10 min)

Si el informe depende de que te acuerdes de ejecutar cinco cosas en orden, no es un informe: es una tarde. En `retos/reto4_pipeline.py` el esqueleto ya hace la ingesta y la lectura. Completa el `TODO`:

**limpiar → comprobar → churn → guardar → informe**

- Guarda en el bucket `clean` (créalo): `eventos.parquet` y `churn_mensual.parquet`.
- Escribe `informe.md` con la tabla del churn mensual.

(`comprobar` es del reto 5; de momento no hace nada.)

Ejecuta con `python -m retos.reto4_pipeline` · Tests: `make reto N=4`

---

## Reto 5 · Llega la versión 4.0 (30 min)

Es martes. Producto avisa por el chat: *«Hemos sacado la versión 4.0 de la app. Todo bien, ¿no?»*

Para simularlo:

```bash
make release
```

Vuelve a ejecutar tu pipeline completo y **mira el informe**. Piensa en cómo reaccionaría Dirección al leerlo y en lo que tú harías si te lo creyeras.

Ahora tienes dos trabajos:

**5a · El guardián** (`retos/reto5_calidad.py`). Implementa `comprobar(eventos)`, que recibe los eventos ya limpios. Con datos sanos no hace nada; si algo no cuadra, **lanza una excepción cuyo mensaje explique qué ha pasado**. Tu pipeline debe pararse con un error claro antes que publicar un número falso.

**5b · El arreglo.** Haz que el pipeline vuelva a funcionar con la versión 4.0 sin perder el histórico anterior. Tests: `make reto N=5` y `make reto N=6`.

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
