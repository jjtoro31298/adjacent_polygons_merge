# AHT Agrology – Adjacent Polygons Merge
**Merging of adjacent polygons with the same symbol and combination of their soil-unit codes (ArcGIS Pro / Python)**
**Unión de polígonos adyacentes con el mismo símbolo y combinación de sus códigos de unidad de suelo (ArcGIS Pro / Python)**

---

## 🇬🇧 English

### Overview
A land-survey layer often contains neighbouring polygons that share the same symbol but were drawn or stored separately. For the final product they should become a single polygon, while keeping the information of the soil-unit codes (UCS) that each original polygon carried.

This ArcGIS Pro script tool finds those groups of touching polygons with the same symbol, combines their UCS values and dissolves them into one polygon per group.

### How it works
1. Helper fields are created (`UCS_Final`, `ID_ADYACENTES` in the base layer; `PROCESADO` in the adjacent-polygons layer). If they already exist from a previous run, they are deleted first.
2. For each not-yet-processed polygon of the adjacent-polygons layer, the tool selects the identical polygon in the base layer and adds the polygons that touch it.
3. That selection is expanded iteratively over touching polygons, keeping only those with the same symbol, so that chains of neighbours are captured.
4. The adjacent polygons included in the group are flagged as processed (`PROCESADO`), so they are not handled twice.
5. For each group, the UCS values are combined (sorted, separated by `/`) into `UCS_Final`, and the object ids of the group are stored in `ID_ADYACENTES`.
6. A group key `ID_Final` is built (symbol + combined UCS + ids for grouped polygons, symbol + object id for the rest).
7. The base layer is dissolved on `ID_Final`, keeping the first value of every other field, and the original field names are restored.

### Parameters
| # | Parameter | Description |
|---|-----------|-------------|
| 0 | Feature dataset | Where the layers are stored and where the result is saved |
| 1 | Adjacent-polygons feature class | Output of the adjacent-polygons tool, generated from the base layer |
| 2 | Base feature class | Layer on which the merge is done (the same one used to get the adjacent polygons) |
| 3 | Merge field | Field whose equal values define which polygons are merged (e.g. the symbol); must be the same field used to get the adjacent polygons |
| 4 | UCS field | Field with the soil-unit codes of the base layer |
| 5 | Output name | Name for the resulting layer (the suffix `_SIN_ADY` is added) |

### Output
A feature class `<name>_SIN_ADY` in the feature dataset, with the adjacent polygons merged. A visual check of the result is recommended after each run.

### Repository structure
```
├── src/
│   └── 0_Merge_AHT.py   # ArcGIS Pro script tool
├── requirements.txt
├── .gitignore
└── README.md
```

### Requirements and usage
- ArcGIS Pro (provides `arcpy`, `pandas` and `numpy`).
- The adjacent-polygons feature class, generated beforehand by a separate adjacent-polygons tool that is **not** part of this repository.
- Add `src/0_Merge_AHT.py` as a script tool in a toolbox with the six parameters above and run it from ArcGIS Pro.
- Note: helper fields are added to the input feature classes, so work on a copy of the data.

### Data availability
The geodatabases and feature classes are **not included**: they are restricted-use and/or very large. The expected inputs are described above.

### Notes
- Developed for the Agrology Subdirectorate workflow.
- Author: **Juan José Toro Yepes** · juantoro31296@gmail.com

---

## 🇪🇸 Español

### Descripción general
Una capa de levantamiento de tierras suele tener polígonos vecinos con el mismo símbolo que fueron dibujados o almacenados por separado. Para el producto final deben convertirse en un solo polígono, conservando la información de las unidades cartográficas de suelo (UCS) que traía cada polígono original.

Esta herramienta de script de ArcGIS Pro encuentra esos grupos de polígonos colindantes con el mismo símbolo, combina sus UCS y los une en un solo polígono por grupo.

### Cómo funciona
1. Se crean campos auxiliares (`UCS_Final` e `ID_ADYACENTES` en la capa base; `PROCESADO` en la capa de polígonos adyacentes). Si ya existen de una ejecución anterior, se eliminan primero.
2. Para cada polígono de la capa de adyacentes que aún no ha sido procesado, se selecciona el polígono idéntico en la capa base y se agregan los polígonos que lo tocan.
3. Esa selección se expande de forma iterativa sobre los polígonos colindantes, conservando solo los que tienen el mismo símbolo, para capturar cadenas de vecinos.
4. Los polígonos adyacentes incluidos en el grupo se marcan como procesados (`PROCESADO`) para no tratarlos dos veces.
5. Para cada grupo, las UCS se combinan (ordenadas y separadas por `/`) en `UCS_Final`, y los OBJECTID del grupo se guardan en `ID_ADYACENTES`.
6. Se construye una llave de grupo `ID_Final` (símbolo + UCS combinadas + ids para los polígonos agrupados, símbolo + OBJECTID para el resto).
7. La capa base se disuelve por `ID_Final`, conservando el primer valor de los demás campos, y se restauran los nombres originales de los campos.

### Parámetros
| # | Parámetro | Descripción |
|---|-----------|-------------|
| 0 | Feature dataset | Donde están las capas y donde se guarda el resultado |
| 1 | Feature class de adyacentes | Resultado de la herramienta de polígonos adyacentes, generado a partir de la capa base |
| 2 | Feature class base | Capa sobre la que se hace el merge (la misma con la que se obtuvieron los adyacentes) |
| 3 | Campo para el merge | Campo cuyos valores iguales definen qué polígonos se unen (por ejemplo, el símbolo); debe ser el mismo con el que se obtuvieron los adyacentes |
| 4 | Campo de UCS | Campo con las unidades cartográficas de suelo de la capa base |
| 5 | Nombre de salida | Nombre de la capa resultante (se agrega el sufijo `_SIN_ADY`) |

### Resultados
Una clase de entidad `<nombre>_SIN_ADY` en el feature dataset, con los polígonos adyacentes unidos. Se recomienda una verificación visual del resultado después de cada ejecución.

### Estructura del repositorio
```
├── src/
│   └── 0_Merge_AHT.py   # herramienta de script de ArcGIS Pro
├── requirements.txt
├── .gitignore
└── README.md
```

### Requisitos y uso
- ArcGIS Pro (incluye `arcpy`, `pandas` y `numpy`).
- La clase de entidad de polígonos adyacentes, generada antes con una herramienta aparte de polígonos adyacentes que **no** hace parte de este repositorio.
- Agregar `src/0_Merge_AHT.py` como herramienta de script en una toolbox con los seis parámetros anteriores y ejecutarla desde ArcGIS Pro.
- Nota: se agregan campos auxiliares a las capas de entrada, por lo que conviene trabajar sobre una copia de los datos.

### Disponibilidad de datos
Las geodatabases y clases de entidad **no se incluyen**: son de uso restringido y/o muy pesadas. Las entradas esperadas están descritas arriba.

### Notas
- Desarrollada para el flujo de trabajo de la Subdirección de Agrología.
- Autor: **Juan José Toro Yepes** · juantoro31296@gmail.com
