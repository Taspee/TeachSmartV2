from openai import OpenAI
import dotenv
import os
import json
dotenv.load_dotenv()

api_key = os.environ.get("OPENAI_API_KEY")

class ExpertFeedbackProvider:
    def __init__(self):
        self.model = "gpt-5-nano-2025-08-07"
        self.client = OpenAI()

    def provide_feedback(self, class_evaluation):
        instructions = f"""Eres un experto en dar feedback a profesores para que mejoren sus capacidades docentes. Dado una evaluación generada por un experto de evaluación, deberás generar feedback adecuado y cohesivo. 
                Simplemente se te entregará el reporte de evaluación, y tu deberás responder con el feedback que leerá el profesor.
                
                La estructura de tu feedback debe ser del tipo: Comportamiento - feedback.
                
                ej: Comportamiento 2.1: El docente establece expectativas claras de comportamiento para las actividades de la clase. Obtuviste una evaluación de Medio dado que nunca hablaste de los objetivos. Podrías intentar dar instrucciones al principio de la clase de manera clara para mejorar esto."""
        
        prompt = f"Evaluación: {class_evaluation}"

        response = self.client.responses.create(
                model=self.model,
                instructions= instructions,
                input=prompt,
            )
        
        feedback = response.output_text
        print(f"------- FEEDBACK --------\n")
        print(feedback)

        feedback_path = f"feedback/feedback.txt"
        
        with open(feedback_path, 'w', encoding='utf-8') as f:
            f.write(feedback)

        return feedback
    

if __name__ == "__main__":

    feedback_provider = ExpertFeedbackProvider()

    feedback = feedback_provider.provide_feedback("The professor was caca")
