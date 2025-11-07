import json
import openai
from pathlib import Path
import os
from dotenv import load_dotenv

load_dotenv()
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

class ExpertEvaluator:
   
    def __init__(self, knowledge_base_path: str = 'knowledge_base'):
        self.knowledge_base_path = Path(knowledge_base_path)
        self.global_knowledge = None
        self.areas_knowledge = None
        self.elements_knowledge = {}
        self.client = openai.OpenAI(api_key=OPENAI_API_KEY)
        self._load_all_knowledge()

    def _load_all_knowledge(self):
        try:
            global_path = self.knowledge_base_path / 'global.json'
            with open(global_path, 'r', encoding='utf-8') as f:
                self.global_knowledge = json.load(f)

            areas_path = self.knowledge_base_path / 'areas.json'
            with open(areas_path, 'r', encoding='utf-8') as f:
                self.areas_knowledge = json.load(f)
            
            elements_path = self.knowledge_base_path / 'elements'
            for element_file in elements_path.glob('*.json'):
                with open(element_file, 'r', encoding='utf-8') as f:
                    element_data = json.load(f)
                    element_name = element_data.get('nombre_elemento', element_file.stem)
                    self.elements_knowledge[element_name] = element_data
            
            print(f"Experto inicializado con {len(self.elements_knowledge)} elementos de conocimiento.")

        except FileNotFoundError as e:
            print(f"Error: No se pudo encontrar un archivo de conocimiento esencial: {e}")
            raise 

    def _load_transcript_from_txt(self, transcript_path: Path) -> str:
        try:
            with open(transcript_path, 'r', encoding='utf-8') as f:
                return f.read()
        except Exception as e:
            print(f"Error al leer el archivo de texto {transcript_path}: {e}")
            return ""

    def _build_prompt_for_element(self, element_knowledge: dict, evidence: str) -> str:
        persona = self.global_knowledge.get('rol_asistente', '') 
        common_rules = "\n".join([f"- {rule}" for rule in self.global_knowledge.get('reglas_comunes', [])]) 
        grading_criteria = self.global_knowledge.get('instrucciones_reporte', {}).get('criterio_calificacion', '') 

        element_name = element_knowledge.get('nombre_elemento', 'N/A') 
        element_area_key = element_knowledge.get('area', '')
        general_info = element_knowledge.get('general', {})
        general_desc = general_info.get('descripcion', '')

        area_info = self.areas_knowledge.get('areas_teach', {}).get(element_area_key, {})
        area_name = area_info.get('nombre', 'Área Desconocida')
        area_description = area_info.get('descripcion', 'Sin descripción.')

        rubric_details = ""
        behavior_keys = sorted([k for k in element_knowledge if k.startswith(('1.', '2.', '3.', '4.'))])
        for key in behavior_keys:
            value = element_knowledge[key]
            if isinstance(value, dict):
                behavior_name = value.get('nombre', '')
                desc_b = value.get('B', '')
                desc_m = value.get('M', '')
                desc_a = value.get('A', '')
                faq = value.get('preguntas_frecuentes', '')
                rubric_details += f"\n### Comportamiento {key}: {behavior_name}\n"
                rubric_details += f"**- Nivel Bajo:** {desc_b}\n"
                rubric_details += f"**- Nivel Medio:** {desc_m}\n"
                rubric_details += f"**- Nivel Alto:** {desc_a}\n"
                if faq:
                    rubric_details += f"**- [?] Pregunta Frecuente:** {faq}\n"

        prompt = f"""
            {persona}

            **TAREA**
            Tu tarea es actuar como un evaluador experto y analizar la transcripción de una clase utilizando la rúbrica de la metodología TEACH. Debes evaluar cada uno de los comportamientos detallados en la rúbrica, asignar un rango de calidad (Bajo, Medio o Alto) y justificar tu decisión basándote exclusivamente en la evidencia proporcionada en el texto.

            **INSTRUCCIONES GENERALES DE CALIFICACIÓN:**
            {grading_criteria}

            **REGLAS GENERALES A SEGUIR:**
            {common_rules}

            **CONTEXTO GENERAL DEL ÁREA DE EVALUACIÓN:**
            Área: {area_name}
            Descripción del Área: {area_description}

            **TAREA DE EVALUACIÓN PARA EL ELEMENTO:**
            {element_name}

            **DESCRIPCIÓN GENERAL DEL ELEMENTO:**
            {general_desc}

            **RÚBRICA DETALLADA DE COMPORTAMIENTOS A OBSERVAR:**
            ---
            {rubric_details}
            ---

            **EVIDENCIA A ANALIZAR (TRANSCRIPCIÓN DE LA CLASE):**
            ---
            {evidence}
            ---

            **TU ANÁLISIS:**
            Ahora, basándote en toda la información y la evidencia proporcionada, evalúa el desempeño del docente para cada comportamiento ({", ".join(behavior_keys)}). Para cada uno, asigna un rango (Bajo, Medio o Alto) y justifica tu decisión con evidencia específica del texto.
            """
        return prompt

    def _get_analysis_from_ia(self, prompt: str) -> str:
        try:
            response = self.client.chat.completions.create(
                model="gpt-4",
                messages=[
                    {"role": "system", "content": "Actúas como un evaluador educativo experto."},
                    {"role": "user", "content": prompt}
                ],
                temperature=0.3,
                max_tokens=2048 
            )
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error al contactar la API de OpenAI: {e}")
            return "Error: No se pudo generar el análisis."

    def generate_full_report(self, transcript_path: str):
        print(f"\nIniciando reporte completo para '{transcript_path}'...")
        transcript_file = Path(transcript_path)
        evidence = self._load_transcript_from_txt(transcript_file)
        if not evidence:
            print("No se pudo proceder: la evidencia está vacía.")
            return

        full_report = f"=== REPORTE DE EVALUACIÓN COMPLETA PARA: {transcript_file.name} ===\n"

        for element_name, element_knowledge in self.elements_knowledge.items():
            print(f"  - Evaluando elemento: {element_name}...")
            prompt = self._build_prompt_for_element(element_knowledge, evidence)
            single_analysis = self._get_analysis_from_ia(prompt)
            full_report += f"\n{'='*60}\n"
            full_report += f"  ANÁLISIS DEL ELEMENTO: {element_name}\n"
            full_report += f"{'='*60}\n"
            full_report += f"{single_analysis}\n"

        report_filename = f"reporte_completo_{transcript_file.stem}.txt"
        report_path = Path('reports') / report_filename
        report_path.parent.mkdir(exist_ok=True)
        with open(report_path, 'w', encoding='utf-8') as f:
            f.write(full_report)
        print(f"\nReporte completo guardado en: {report_path}")
        return full_report