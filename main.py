from pathlib import Path
from expert_evaluator import ExpertEvaluator
from expert_feedback_provider import ExpertFeedbackProvider

TRANSCRIPT_FILENAME = "transcription_1.txt"
TRANSCRIPT_FOLDER = "transcriptions"
KNOWLEDGE_BASE_FOLDER = "knowledge_base"


def run_evaluation():
    print("--- Iniciando el Proceso de Evaluación Experta ---")

    transcript_path = Path(TRANSCRIPT_FOLDER) / TRANSCRIPT_FILENAME

    if not transcript_path.exists():
        print(f"ERROR: El archivo de transcripción no fue encontrado en '{transcript_path}'")
        print("Asegúrate de que el archivo exista en la carpeta correcta.")
        return 

    try:
        print(f"Cargando conocimiento desde '{KNOWLEDGE_BASE_FOLDER}'...")
        evaluator = ExpertEvaluator(knowledge_base_path=KNOWLEDGE_BASE_FOLDER)
    except Exception as e:
        print(f"ERROR: No se pudo inicializar el experto. Revisa la carpeta knowledge_base. Detalle: {e}")
        return
    print("\n¡Todo listo! Generando el reporte completo...")

    try:
        evaluation_report = evaluator.generate_full_report(str(transcript_path))
    except Exception as e:
        print(f"ERROR: Ocurrió un problema durante la generación del reporte: {e}")

    print("------ EVALUATION REPORT ------\n")
    print(evaluation_report)

    return evaluation_report

def run_feedback_generation(evaluation_report):

    feedback_provider = ExpertFeedbackProvider()

    feedback_provider.provide_feedback(evaluation_report)

if __name__ == "__main__":
    evaluation_report = run_evaluation()
    run_feedback_generation(evaluation_report)