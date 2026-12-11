# -*- coding: utf-8 -*-
"""
Created on Wed May 14 20:54:00 2025

@autores:
    Blas Da Silva - 45.751.414
    Mauro Nohara - 94.482.687
    Joaquín Zubiri - 35.969.999
    
    Laboratorio de Datos (Turjanski)
"""
    
#%%
#Importamos librerias
import pandas as pd
import numpy as np
import duckdb as dd
import matplotlib.pyplot as plt
#%%
#Importamos los datasets que utilizaremos para resolver el trabajo
#Padrón de Bibliotecas Populares
bibliotecas = pd.read_csv("bibliotecas-populares.csv", dtype={"id_departamento":str, "id_provincia":str})
#%%
#Padrón Oficial de Establecimientos Educativos del año 2022
establecimientos_educativos = pd.read_excel("2022_padron_oficial_establecimientos_educativos.xlsx", skiprows=6, dtype=str)
#%%
#Padron poblacional, estructurado por edad
poblacion = pd.read_excel("padron_poblacion.xlsX", skiprows=11)
#%% Filtro de las columnas con las que vamos a trabajar en BP
Bibliotecas_Populares = bibliotecas[['nro_conabip','nombre','mail','fecha_fundacion','id_departamento']]
#%% Filtro de las columnas con las que vamos a trabajar en EE
ee_filtrado = establecimientos_educativos[['Cueanexo', 'Nombre', 'Código de localidad','Localidad','Departamento']]

#%%
#-----------------------------------TABLA DEPARTAMENTO---------------------------------------------------------
df = pd.read_excel("padron_poblacion.xlsX", sheet_name= 'Output', skiprows= 12, usecols="B:C")
#%%
areas = []
nombre_dpto = []

for i, row in df.iterrows():
    texto = str(row[0])

    if texto.startswith("AREA #"):
        for area in texto.split():
            if area.isdigit():
                areas.append(area)
                break
            
    if texto.startswith("AREA #"):
        nombre_dpto.append(row[1])

    
    if texto == 'RESUMEN':
        break
    
#%%
#DF ID y Nombre para cada área
df_depto = pd.DataFrame({"id":areas,"Nombre":nombre_dpto})

#Ahora agrupamos todos los resultados de las comunas en CIUDAD DE BUENOS AIRES con código 02000
#y corregimos los ID de Río Grande y Ushuaia
consultaSQL = """
                SELECT id, Nombre
                FROM df_depto
                WHERE Nombre NOT LIKE 'Comuna%'
                    AND Nombre NOT LIKE 'Ushuaia'
                    AND Nombre NOT LIKE 'Río Grande'
            UNION ALL
                SELECT '02000', 'Ciudad Autónoma de Buenos Aires'
            UNION ALL
                SELECT '94007', 'Río Grande'
            UNION ALL
                SELECT '94014', 'Ushuaia'                
              """

df_depto = dd.sql(consultaSQL).df()
#%%
consultaSQL = """
                            SELECT DISTINCT df_depto.*, bibliotecas.provincia AS Provincia
                            FROM df_depto
                            LEFT JOIN bibliotecas
                            ON LEFT(df_depto.id,2) = id_provincia
                        """
Departamentos = dd.sql(consultaSQL).df() #DF final de DEPARTAMENTOS
#%%-------------------------TABLA ESTABLECIMIENTOS EDUCATIVOS-------------------------------
#Remplazo en la columna Codigo de localidad los valores que tenia por los primeros 5 caracteres del valor
consultaSQL = """
                SELECT Cueanexo, Nombre, LEFT("Código de localidad",5) AS id_departamento, Localidad, Departamento
                FROM ee_filtrado
                """
ee_filtrado = dd.sql(consultaSQL).df()
#%%Reemplazo de ID de CIUDAD DE BUENOS AIRES
ee_filtrado['id_departamento'] = ee_filtrado['id_departamento'].replace(r'^021.*', '02000', regex=True)
#%%Selección final de las columnas para DF
consultaSQL = """
                    SELECT DISTINCT Cueanexo, ee_filtrado.Nombre, id_departamento
                    FROM ee_filtrado
                    """
#DF final de ESTABLECIMIENTOS EDUCATIVOS
Establecimientos_Educativos = dd.sql(consultaSQL).df() 

#%%-------------------------------------TABLA COMÚN-----------------------------------------
  
consultaSQL = """
                SELECT Cueanexo, REPLACE("Nivel inicial - Jardín maternal", '1', 'Nivel inicial - Jardín maternal')  AS 'Nivel Educativo'
                FROM establecimientos_educativos
                WHERE "Nivel inicial - Jardín maternal" == '1'
            
            UNION ALL
                SELECT Cueanexo, REPLACE("Nivel inicial - Jardín de infantes", '1', 'Nivel inicial - Jardín de infantes')  AS 'Nivel Educativo'
                FROM establecimientos_educativos
                WHERE "Nivel inicial - Jardín de infantes" == '1'
                
            UNION ALL
                SELECT Cueanexo, REPLACE(Primario, '1', 'Primario') AS 'Nivel Educativo'
                FROM establecimientos_educativos
                WHERE Primario == '1'   
                
            UNION ALL
                SELECT Cueanexo, REPLACE(Secundario, '1', 'Secundario') AS 'Nivel Educativo'
                FROM establecimientos_educativos
                WHERE Secundario == '1'
                
            UNION ALL
                SELECT Cueanexo, REPLACE("Secundario - INET", '1', 'Secundario - INET') AS 'Nivel Educativo'
                FROM establecimientos_educativos
                WHERE "Secundario - INET" == '1'
                
            UNION ALL
                SELECT Cueanexo, REPLACE(SNU, '1', 'SNU') AS 'Nivel Educativo'
                FROM establecimientos_educativos
                WHERE SNU == '1'
                
            UNION ALL
                SELECT Cueanexo, REPLACE("SNU - INET", '1', 'SNU - INET') AS 'Nivel Educativo'
                FROM establecimientos_educativos
                WHERE "SNU - INET" == '1'
            """
            
Comun = dd.sql(consultaSQL).df() #DF final tabla COMÚN

#%%------------------------------------TABLA POBLACIÓN--------------------------------------
# Función para seleccionar como corresponde la información de la tabla
def depuradorDeTablaPoblacion(nombreDataframe):
    distancia = 2 #Esto es para que no falle el caso base.
    poblacion = pd.DataFrame()
    for i in range (0, 56597, 1): #Recorro la primera columna
        celda = str(nombreDataframe.iloc[i, 0]) 
        if "Total" in celda: #Si se encuentra con un "Total", utiliza distancia para saber cuanto avanzó, y con ello sacamos la cantidad de filas.
            codigoDeAreaDepurado = (nombreDataframe.iloc[i-distancia+2, 0]).split("#")[-1].strip() #Saco lo que sobra del String vinculado al área.
            columnaArea = pd.DataFrame({'Código de localidad': [codigoDeAreaDepurado] * (distancia-5)}) 
            matrizEdades = (nombreDataframe.iloc[i-distancia+5:i, 0:2]).reset_index(drop=True)
            poblacion = pd.concat([poblacion, pd.concat([columnaArea, matrizEdades], axis=1)], ignore_index=True) #Agrego debajo de todo que ya tenía.
            distancia = 0
        distancia += 1
    poblacion.columns = list(poblacion.columns[0:1]) + ["Edad", "Casos"]
    return poblacion

Poblacion_Final = depuradorDeTablaPoblacion(df)


#%% Reemplazamos de los códigos de las Comunas de CIUDAD DE BUENOS AIRES por 02000

Poblacion_Final['Código de localidad'] = Poblacion_Final['Código de localidad'].replace(r'^02.*', '02000', regex=True)
Poblacion_Final['Código de localidad'] = Poblacion_Final['Código de localidad'].replace(r'94008', '94007', regex=True)
Poblacion_Final['Código de localidad'] = Poblacion_Final['Código de localidad'].replace(r'94015', '94014', regex=True)
#%% Armado final del DF agrupando todos los resultados de las comunas

consultaSQL =           """
                            SELECT "Código de localidad" AS id_departamento, Edad, Casos
                            FROM Poblacion_Final
                            WHERE "Código de localidad" NOT LIKE '02%'
                        UNION ALL
                            SELECT "Código de localidad", Edad, SUM(Casos) AS Casos
                            FROM Poblacion_Final
                            WHERE "Código de localidad" LIKE '02%' 
                            GROUP BY "Código de localidad", Edad
                        """
Poblacion_Final = dd.sql(consultaSQL).df() #DF Final Poblacion

#%%
#Export de archivos
Bibliotecas_Populares.to_csv('Biblioteca_Popular.csv', index=False)
Establecimientos_Educativos.to_csv('Establecimiento_Educativo.csv', index=False)
Comun.to_csv('Comun.csv', index=False)
Departamentos.to_csv('Departamento.csv', index=False)
Poblacion_Final.to_csv('Poblacion.csv', index=False)
#%%
del area, areas, bibliotecas, Bibliotecas_Populares, Comun, consultaSQL, Departamentos, df, df_depto, ee_filtrado, establecimientos_educativos, Establecimientos_Educativos, i, nombre_dpto, poblacion, Poblacion_Final, row, texto

#%%---------------------ANÁLISIS DE DATOS: CONSULTAS SQL------------------------------------

#Consulta I
#Para cada departamento informar la provincia, el nombre del departamento, 
#la cantidad de EE de cada nivel educativo, considerando solamente la modalidad común, 
# y la cantidad de habitantes por edad según los niveles educativos. El orden del reporte 
# debe ser alfabético por provincia y dentro de las provincias, descendente 
# por cantidad de escuelas primarias

#%%
#%%
#Me armo una tabla donde me junte los establecimientos con los departamentos (id_departamentos)
consultaSQL = """
                SELECT C.Cueanexo, C."Nivel Educativo" , ee.id_departamento
                FROM Comun.csv AS C
                LEFT JOIN Establecimiento_Educativo.csv AS ee
                ON C.Cueanexo = ee.Cueanexo
              """
establecimientos_comun = dd.sql(consultaSQL).df()
#%%
#Cantidades de personas por cada rango de edad
##A SQL LAS COLUMNAS SEPARADAS ESCRIBIRLAS CON "" (DOBLE)
consultaSQL = """
                SELECT id_departamento, SUM(Casos) as Poblacion_jardin
                FROM Poblacion.csv
                WHERE Edad IN ('3','4', '5')
                GROUP BY id_departamento
              """
poblacion_jardin = dd.sql(consultaSQL).df()
#%%
consultaSQL = """
                SELECT id_departamento, SUM(Casos) as Poblacion_primaria
                FROM Poblacion.csv
                WHERE Edad IN ('6','7', '8', '9', '10', '11', '12')
                GROUP BY id_departamento
              """
poblacion_primaria = dd.sql(consultaSQL).df()
#%%
consultaSQL = """
                SELECT id_departamento, SUM(Casos) as Poblacion_secundaria
                FROM Poblacion.csv
                WHERE Edad IN ('13','14','15','16','17','18')
                GROUP BY id_departamento
              """
poblacion_secundaria = dd.sql(consultaSQL).df()
#%%
consultaSQL = """
                SELECT Cueanexo, COUNT("Nivel Educativo") AS Jardines
                FROM Comun.csv
                WHERE "Nivel Educativo" = 'Nivel inicial - Jardín de infantes'
                GROUP BY Cueanexo
              """
cantidad_jardines_por_establecimientos = dd.sql(consultaSQL).df()
#%%
#---------------------------------------------------------------
#Cantidad de jardines por departamentos
consultaSQL = """
                SELECT COUNT("Nivel Educativo") AS Jardines, id_departamento
                FROM establecimientos_comun
                WHERE "Nivel Educativo" = 'Nivel inicial - Jardín de infantes'
                GROUP BY id_departamento
              """
cantidad_jardines_por_departamentos = dd.sql(consultaSQL).df()
#%%
#
consultaSQL = """
                SELECT COUNT("Nivel Educativo") AS Primarios, id_departamento
                FROM establecimientos_comun
                WHERE "Nivel Educativo" ='Primario'
                GROUP BY id_departamento
              """
cantidad_primarios_por_departamentos = dd.sql(consultaSQL).df()
#%%
consultaSQL = """
                SELECT COUNT("Nivel Educativo") AS Secundarios, id_departamento
                FROM establecimientos_comun
                WHERE "Nivel Educativo" IN ('Secundario', 'Secundario - INET')
                GROUP BY id_departamento
              """
cantidad_secundarios_por_departamentos = dd.sql(consultaSQL).df()
#%%
#UNO TODAS LAS COLUMNAS

consultaSQL = """
                SELECT d.provincia AS Provincia, d.Nombre AS Departamento, cjpd."Jardines", pj."Poblacion_jardin", cppd."Primarios" AS Primarias, pp."Poblacion_primaria", cspd."Secundarios", ps."Poblacion_secundaria"      
                FROM poblacion_jardin AS  pj
                LEFT JOIN poblacion_primaria AS pp
                ON pj.id_departamento = pp.id_departamento
                LEFT JOIN "poblacion_secundaria" AS ps
                ON pj.id_departamento = pS.id_departamento
                LEFT JOIN cantidad_jardines_por_departamentos AS cjpd
                ON pj.id_departamento = cjpd."id_departamento"
                LEFT JOIN cantidad_primarios_por_departamentos AS cppd
                ON pj.id_departamento = cppd."id_departamento"
                LEFT JOIN cantidad_secundarios_por_departamentos AS cspd
                ON pj.id_departamento = cspd."id_departamento"
                RIGHT JOIN Departamento.csv AS d
                ON pj.id_departamento = d."id"
                ORDER BY d.provincia ASC, cppd."Primarios" DESC
              """
Resultado_Consulta_I= dd.sql(consultaSQL).df()

#%% CONSULTA II
consultaSQL =           """
                            SELECT Provincia, d.Nombre AS Departamento, CAST(substring(CAST(fecha_fundacion AS VARCHAR), 1, 4) AS INTEGER) AS Año_De_Fundacion
                            FROM Departamento.csv AS d
                            INNER JOIN Biblioteca_Popular.csv AS b
                            ON d.id = b.id_departamento
                            WHERE "Año_De_Fundacion" >= 1950
                        """
CantDeBibliotecasFundadasDesde1950 = dd.sql(consultaSQL).df()

# Ya con las bibliotecas filtradas, hago el recuento.                     
                        
consultaSQL =           """
                            SELECT Provincia, Departamento, COUNT (*) AS Bibliotecas_Fundadas_Desde_El_50
                            FROM CantDeBibliotecasFundadasDesde1950
                            GROUP BY Provincia, Departamento
                            ORDER BY Provincia, Bibliotecas_Fundadas_Desde_El_50 DESC;
                        """

Resultado_Consulta_II = dd.sql(consultaSQL).df()

#%% CONSULTA III
consultaSQL = """
                SELECT DISTINCT ee.Cueanexo, id_departamento
                FROM Establecimiento_Educativo.csv AS ee
                INNER JOIN Comun.csv AS c
                ON ee.Cueanexo == c.Cueanexo
              """
ComunesConIdDPTO = dd.sql(consultaSQL).df()

consultaSQL = """
                SELECT DISTINCT id, d.Provincia, d.Nombre AS Departamento, COUNT(ee.Cueanexo) AS Cant_EE
                FROM Departamento.csv AS d
                LEFT JOIN ComunesConIdDPTO AS ee
                    ON  d.id == ee.id_departamento
                GROUP BY Provincia, Departamento, id
              """
EECporDPTO = dd.sql(consultaSQL).df()

consultaSQL = """
                    SELECT DISTINCT id, d.Provincia, d.Nombre AS Departamento, COUNT(b.nro_conabip) AS Cant_BP
                    FROM Departamento.csv AS d
                    LEFT JOIN Biblioteca_Popular.csv AS b
                        ON  d.id == b.id_departamento
                    GROUP BY Provincia, Departamento, id
                    """

BPporDPTO = dd.sql(consultaSQL).df()
                
consultaSQL = """
                SELECT DISTINCT id_departamento AS id, SUM(Casos) AS Poblacion
                FROM Poblacion.csv
                GROUP BY id
              """
PoblacionPorDPTO = dd.sql(consultaSQL).df()

consultaSQL = """
                SELECT DISTINCT b.Provincia, b.Departamento, Cant_EE, Cant_BP, Poblacion
                FROM BPporDPTO AS b
                LEFT JOIN EECporDPTO AS ee
                    ON b.id = ee.id
                LEFT JOIN PoblacionPorDPTO AS p
                    ON b.id = p.id
                GROUP BY b.Provincia, b.Departamento, Cant_EE, Cant_BP, Poblacion
                ORDER BY Cant_EE DESC, Cant_BP DESC, b.Provincia ASC, b.Departamento ASC
              """
Resultado_Consulta_III = dd.sql(consultaSQL).df()

#%% Consulta IV

# Primero depuramos los dominios.
consultaSQL = """
    SELECT nro_conabip, id_departamento,
    SUBSTRING(
        mail,
        INSTR(mail, '@') + 1,
        INSTR(SUBSTRING(mail, INSTR(mail, '@') + 1), '.') - 1
    ) AS Dominio
    FROM Biblioteca_Popular.csv
"""
DominiosPorBiblioteca = dd.sql(consultaSQL).df()

# Contamos los dominios de cada departamento.
consultaSQL = """
    SELECT id_departamento, Dominio, COUNT (*) AS CantPorDepartamento
    FROM DominiosPorBiblioteca
    WHERE Dominio IS NOT NULL
    GROUP BY id_departamento, Dominio;
"""
DominiosPorBiblioteca = dd.sql(consultaSQL).df()

#Nos quedamos con los máximos.
consultaSQL = """
    SELECT D.id_departamento, D.Dominio
    FROM DominiosPorBiblioteca D
    JOIN (
        SELECT id_departamento, MAX(CantPorDepartamento) AS max_cant
        FROM DominiosPorBiblioteca
        GROUP BY id_departamento
        ) maximos
    ON D.id_departamento = maximos.id_departamento
    AND D.CantPorDepartamento = maximos.max_cant;
"""
DominiosPorBiblioteca = dd.sql(consultaSQL).df()

#Armamos la tabla final.
consultaSQL = """
                SELECT DISTINCT d.Provincia, d.Nombre AS Departamento, dom.dominio AS 'Dominio más frecuente en BP'
                FROM Departamento.csv AS d
                INNER JOIN DominiosPorBiblioteca AS dom
                ON id = id_departamento
                ORDER BY Provincia, Departamento
              """
Resultado_Consulta_IV = dd.sql(consultaSQL).df()

#%%------------------------------------VISUALIZACIONES--------------------------------------
#Visualización I
# Primero necesito el total de BP por provincias. Aprovecho la de BP por departamentos y extraigo la información de ahí.

consultaSQL =           """
                SELECT REPLACE(Provincia, 'Ciudad Autónoma de Buenos Aires', 'CABA') AS Provincia, SUM(Cant_BP) AS Total_BP
                FROM Resultado_Consulta_III
                GROUP BY Provincia
                ORDER BY Total_BP DESC;
                        """
Tabla_Visualizacion_I = dd.sql(consultaSQL).df()

# Genera el grafico de barras.
fig, GraficoI = plt.subplots ()
GraficoI.barh(Tabla_Visualizacion_I['Provincia'], Tabla_Visualizacion_I['Total_BP'], height = 0.7, zorder = 3)
GraficoI.invert_yaxis()
GraficoI.tick_params(axis = 'y', length = 0)

# Le pongo título
GraficoI.set_title('Bibliotecas públicas por jurisdicción')

# Mejoras de legibilidad. Primero los intervalos.
max_x = Tabla_Visualizacion_I['Total_BP'].max()
ticks = list(range(0, int(max_x), 80))
plt.xticks(ticks)

# Líneas de apoyo y manejo de etiquetas.
GraficoI.xaxis.grid(True, linestyle = '--', linewidth = 0.6, color = 'gray', zorder = 0)
GraficoI.yaxis.grid(False)
plt.tight_layout()
plt.show()

#Nota de autor: No agrego información en los ejes X e Y porque es redundante.

#%% Visualización II

#Tomo la información de la tabla extraida en Consulta_I. Filtro valores que dificultan la lectura del gráfico.

D1_Jardin = dd.sql("""
    SELECT quantile("Poblacion_jardin", 0.1) AS D1
    FROM Resultado_Consulta_I
""").df()["D1"].iloc[0]

D9_Jardin = dd.sql("""
    SELECT quantile("Poblacion_jardin", 0.90) AS D9
    FROM Resultado_Consulta_I
""").df()["D9"].iloc[0]

consultaSQL =           f"""
                SELECT Departamento, Jardines, "Poblacion_jardin"
                FROM Resultado_Consulta_I
                WHERE "Poblacion_jardin" BETWEEN {float(D1_Jardin)} AND {float(D9_Jardin)}
                        """
Tabla_Visualizacion_II_Jardines = dd.sql(consultaSQL).df()
Tabla_Visualizacion_II_Jardines = Tabla_Visualizacion_II_Jardines.dropna(subset=["Jardines", "Poblacion_jardin"])

D1_Primario = dd.sql("""
    SELECT quantile("Poblacion_primaria", 0.1) AS D1
    FROM Resultado_Consulta_I
""").df()["D1"].iloc[0]

Q3_Primario = dd.sql("""
    SELECT quantile("Poblacion_primaria", 0.75) AS D9
    FROM Resultado_Consulta_I
""").df()["D9"].iloc[0]

consultaSQL =           f"""
                SELECT Departamento, Primarias, "Poblacion_primaria"
                FROM Resultado_Consulta_I
                WHERE "Poblacion_primaria" BETWEEN {float(D1_Primario)} AND {float(Q3_Primario)}
                        """
Tabla_Visualizacion_II_Primarios = dd.sql(consultaSQL).df()
Tabla_Visualizacion_II_Primarios = Tabla_Visualizacion_II_Primarios.dropna(subset=["Primarias", "Poblacion_primaria"])

D1_Secundario = dd.sql("""
    SELECT quantile("Poblacion_secundaria", 0.1) AS D1
    FROM Resultado_Consulta_I
""").df()["D1"].iloc[0]

Q3_Secundario = dd.sql("""
    SELECT quantile("Poblacion_secundaria", 0.8) AS D9
    FROM Resultado_Consulta_I
""").df()["D9"].iloc[0]


consultaSQL =           f"""
                SELECT Departamento, Secundarios, "Poblacion_secundaria"
                FROM Resultado_Consulta_I
                WHERE "Poblacion_secundaria" BETWEEN {float(D1_Secundario)} AND {float(Q3_Secundario)}
                        """
Tabla_Visualizacion_II_Secundarios = dd.sql(consultaSQL).df()
Tabla_Visualizacion_II_Secundarios = Tabla_Visualizacion_II_Secundarios.dropna(subset=["Secundarios", "Poblacion_secundaria"])

# Genera el grafico de puntos para cada nivel educativo.
fig, GraficoII = plt.subplots ()
GraficoII.scatter(data = Tabla_Visualizacion_II_Jardines, x = 'Jardines', y = 'Poblacion_jardin', c = 'red', label = 'Jardines (3 a 5 años)')
GraficoII.scatter(data = Tabla_Visualizacion_II_Primarios, x = 'Primarias', y = 'Poblacion_primaria', c = 'yellow', label = 'Primarios (6 a 12 años)')
GraficoII.scatter(data = Tabla_Visualizacion_II_Secundarios, x = 'Secundarios', y = 'Poblacion_secundaria', c = 'blue', label = 'Secundarios (13 a 18 años)')

# Pongo los títulos y etiquetas correspondientes.
GraficoII.set_title('Proporción Población/EE por departamento')
GraficoII.set_ylabel('Población del grupo etario')
GraficoII.set_xlabel('Est. educativos (Correspondientes al grupo etario)')
GraficoII.legend(fontsize = 8.5)

plt.show()

#%%
#Visualización III

#DF de EE por Departamento
consultaSQL = """
                SELECT REPLACE(d.Provincia, 'Ciudad Autónoma de Buenos Aires', 'CABA') AS Provincia, d.Nombre AS Departamento, COUNT(ee.id_departamento) AS Cant_EE
                FROM Establecimiento_Educativo.csv AS ee
                INNER JOIN Departamento.csv AS d
                ON d.id = ee.id_departamento
                GROUP BY Provincia, Departamento
                ORDER BY Provincia, Cant_EE
              """
Tabla_Visualizacion_III = dd.sql(consultaSQL).df()

#Provincias ordenadas en función de los valores de su mediana
provincias_ordenadas = Tabla_Visualizacion_III.groupby('Provincia')['Cant_EE'].median().sort_values().index
datos = [Tabla_Visualizacion_III[Tabla_Visualizacion_III['Provincia'] == g]['Cant_EE'] for g in provincias_ordenadas]

#Gráfico
fig, ax = plt.subplots(figsize=(40, 20))

ax.boxplot(datos,
           patch_artist=True,
           showmeans=True,
           boxprops=dict(facecolor='lightgreen'),
           medianprops=dict(color='black'))

ax.set_xticks(range(1, len(provincias_ordenadas)+1))
ax.set_xticklabels(provincias_ordenadas)
ax.set_title("Cantidad de EE por Provincia")
ax.set_ylabel("Cantidad de EE por Departamento")
plt.xticks(rotation=90)
ax.grid(True)
plt.show()

#%% Visualización IV

#Repetimos Consulta III pero considerando todos los EE (Y no solo los comunes como se pedía en la consulta)
consultaSQL = """
                SELECT DISTINCT id, d.Provincia, d.Nombre AS Departamento, COUNT(ee.Cueanexo) AS Cant_EE
                FROM Departamento.csv AS d
                LEFT JOIN Establecimiento_Educativo.csv AS ee
                    ON  d.id == ee.id_departamento
                GROUP BY Provincia, Departamento, id
              """
EEporDPTO = dd.sql(consultaSQL).df()

consultaSQL = """
                    SELECT DISTINCT id, d.Provincia, d.Nombre AS Departamento, COUNT(b.nro_conabip) AS Cant_BP
                    FROM Departamento.csv AS d
                    LEFT JOIN Biblioteca_Popular.csv AS b
                        ON  d.id == b.id_departamento
                    GROUP BY Provincia, Departamento, id
                    """
BPporDPTO = dd.sql(consultaSQL).df()
                
consultaSQL = """
                SELECT DISTINCT id_departamento AS id, SUM(Casos) AS Poblacion
                FROM Poblacion.csv
                GROUP BY id
              """
PoblacionPorDPTO = dd.sql(consultaSQL).df()

#En la consulta llamamos directamente a la cantidad de BP y EE cada 1000 habitantes
consultaSQL = """
                SELECT DISTINCT b.Provincia, REPLACE (b.Departamento, 'Ciudad Autónoma de Buenos Aires', 'CABA') AS Departamento, ((Cant_EE/Poblacion)*1000) AS 'EE cada 1000 hab.', ((Cant_BP/Poblacion)*1000) AS 'BP cada 1000 hab.'
                FROM BPporDPTO AS b
                LEFT JOIN EEporDPTO AS ee
                    ON b.id = ee.id
                LEFT JOIN PoblacionPorDPTO AS p
                    ON b.id = p.id
                GROUP BY b.Provincia, b.Departamento, Cant_EE, Cant_BP, Poblacion
                ORDER BY Cant_EE DESC, Cant_BP DESC, b.Provincia ASC, b.Departamento ASC
              """
Tabla_Visualizacion_IV = dd.sql(consultaSQL).df()

#Filtro valores muy extremos con el fin de facilitar la lectura.

Max_EE = dd.sql("""
    SELECT quantile("EE cada 1000 hab.", 0.97) AS Max_EE
    FROM Tabla_Visualizacion_IV
""").df()["Max_EE"].iloc[0]

Max_BP = dd.sql("""
    SELECT quantile("BP cada 1000 hab.", 0.97) AS Max_BP
    FROM Tabla_Visualizacion_IV
""").df()["Max_BP"].iloc[0]

consultaSQL =           f"""
                SELECT *
                FROM Tabla_Visualizacion_IV
                WHERE "EE cada 1000 hab." <= {float(Max_EE)} AND "BP cada 1000 hab." <= {float(Max_BP)}
                        """
Tabla_Visualizacion_IV = dd.sql(consultaSQL).df()

# Genera el grafico de puntos.
fig, GraficoIV = plt.subplots ()
GraficoIV.scatter(data = Tabla_Visualizacion_IV, x = 'EE cada 1000 hab.', y = 'BP cada 1000 hab.', c = 'green')

# Pongo los títulos y etiquetas correspondientes.
GraficoIV.set_title('Relación entre BP y EE (Cada 1000 habitantes)')
GraficoIV.set_ylabel('Bibiliotecas públicas (C/1000 hab.)')
GraficoIV.set_xlabel('Est. educativos (C/1000 hab.)')
plt.show()

#%% Conclusión final.

consultaSQL =           """
                SELECT REPLACE(Provincia, 'Ciudad Autónoma de Buenos Aires', 'CABA') AS Provincia, SUM(Cant_EE) AS Total_EE
                FROM Resultado_Consulta_III
                GROUP BY Provincia
                ORDER BY Total_EE DESC;
                        """
EE_Por_Provincia = dd.sql(consultaSQL).df()

consultaSQL = """
    SELECT I.Provincia, I.Total_BP, E.Total_EE
    FROM (
        SELECT 
            REPLACE(Provincia, 'Ciudad Autónoma de Buenos Aires', 'CABA') AS Provincia,
            SUM(Cant_BP) AS Total_BP
            FROM Resultado_Consulta_III
            GROUP BY Provincia
    ) AS I
    INNER JOIN (
        SELECT 
            REPLACE(Provincia, 'Ciudad Autónoma de Buenos Aires', 'CABA') AS Provincia,
            SUM(Cant_EE) AS Total_EE
            FROM Resultado_Consulta_III
            GROUP BY Provincia
    ) AS E
    ON I.Provincia = E.Provincia
    ORDER BY I.Total_BP DESC;
    """

Tabla_Conclusion_EEvsBP = dd.sql(consultaSQL).df()

#%%
consultaSQL = """
                SELECT Provincia, Departamento, Cant_EE
                FROM EEporDPTO
                WHERE (Provincia, Cant_EE) IN (
                    SELECT Provincia, MAX(Cant_EE)
                    FROM EEporDPTO
                    GROUP BY Provincia
                    )
              """

EEMAXporPROV = dd.sql(consultaSQL).df()

consultaSQL = """
                SELECT Provincia, Departamento, Cant_BP
                FROM BPporDPTO
                WHERE (Provincia, Cant_BP) IN (
                    SELECT Provincia, MAX(Cant_BP)
                    FROM BPporDPTO
                    GROUP BY Provincia
                    )
              """
BPMAXporPROV = dd.sql(consultaSQL).df()

consultaSQL = """
                SELECT b.Provincia, b.Departamento, Cant_EE AS 'MAX_Cant_EE', Cant_BP AS 'MAX_Cant_BP'
                FROM EEMAXporPROV AS ee
                INNER JOIN BPMAXporPROV AS b
                ON ee.Provincia = b.Provincia AND ee.Departamento = b.Departamento
                """
Tabla_Conclusion_MAX_EEyBP = dd.sql(consultaSQL).df()