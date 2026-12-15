import pandas as pd
import requests
import os


# Definiendo la Clase OpenAQClient (Plantilla o Molde) para agrupar las funciones de la API
class OpenAQClient:
    """
    Cliente simple para conectarse a la API de OpenAQ.

    Objetivo principal:
    - Buscar estaciones de monitoreo por pais.
    - Identificar sensores de contaminantes especificos.
    - Descargar datos diarios por sensor.
    - Construir un DataFrame final listo para analisis.

    - https://docs.openaq.org/   Documentación de OpenAQ
    """

    # Contaminantes que vamos a usar en el proyecto.
    # Estos nombres deben coincidir con los nombres usados por OpenAQ.
    ALLOWED_PARAMETERS = ["pm25", "pm10", "so2", "o3", "co", "no2"]

    # Limite maximo preventivo para no pedir demasiados datos en una sola llamada.
    MAX_LIMIT = 1000


    # Definiendo la funcion __init__
    def __init__(self, api_key):
        """
        Constructor de la clase.

        api_key:
            Llave de API de OpenAQ obtenida desde variables de entorno (.env).
        """

        # URL base de OpenAQ v3.
        self.base_url = "https://api.openaq.org/v3"

        # Header requerido por OpenAQ para autenticar las solicitudes.
        self.headers = {
            "X-API-Key": api_key
        }


    # Creando carpetas de salida
    def _create_data_folders(self):
        """
        Crea automaticamente las carpetas:

        data/
        data/raw/
        data/processed/

        Esto ayuda a organizar mejor el proyecto.
        """

        folders = [
            "data",
            "data/raw",
            "data/processed"
        ]

        for folder in folders:
            os.makedirs(folder, exist_ok=True)


    # Creando el metodo de exportación
    def export_data(self, df, country):
        """
        Exporta el DataFrame final a:

        - CSV
        - Excel

        dentro de data/processed/
        """

        # Crear carpetas si no existen
        self._create_data_folders()

        # Timestamp para evitar sobreescrituras
        timestamp = pd.Timestamp.now().strftime("%Y%m%d_%H%M%S")

        # Nombres de archivos
        csv_file = f"data/processed/air_quality_{country}_{timestamp}.csv"
        excel_file = f"data/processed/air_quality_{country}_{timestamp}.xlsx"

        # Eliminar timezone para compatibilidad con Excel
        if "datetime" in df.columns:
            df["datetime"] = pd.to_datetime(df["datetime"], errors="coerce", utc=True)

        df["datetime"] = df["datetime"].dt.tz_localize(None)

        # Exportar
        df.to_csv(csv_file, index=False)
        df.to_excel(excel_file, index=False)

        # Mostrar en consola los archivos exportados
        print("\nFILES EXPORTED:")
        print(csv_file)
        print(excel_file)

    # Defininiendo la funcion _get 
    def _get(self, endpoint, params=None):
        """
        Metodo interno para hacer solicitudes GET a OpenAQ.

        Este metodo evita repetir codigo en cada endpoint:
        - Construye la URL.
        - Envia headers.
        - Valida errores HTTP.
        - Devuelve el JSON de respuesta.
        """

        # Construimos la URL completa. Ejemplo:
        # https://api.openaq.org/v3/locations
        url = f"{self.base_url}{endpoint}"

        # Si no recibimos parametros, usamos un diccionario vacio.
        if params is None:
            params = {}

        # Enviamos la solicitud HTTP.
        response = requests.get(
            url,
            headers=self.headers,
            params=params,
            timeout=30
        )

        # Esto ayuda a ver en consola que URL se consulto y cómo está respondiendo el sitio.
        print("Status:", response.status_code)
        print("URL:", response.url)

        # Convertimos la respuesta JSON de OpenAQ a un diccionario de Python.
        data = response.json()

        # Si OpenAQ responde con error, mostramos el contenido y detenemos esa consulta.
        if not response.ok:
            print("OpenAQ error response:")
            print(data)
            return None

        return data

    # Definiendo la funcion get_locations (paginación automática)
    def get_locations(self, country=None, city=None, limit=100):
        """
        Obtiene locations desde OpenAQ.

        Una location representa una estacion o sitio de monitoreo.
        Este endpoint NO trae mediciones todavia; trae informacion de estaciones,
        coordenadas y sensores disponibles.
        """

        # Limitamos el valor para evitar llamadas excesivas.
        limit = min(limit, self.MAX_LIMIT)

        all_results = []   # Aqui guardaremos resultados de todas las paginas
        page = 1           # Empezamos por la pagina 1

        while True:
            # Parametros de consulta para /locations.
            params = {"limit": limit, "page": page}

            # OpenAQ usa el parametro "iso" para filtrar por pais.
            # Ejemplo: US, GT, MX, ES.
            if country:
                params["iso"] = country

            # Consultamos el endpoint /locations.
            data = self._get("/locations", params=params)

            if data is None:
                break
            
            # Si no hubo resultados, devolvemos una lista vacía.
            results = data.get("results", [])

            if not results:
                break

            all_results.extend(results) 

            page += 1 # Pasamos a la siguiente pagina

        # Convertimos los resultados en DataFrame sin aplanar columnas anidadas.
        return pd.DataFrame(all_results)


    # Definiendo la funcion get_sensor_days
    def get_sensor_days(self, sensor_id, date_from=None, date_to=None, limit=1000):
        """
        Obtiene datos diarios agregados para un sensor especifico.

        Este endpoint devuelve promedios diarios.
        Es mas facil de usar para un dashboard que las mediciones crudas.
        """

        # Limitamos el valor para evitar llamadas excesivas.
        limit = min(limit, self.MAX_LIMIT)

        # Parametros de consulta para /sensors/{id}/days.
        params = {
            "limit": limit
        }

        # Filtros opcionales por fecha.
        # Formato recomendado: "YYYY-MM-DD"
        if date_from:
            params["date_from"] = date_from

        if date_to:
            params["date_to"] = date_to

        # Consultamos el endpoint diario para un sensor concreto.
        data = self._get(f"/sensors/{sensor_id}/days", params=params)

        # Si no hay resultados, devolvemos una lista vacia.
        if data is None:
            return []

        return data.get("results", [])


    # Definiendo la función _format_coordinates
    def _format_coordinates(self, coordinates):
        """
        Convierte las coordenadas a un texto simple.

        Esto facilita usar coordinates dentro del DataFrame final.
        Ejemplo de salida:
        "29.767997, -95.220582"
        """

        if not isinstance(coordinates, dict):
            return None

        lat = coordinates.get("latitude")
        long = coordinates.get("longitude")

        if lat is None or long is None:
            return None

        return f"{lat}, {long}"


    # Definiendo la función _extract_datetime
    def _extract_datetime(self, measurement):
        """
        Extrae la fecha/hora desde una medicion diaria.

        OpenAQ puede devolver datetime en estructuras anidadas.
        Por eso revisamos varias opciones de forma segura.
        """

        # En /days normalmente la fecha puede venir como datetimeFrom.
        datetime_data = measurement.get("datetimeFrom")

        # Algunas respuestas pueden traer datetimeFrom dentro de period.
        if datetime_data is None and isinstance(measurement.get("period"), dict):
            datetime_data = measurement["period"].get("datetimeFrom")

        # Si datetime_data es un diccionario, preferimos fecha local.
        if isinstance(datetime_data, dict):
            return datetime_data.get("local") or datetime_data.get("utc")

        # Si ya viene como texto, lo devolvemos directamente.
        return datetime_data


    # Definiendo la función _extract_value
    def _extract_value(self, measurement):
        """
        Extrae el valor numerico de una medicion diaria.

        En /days normalmente viene en "value".
        Si no viene, usamos summary.avg como respaldo.
        """

        value = measurement.get("value")

        if value is not None:
            return value

        summary = measurement.get("summary")

        if isinstance(summary, dict):
            return summary.get("avg")

        return None


    # Definiendo la función get_air_quality_hourly_by_country
    def get_air_quality_hourly_by_country(
        self,
        country,
        location_limit=100,
        days_limit=1000,
        date_from=None,
        date_to=None
    ):
        """
        Construye el DataFrame final del proyecto.

        Resultado esperado:
        id | locality | coordinates | datetime | pm25 | pm10 | so2 | o3 | co | no2

        Flujo:
        1. Buscar locations filtradas por pais.
        2. Leer sensores disponibles en cada location.
        3. Filtrar sensores por contaminante permitido.
        4. Descargar datos diarios por sensor.
        5. Convertir contaminantes de filas a columnas con pivot_table.
        """

        # Paso 1: obtener locations filtradas por pais.
        df_locations = self.get_locations(
            country=country,
            limit=location_limit
        )

        if df_locations.empty:
            return pd.DataFrame()

        # Aqui guardaremos una fila por cada combinacion:
        # location + fecha + contaminante.
        rows = []

        # Paso 2: recorrer cada location.
        for _, location in df_locations.iterrows():
            location_id = location.get("id")
            locality = location.get("locality")
            coordinates = self._format_coordinates(location.get("coordinates"))
            sensors = location.get("sensors")

            # Si la location no tiene sensores en formato lista, la saltamos.
            if not isinstance(sensors, list):
                continue

            # Paso 3: recorrer sensores disponibles en la location.
            for sensor in sensors:
                parameter_data = sensor.get("parameter", {})
                parameter_name = parameter_data.get("name")
                sensor_id = sensor.get("id")

                # Solo nos interesan los contaminantes definidos para el proyecto.
                if parameter_name not in self.ALLOWED_PARAMETERS:
                    continue

                # Si no hay sensor_id, no podemos consultar mediciones.
                if sensor_id is None:
                    continue

                # Paso 4: descargar datos diarios del sensor.
                measurements = self.get_sensor_days(
                    sensor_id=sensor_id,
                    date_from=date_from,
                    date_to=date_to,
                    limit=days_limit
                )

                # Convirtiendo cada medicion diaria en una fila simple.
                for measurement in measurements:
                    rows.append({
                        "id": location_id,  
                        "locality": locality,
                        "coordinates": coordinates,
                        "datetime": self._extract_datetime(measurement),
                        "parameter": parameter_name,
                        "value": self._extract_value(measurement),
                        "unit": parameter_data.get("units")
                    })

        # DataFrame largo: una fila por contaminante.
        df_long = pd.DataFrame(rows)

        # Añadiendo datetime como tipo fecha para facilitar analisis
        df_long["datetime"] = pd.to_datetime(
            df_long["datetime"],
            errors="coerce",
            utc=True
        )

        # Normalizar a agrupación por hora
        df_long["datetime"] = df_long["datetime"].dt.floor("H") 

        # Paso 5: convertir contaminantes en columnas.
        # Antes:
        # datetime | parameter | value
        # fecha    | pm25      | 10.5
        # fecha    | no2       |  4.2
        #
        # Despues:
        # datetime | pm25 | no2
        # fecha    | 10.5 | 4.2

        # Pivot de valores numericos
        df_values = df_long.pivot_table(
            index=["id", "locality", "coordinates", "datetime"],
            columns="parameter",
            values="value",
            aggfunc="mean"
        ).reset_index()

        # Pivot de unidades
        df_units = df_long.pivot_table(
            index=["id", "locality", "coordinates", "datetime"],
            columns="parameter",
            values="unit",
            aggfunc="first"
        ).reset_index()

        # Renombrar columnas de unidades
        # Ejemplo: pm25 -> pm25_unit
        df_units.columns = [

            f"{column}_unit"

            if column not in [
                "id",
                "locality",
                "coordinates",
                "datetime"
            ]

            else column

            for column in df_units.columns
        ]

        # Unir valores + unidades
        df_final = pd.merge(
            df_values,
            df_units,
            on=["id", "locality", "coordinates", "datetime"],
            how="left"
        )

        # Quitamos el nombre visual del indice de columnas creado por pivot_table.
        df_final.columns.name = None

        return df_final