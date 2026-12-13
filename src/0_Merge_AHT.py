#!/usr/bin/env python
# -*- coding: utf-8 -*-
#
# ---------------------------------------------------------------------------
# EN: ArcGIS Pro script tool that merges ADJACENT polygons of a Homogeneous
#     Land Areas (AHT) feature class that share the same symbol, and combines
#     the soil-unit codes (UCS) of the polygons that are joined.
#     For each polygon of the "adjacent polygons" feature class it:
#       1. selects the identical polygon in the base feature class and expands
#          the selection over touching polygons with the same symbol;
#       2. marks the adjacent polygons already handled (field PROCESADO);
#       3. stores the combined UCS values (field UCS_Final) and the object ids
#          of the group (field ID_ADYACENTES);
#       4. builds a group key (field ID_Final) and dissolves the base feature
#          class on it, saving the result as <name>_SIN_ADY.
#     Parameters: (0) feature dataset, (1) adjacent-polygons feature class,
#     (2) base feature class to merge, (3) merge field (symbol), (4) UCS field,
#     (5) name of the output feature class.
#     Note: helper fields are added to the input feature classes.
#
# ES: Herramienta de script de ArcGIS Pro que une los polígonos ADYACENTES de
#     una clase de entidad de Áreas Homogéneas de Tierras (AHT) que tienen el
#     mismo símbolo, y combina las UCS (unidades cartográficas de suelos) de los
#     polígonos que se unen.
#     Para cada polígono de la capa de "polígonos adyacentes":
#       1. selecciona el polígono idéntico en la capa base y expande la
#          selección a los polígonos colindantes con el mismo símbolo;
#       2. marca los polígonos adyacentes ya procesados (campo PROCESADO);
#       3. guarda las UCS combinadas (campo UCS_Final) y los OBJECTID del
#          grupo (campo ID_ADYACENTES);
#       4. construye una llave de grupo (campo ID_Final) y hace un Dissolve de
#          la capa base con ella, guardando el resultado como <nombre>_SIN_ADY.
#     Parámetros: (0) feature dataset, (1) feature class de polígonos
#     adyacentes, (2) feature class base a unir, (3) campo para el merge
#     (símbolo), (4) campo de UCS, (5) nombre de la capa de salida.
#     Nota: se agregan campos auxiliares a las capas de entrada.
# ---------------------------------------------------------------------------

import warnings
warnings.filterwarnings('ignore')

# Import arcpy module
import arcpy
import os
import pandas as pd
import numpy as np
import re


import unicodedata
import time

def creartabladestino(feature_insumo, GDB_input, name_salida):  # Crea tabla donde seran completados las columnas en funcion del campo simbolo
	x=arcpy.FeatureClassToFeatureClass_conversion(feature_insumo,out_path=os.path.join(GDB_input, 'AHT'),out_name=name_salida)
	return "Feature de salida creado correctamente."


#Rutas
ruta_adyacentes = r'D:\Backup\D\Desktop\TORO UNAL\IGAC\VALOR_POTENCIAL\4_ADYACENTES\\'
ruta_datos = f'{ruta_adyacentes}1_TOOLBOX\DATOS\\'


#==========GDB==========
####Este será un parámetro############
# gdb_path = ruta_datos + 'GDB_VP.gdb'
feature_dataset_path = arcpy.GetParameterAsText(0)

#==========Capa adyacentes==========
####Este será un parámetro############
# name_fc_ady = f'{name_dpto_mpio}_ADY'
# fc_adyacentes = gdb_path + f'SUELOS\\{name_fc_ady}'
fc_adyacentes = arcpy.GetParameterAsText(1)

#==========Capa a procesar==========
####Este será un parámetro############
# name_fc_fill = f'{name_dpto_mpio}_FILL'
# fc_suelo = gdb_path + f'SUELOS\\{name_fc_fill}'
fc_suelo = arcpy.GetParameterAsText(2)

start_time = time.time()

#primero verifico que los campos no existan, y si existen los elimino
fields_fc_adyacentes_primarios = [field.name for field in arcpy.ListFields(fc_adyacentes)]
if 'PROCESADO' in fields_fc_adyacentes_primarios:
	arcpy.DeleteField_management(fc_adyacentes, 'PROCESADO')

#en la capa de merge
fields_fc_suelo_primarios = [field.name for field in arcpy.ListFields(fc_suelo)]
if 'ID_ADYACENTES' in fields_fc_suelo_primarios:
	arcpy.DeleteField_management(fc_suelo, 'ID_ADYACENTES')


#==========Nombre del field a partir del cual se desea hacer el merge==========
#OJO este debe ser el mismo con que se sacó los datos de polígonos adyacentes
####Este será un parámetro############
# name_simbolo_aht = 'SIMBOLO'
name_simbolo_aht = arcpy.GetParameterAsText(3)

#==========Nombre del field de las UCS==========
####Este será un parámetro############
# name_ucs = 'UCSuelo'
name_ucs = arcpy.GetParameterAsText(4)

if 'UCS_Final' in fields_fc_suelo_primarios and name_ucs == 'UCS_Final':
	arcpy.DeleteField_management(fc_suelo, 'UCS_Final_Final')
	arcpy.AddField_management(fc_suelo, 'UCS_Final_Final', 'TEXT', field_length=2000)
	name_campo_ucs_final = 'UCS_Final_Final'
else:
	if 'UCS_Final' in fields_fc_suelo_primarios:
		arcpy.DeleteField_management(fc_suelo, 'UCS_Final')
	#Crea campo de UCS_Final############################
	arcpy.AddField_management(fc_suelo, 'UCS_Final', 'TEXT', field_length=2000)
	name_campo_ucs_final = 'UCS_Final'

print('Crea campos UCS_Final, ID_ADYACENTES, PROCESADO')
# Crea campo de Codigos_Adyacentes############################
arcpy.AddField_management(fc_suelo, 'ID_ADYACENTES', 'TEXT', field_length=2000)
arcpy.AddField_management(fc_adyacentes, 'PROCESADO', 'TEXT', field_length=300)


#Data adyacentes
fields_fc_adyacentes = [field.name for field in arcpy.ListFields(fc_adyacentes)]

fields_adyacentes_interes = ['OBJECTID', name_ucs, name_simbolo_aht,'PROCESADO']
fields_interes_procesar = ['OBJECTID', name_ucs, name_simbolo_aht,name_campo_ucs_final, 'ID_ADYACENTES']

pos_ucs_procesar = fields_interes_procesar.index(name_ucs)
pos_simbol_aht_procesar = fields_interes_procesar.index(name_simbolo_aht)
pos_ucs_final = fields_interes_procesar.index(name_campo_ucs_final)
pos_id_final = fields_interes_procesar.index('ID_ADYACENTES')

# Seleccionar el polígono en fc_adyacentes
pos_simbol_aht = fields_adyacentes_interes.index(name_simbolo_aht)
pos_procesado = fields_adyacentes_interes.index('PROCESADO')
pos_ucs = fields_adyacentes_interes.index(name_ucs)


# Crear una capa temporal para trabajar con las selecciones
arcpy.management.MakeFeatureLayer(fc_suelo, "fc_suelo_lyr")
arcpy.management.MakeFeatureLayer(fc_adyacentes, "fc_adyacentes_lyr")

# Recorrer cada polígono en fc_adyacentes
with arcpy.da.SearchCursor(fc_adyacentes, fields_adyacentes_interes) as cursor:
	for row in cursor:
	# for row in list(cursor)[:]:
		adj_oid = row[0]
		adj_simbolo_ah = row[pos_simbol_aht]
		procesado = row[pos_procesado]
		print(adj_oid)
		
		if pd.isnull(procesado) or procesado == '': # si no se ha procesado se hace la selección
			# Seleccionar el polígono en fc_adyacentes
			where_clause_adj = f"OBJECTID = {adj_oid}"
			arcpy.management.SelectLayerByAttribute("fc_adyacentes_lyr", "NEW_SELECTION", where_clause_adj)
			
			# Seleccionar el polígono correspondiente en fc_suelo
			arcpy.management.SelectLayerByLocation("fc_suelo_lyr", "ARE_IDENTICAL_TO", "fc_adyacentes_lyr", selection_type="NEW_SELECTION")
			
			# Seleccionar los polígonos colindantes incluyendo el polígono seleccionado
			arcpy.management.SelectLayerByLocation("fc_suelo_lyr", "BOUNDARY_TOUCHES", "fc_suelo_lyr", selection_type="ADD_TO_SELECTION")
			
			# Crear una capa temporal con los polígonos colindantes seleccionados
			arcpy.management.MakeFeatureLayer("fc_suelo_lyr", "fc_colindantes_lyr")
			
			# Seleccionar solo los polígonos que tienen el mismo 'SIMBOLO_AHT'
			where_clause_suelo = f"{name_simbolo_aht} = '{adj_simbolo_ah}'"
			arcpy.management.SelectLayerByAttribute("fc_colindantes_lyr", "SUBSET_SELECTION", where_clause_suelo)

			# Repetir el proceso para expandir la selección
			for i in range(10):
				if arcpy.Exists(f"fc_colindantes_lyr_{i}"):
					arcpy.management.Delete(f"fc_colindantes_lyr_{i}")
				if i==0:
					arcpy.management.SelectLayerByLocation("fc_colindantes_lyr", "BOUNDARY_TOUCHES", "fc_colindantes_lyr", selection_type="ADD_TO_SELECTION")
					arcpy.management.MakeFeatureLayer("fc_colindantes_lyr", f"fc_colindantes_lyr_{i}")
				else: 
					arcpy.management.MakeFeatureLayer(f"fc_colindantes_lyr_{i-1}", f"fc_colindantes_lyr_{i}")
					arcpy.management.SelectLayerByLocation(f"fc_colindantes_lyr_{i}", "BOUNDARY_TOUCHES", f"fc_colindantes_lyr_{i}", selection_type="ADD_TO_SELECTION")
				arcpy.management.SelectLayerByAttribute(f"fc_colindantes_lyr_{i}", "SUBSET_SELECTION", where_clause_suelo)

			arcpy.management.MakeFeatureLayer(f"fc_colindantes_lyr_{i}", "fc_colindantes_final")

			#Seleccionar en la capa de adyacentes los polígnos que ya se procesan
			arcpy.management.SelectLayerByLocation("fc_adyacentes_lyr", "WITHIN", "fc_colindantes_final", selection_type="NEW_SELECTION") 
			data_ady = []
			with arcpy.da.UpdateCursor(fc_adyacentes, ['OBJECTID','PROCESADO']) as update_cursor_ady:
				for row_adyacentes in update_cursor_ady:
					if row_adyacentes[0] in [r[0] for r in arcpy.da.SearchCursor("fc_adyacentes_lyr", ["OBJECTID"])]:
						row_adyacentes[1] = 'SI'
						update_cursor_ady.updateRow(row_adyacentes)
			# 			data_ady.append(dict(zip(fields_interes_procesar, row_adyacentes)))
			# df_data_ady = pd.DataFrame(data_ady)
			# df_filtrado_ady = df_data_ady[df_data_ady['PROCESADO'].notna()]

			arcpy.management.SelectLayerByLocation("fc_colindantes_final", "WITHIN", "fc_adyacentes_lyr", selection_type="NEW_SELECTION")

			ucs_values = set()
			id_adyacentes = set()
			with arcpy.da.SearchCursor("fc_colindantes_final", [name_ucs, 'OBJECTID']) as colindantes_cursor:
				for colindantes_row in colindantes_cursor:
					val_ucs = colindantes_row[0]
					val_objectid = colindantes_row[1]
					if val_ucs not in ucs_values: ucs_values.add(val_ucs)

					if val_objectid not in id_adyacentes: id_adyacentes.add(str(val_objectid))
			
			ucs_final_value = "/".join(sorted(ucs_values))
			id_final_ady = "/".join(sorted(id_adyacentes))
			
			
			revisa = []
			with arcpy.da.UpdateCursor(fc_suelo, fields_interes_procesar) as update_cursor:
				for update_row in update_cursor:
					if update_row[0] in [r[0] for r in arcpy.da.SearchCursor("fc_colindantes_final", ["OBJECTID"])]:
						update_row[pos_ucs_final] = ucs_final_value
						update_row[pos_id_final] = id_final_ady
						update_cursor.updateRow(update_row)
					revisa.append(dict(zip(fields_interes_procesar, update_row)))
			df_revisa = pd.DataFrame(revisa)
			df_filtrado = df_revisa[df_revisa['UCS_Final'].notna()]
		else: print(f'El polígono {adj_oid} ya fue procesado')

		arcpy.management.Delete("fc_colindantes_lyr")
		arcpy.management.Delete("fc_colindantes_final")	


#Se hace el DISSOLVE
print('Crea campo ID_Final')
if 'ID_Final' in fields_fc_suelo_primarios:
	arcpy.DeleteField_management(fc_suelo, 'ID_Final')
arcpy.AddField_management(fc_suelo, 'ID_Final', 'TEXT', field_length=2000)

fields_interes_procesar = ['OBJECTID', name_ucs, name_simbolo_aht,name_campo_ucs_final, 'ID_ADYACENTES', 'ID_Final']


pos_ucs_procesar = fields_interes_procesar.index(name_ucs)
pos_ucs_final = fields_interes_procesar.index(name_campo_ucs_final)
pos_simbol_aht_procesar = fields_interes_procesar.index(name_simbolo_aht)
pos_id = fields_interes_procesar.index('OBJECTID')
pos_id_ady = fields_interes_procesar.index('ID_ADYACENTES')
pos_id_final = fields_interes_procesar.index('ID_Final')


selected_data_final = []
with arcpy.da.UpdateCursor(fc_suelo, fields_interes_procesar) as fc_cursor:
	for row_final in fc_cursor:
		row_list = list(row_final)
		ucs_inicial = row_list[pos_ucs_procesar]
		val_ucs_final = row_list[pos_ucs_final]
		simbolo_aht = row_list[pos_simbol_aht_procesar]
		objectid = row_list[pos_id]
		id_ady = row_list[pos_id_ady]

		# print(objectid)
		
		if pd.notna(val_ucs_final): 
			row_list[pos_id_final] = f'{simbolo_aht}_{val_ucs_final}_{id_ady}'
		else:
			row_list[pos_id_final] = f'{simbolo_aht}_{objectid}'
			row_list[pos_ucs_final] = ucs_inicial

		row_final = tuple(row_list)
		fc_cursor.updateRow(row_final)
		selected_data_final.append(dict(zip(fields_interes_procesar, row_final)))

#Generar Dissolve
name_file_save = arcpy.GetParameterAsText(5)
output_dissolved_fc = feature_dataset_path +  f"\\{name_file_save}_SIN_ADY"

dissolveFields = ['ID_Final']
fields_quitar = ['OBJECTID', 'Shape', 'Shape_Length', 'Shape_Area', 'SHAPE_Length', 'SHAPE_Area']
type_quitar = ['OID', 'Geometry']
fields_capa = arcpy.ListFields(fc_suelo)

statistics_fields = [(field.name, 'FIRST') for field in fields_capa if field.name not in dissolveFields and field.name not in fields_quitar and field.type not in type_quitar]

arcpy.Dissolve_management(fc_suelo, output_dissolved_fc, dissolveFields, statistics_fields,multi_part = "MULTI_PART")


for field in statistics_fields:
    original_field = field[0]
    dissolved_field = f'FIRST_{original_field}'
    if arcpy.ListFields(output_dissolved_fc, dissolved_field):
        arcpy.management.AlterField(output_dissolved_fc, dissolved_field, original_field, original_field)


end_time = time.time()

execution_time = end_time - start_time
horas_execution = execution_time/60

arcpy.AddMessage(u"\n\nFinalizado exitosamente!\n")
arcpy.AddMessage(u"\n\nEl tiempo de ejecucion fue de {0} minutos.\n".format(horas_execution))