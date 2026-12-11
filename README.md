# HLF · Familias MEP de cielo raso (Revit 2026)

**Catálogo para ver y descargar las familias:** https://alejagoguti-cpu.github.io/HLF-familias-MEP/

Para agregar una familia: copia el .rfa en la carpeta de su especialidad dentro de `familias/`, su foto en `imagenes/producto/` y añade su ficha en `data/familias.json`.

## Familias por especialidad

| Carpeta | Especialidad | Familias |
|---|---|---|
| `familias/electrica/` | Red eléctrica | Tablero eléctrico central, breaker termomagnético, caja de paso galvanizada 4×4, tomas dobles (horizontal/vertical), interruptores triples (horizontal/vertical), toma de datos/TV, bala LED empotrada, lámpara de lectura, aplique de cabecero, lámpara de esferas del hall, TV LED 55", TV pantalla plana 47" |
| `familias/sanitaria/` | Red sanitaria | Sanitario con cisterna, desagüe de piso rectangular, lavamanos (Biar, Duravit), grifería Kohler (lavamanos, mezclador, ducha lluvia, codo de pared), desagüe clicker Kohler, sifón botella Genebre, regulación Grival, válvula de compuerta ½", registro de válvulas 130×130 |
| `familias/contraincendio/` | Red contra incendio | Rociador colgante con escudo |
| `familias/bano/` y `familias/` | Accesorios, climatización y mobiliario | Nichos, espejos, toallero, portarrollos, gancho, mesón, división de ducha, rejilla lineal, termostato, cortina, minibar, mesa de noche |

Las familias nuevas se exportaron directamente del modelo `HLF_P2-P6.rvt` con `scripts/exportar_familias_mep.py`. Las fotos se tomaron aislando una instancia en el proyecto con `scripts/fotos_producto_desde_proyecto.py`.

> Los gabinetes de alarma de incendio (Altronix) del modelo son *DirectShape*, no familias, así que no se pueden descargar como .rfa.

Familias creadas para el gemelo digital del **Hotel La Fontana – Piso 2** (`HLF_P2-P6.rvt`), modeladas según las fotos de obra y los renders de diseño. Todas se colocan **al ras del cielo raso y lo perforan**, igual que en la construcción real.

![Rociador y bala desde abajo](imagenes/rociador_y_bala_desde_abajo.png)

## Familias

| Archivo | Categoría | Qué es | Medidas |
|---|---|---|---|
| `familias/contraincendio/HLF-ROCIADOR COLGANTE ESCUDO.rfa` | Rociadores | Rociador colgante con escudo redondo blanco y tapa protectora roja-naranja con ranura (como en obra) | Escudo Ø78 mm · cuelga 58 mm · hueco en cielo Ø50 mm · niple cromado Ø27 hacia la red |
| `familias/electrica/HLF-BALA LED EMPOTRADA.rfa` | Luminarias | Bala LED empotrada: aro blanco, reflector gris escalonado hundido y lámpara al fondo | Aro Ø100 mm (2 mm bajo el cielo) · abertura Ø62 · profundidad 75 mm · hueco en cielo Ø64 mm |
| `familias/HLF-MOB ESP-03 Espejo Piso Cornisa.rfa` | Modelos genéricos | Espejo rectangular de piso a cornisa con marco negro delgado (como el render de la habitación twin), **paramétrico** | Parámetros de ejemplar: **Ancho**, **Alto**, **Altura base**, **Ancho marco**, **Fondo marco**, **Espesor espejo**; de tipo: Material marco / Material espejo. Geometría amarrada a planos de referencia (14 alineaciones, 10 cotas) |
| `familias/HLF-REJILLA LINEAL PARAMETRICA.rfa` | Terminales de aire | Rejilla lineal de lamas horizontales, **paramétrica** | Parámetros de ejemplar **Largo** y **Alto** (medida total del marco); las lamas se reparten solas |

### Cómo usarlas
- **Rociador y bala**: no son alojadas. El origen es la **cara inferior del cielo raso**: coloca en el nivel y pon *Elevación desde el nivel* = altura del cielo (ej. 2.10 m en hall/baño, 2.40 m en habitación). Luego **Modificar › Cortar geometría** (o `InstanceVoidCutUtils.AddInstanceVoidCut`) sobre el cielo para abrir el hueco. Las familias tienen activado *Cortar con vacíos al cargar*.
- **Rejilla lineal**: la familia es de cielo; para ponerla en un muro/faldón se gira −90° sobre su eje X (cara hacia el recinto). El vano en el drywall se hace con una abertura de muro del tamaño del cuello (`Largo − 57 mm` × `Alto − 57 mm`). Si cambias Largo/Alto, actualiza el vano.
- La rejilla se derivó de la familia de fabricante *L-BG (BIMobject)*: se reemplazaron las fórmulas `Listed Size A/B` por `Largo − 0.135'` / `Alto − 0.135'`. Puede mostrar avisos de "restricciones entre geometría" que vienen de la familia original y no afectan.

- **Espejo ESP-03**: no alojado; origen = centro inferior de la cara del muro, espejo hacia el frente (vista Front). Colocar en el nivel y girar para que mire al recinto. En 215: 1281 × 1955 mm, de piso a cornisa, junto a la ventana en el muro de la cabecera.

![Espejo piso-cornisa](imagenes/hab215_espejo_piso_cornisa.png)

### Materiales (con apariencia para vista Realista)
`HLF-ROCIADOR ESCUDO BLANCO`, `HLF-ROCIADOR TAPA ROJA`, `HLF-ROCIADOR CUERPO CROMO`, `HLF-ROCIADOR COPA GRIS`, `HLF-ROCIADOR RANURA OSCURA`, `HLF-BALA ARO BLANCO`, `HLF-BALA REFLECTOR GRIS`, `HLF-BALA REFLECTOR OSCURO`, `HLF-BALA LAMPARA`.

## Esquema aplicado (habitación 215, referencia para las demás)
- **Hall de entrada** (desde la puerta): rociador → bala → rejilla de retorno, como en la foto de obra.
- **Baño**: 3 balas en las posiciones del modelo de redes (ducha, sanitario, lavamanos).
- **Habitación**: 4 balas en cuadrícula 2×2 (como el render de diseño) + 1 bala sobre el bar (en el dintel del closet, h 1.95 m).
- **Faldón**: rejilla lineal horizontal entre cornisa y media caña.

![Cielo de la 215 desde abajo](imagenes/hab215_cielo_desde_abajo.png)

## Scripts (`scripts/`)
Python para Revit (ejecutados vía Horizun/pyRevit, IronPython) que generan y colocan las familias:
- `rociador_crear_familia.py`, `bala_crear_familia.py` – crean las familias desde la plantilla *Metric Generic Model*.
- `rejilla_hacer_parametrica.py` – copia la L-BG y le agrega Largo/Alto.
- `bala_colocar_con_corte.py` – coloca balas y perfora el cielo.
- `huecos_rociador_y_rejilla.py` – agrega el vacío al rociador y el vano de la rejilla.

Las rutas dentro de los scripts son las del equipo de trabajo; ajústalas antes de usarlos.
