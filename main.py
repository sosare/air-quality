import os
import sys
import pandas as pd
from dotenv import load_dotenv

from src.api_client import OpenAQClient


def main():
    """
    Punto de entrada CLI para consultar y exportar datos diarios de calidad del aire
    desde la API v3 de OpenAQ por código ISO de país.
    """
    # 1. Configurar codificación de consola para soportar caracteres especiales
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")

    pd.set_option("display.max_rows", None)
    pd.set_option("display.max_columns", None)
    pd.set_option("display.width", 200)
    pd.set_option("display.max_colwidth", 120)

    # 2. Cargar credenciales desde variables de entorno para evitar exposición en código
    load_dotenv()
    api_key = os.getenv("OPENAQ_API_KEY")

    if not api_key:
        raise ValueError(
            "No se encontró OPENAQ_API_KEY. Crea un archivo .env basado en .env.example."
        )

    # 3. Solicitar parámetros de consulta al usuario
    country = input("Ingrese el código ISO del país (US, MX, GT, SV, BR, etc.): ").strip().upper()
    date_from = input("Ingrese fecha de inicio (YYYY-MM-DD) [opcional]: ").strip() or None
    date_to = input("Ingrese fecha de fin (YYYY-MM-DD) [opcional]: ").strip() or None

    # 4. Ejecutar extracción y transformación desde OpenAQ v3
    client = OpenAQClient(api_key)
    df = client.get_air_quality_hourly_by_country(
        country=country,
        location_limit=5,
        days_limit=90,
        date_from=date_from,
        date_to=date_to,
    )

    if df.empty:
        print(f"\nNo se encontraron mediciones para el país '{country}' en el rango indicado.")
        return

    # 5. Mostrar resumen técnico y exportar resultados a CSV y Excel
    print("\nDATAFRAME FINAL:\n")
    print(df)

    print("\nINFORMACIÓN DEL DATAFRAME:\n")
    df.info()

    client.export_data(df, country)


if __name__ == "__main__":
    main()
