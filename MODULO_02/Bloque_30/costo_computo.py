import argparse

from dotenv import load_dotenv
from google import genai
from google.genai import errors


def main():
    parser = argparse.ArgumentParser(
        description="Consulta las estadísticas de un trabajo de tuning existente."
    )
    parser.add_argument(
        "nombre_trabajo",
        help="Nombre completo devuelto en trabajo.name al crear el trabajo.",
    )
    args = parser.parse_args()

    load_dotenv()
    client = genai.Client()
    try:
        trabajo = client.tunings.get(name=args.nombre_trabajo)
    except errors.APIError as error:
        if error.code == 404:
            raise SystemExit(
                "No se encontró el trabajo. Comprueba el nombre completo y que "
                "uses la misma cuenta o proyecto con el que lo creaste."
            ) from error
        raise SystemExit(f"No se pudo consultar el trabajo de tuning: {error}") from error

    if trabajo.tuning_data_stats is None or trabajo.tuning_data_stats.supervised_tuning_data_stats is None:
        raise SystemExit("El trabajo todavía no tiene estadísticas de datos. Espera a que termine y vuelve a ejecutar.")

    stats = trabajo.tuning_data_stats.supervised_tuning_data_stats

    print("ejemplos usados:", stats.tuning_dataset_example_count)
    print("ejemplos truncados:", stats.total_truncated_example_count)
    print("tokens facturables totales:", stats.total_billable_token_count)
    print("caracteres facturables totales:", stats.total_billable_character_count)
    print("pasos de entrenamiento:", stats.tuning_step_count)


if __name__ == "__main__":
    main()
