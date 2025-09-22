import json
import os
import uuid
import re
from typing import Dict, List, Any, Optional

from knowledge_base_handler import KnowledgeBaseHandler
import openai



class DoctorAgent:
    def __init__(self, prompt_file="doctor_prompt.txt", knowledge_base_path="knowledge_base", api_key_env="OPENAI_API_KEY"):
        self.doctor_prompt = ""
        self.knowledge_base = KnowledgeBaseHandler(knowledge_base_path)
        self.api_key = os.getenv(api_key_env, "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")
        openai.api_key = self.api_key
        if os.path.exists(prompt_file):
            with open(prompt_file, 'r', encoding='utf-8') as f:
                self.doctor_prompt = f.read().strip()

    def process_consultation(self, patient_query: str) -> str:
        kb = self.knowledge_base.search(patient_query)
        prompt = self.prepare_prompt(patient_query, kb)
        try:
            response = openai.ChatCompletion.create(
                model="gpt-5",
                messages=[
                    {"role": "system", "content": "You are a medical assistant."},
                    {"role": "user", "content": prompt}
                ],
                max_completion_tokens=5000,
                temperature=1
            )
            print(f"API Response: {response}")  # Debugging output
            return response.choices[0].message.content
        except Exception as e:
            print(f"Error during API call: {e}")  # Debugging output
            return json.dumps({
                "claim_id": str(uuid.uuid4()),
                "role": "doctor",
                "hypothesis": "Unable to determine diagnostic assessment",
                "rationale": f"API call failed: {str(e)}",
                "evidence": [],
                "assumptions": ["API error"],
                "constraints": ["OpenAI API call failed"],
                "risk_score": 0.0,
                "conf_score": 0.0
            }, indent=2)

    def prepare_prompt(self, patient_query: str, knowledge_base: List[Dict[str, Any]]) -> str:
        knowledge_snippets = "\n".join([
            f"Source: {entry['source']}\nContent: {entry['content']}"
            for entry in knowledge_base
        ])
        return f"{self.doctor_prompt}\n\nPatient Query:\n{patient_query}\n\nRelevant Knowledge:\n{knowledge_snippets}"

    def get_status(self) -> Dict[str, str]:
        return {
            "doctor_prompt": "loaded" if self.doctor_prompt else "empty",
            "knowledge_base": self.knowledge_base.get_status()
        }