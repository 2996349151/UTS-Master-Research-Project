import json
import os
import uuid
import re
from typing import Dict, List, Any, Optional

from knowledge_base_handler import KnowledgeBaseHandler
import openai
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np



class DoctorAgent:
    def __init__(self, prompt_file="doctor_prompt.txt", knowledge_base_path="knowledge_base"):
        self.doctor_prompt = ""
        self.response_schema = {}
        self.knowledge_base = KnowledgeBaseHandler(knowledge_base_path)
        self.api_key = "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"
        openai.api_key = self.api_key

        # Load doctor prompt
        if os.path.exists(prompt_file):
            with open(prompt_file, 'r', encoding='utf-8') as f:
                self.doctor_prompt = f.read().strip()

        # Load response schema from message_schema.json
        schema_file = "message_schema.json"
        if os.path.exists(schema_file):
            with open(schema_file, 'r', encoding='utf-8') as f:
                self.response_schema = json.load(f)
        else:
            raise FileNotFoundError(f"Schema file '{schema_file}' not found.")

    def generate_embeddings(self, texts: list) -> list:
        """Generate embeddings for a list of texts."""
        if not texts:
            return []

        embeddings = []
        for text in texts:
            try:
                embedding = openai.Embedding.create(input=text, model="text-embedding-ada-002")['data'][0]['embedding']
                embeddings.append(embedding)
            except Exception as e:
                pass  # Handle exceptions silently

        return embeddings

    def retrieve_relevant_kb(self, query: str, kb_entries: list, top_n: int = 10) -> list:
        """Retrieve the top-N most relevant knowledge base entries based on query embeddings."""
        if not kb_entries:
            print("Knowledge base is empty. No relevant entries to retrieve.")
            return []

        # Extract content from kb_entries
        kb_texts = [entry['content'] for entry in kb_entries if 'content' in entry]

        # Generate embeddings for KB entries and the query
        kb_embeddings = self.generate_embeddings(kb_texts)
        query_embedding = openai.Embedding.create(input=query, model="text-embedding-ada-002")['data'][0]['embedding']

        # Compute similarity scores
        similarities = cosine_similarity([query_embedding], kb_embeddings)[0]
        top_indices = np.argsort(similarities)[-top_n:]  # Get top-N most relevant entries

        # Retrieve top entries
        relevant_entries = [kb_entries[i] for i in top_indices]
        return relevant_entries

    def process_consultation(self, patient_query: str) -> str:
        # Directly use the full knowledge base
        kb = self.knowledge_base.get_all_entries()
        prompt = self.prepare_prompt(patient_query, kb)
        try:
            response = openai.ChatCompletion.create(
                model="gpt-5",
                messages=[
                    {"role": "system", "content": "You are a doctor agent."},
                    {"role": "user", "content": prompt}
                ],
                max_completion_tokens=5000,
                temperature=1
            )
            return response.choices[0].message.content
        except Exception as e:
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

    def prepare_prompt(self, patient_query: str, knowledge_base: list) -> str:
        # Retrieve relevant knowledge snippets using embeddings
        relevant_kb = self.retrieve_relevant_kb(patient_query, knowledge_base)
        knowledge_snippets = "\n".join([
            f"Source: {entry['source']}\nContent: {entry['content']}"
            for entry in relevant_kb
        ])
        schema_description = json.dumps(self.response_schema, indent=2)
        return f"{self.doctor_prompt}\n\nResponse Schema:\n{schema_description}\n\nPatient Query:\n{patient_query}\n\nRelevant Knowledge:\n{knowledge_snippets}"

    def get_status(self) -> Dict[str, str]:
        return {
            "doctor_prompt": "loaded" if self.doctor_prompt else "empty",
            "knowledge_base": self.knowledge_base.get_status()
        }

    def process_case(self, case: dict) -> dict:
        """Process a single case dictionary and return the parsed response."""
        patient_query = f"Symptoms: {case.get('symptoms', '')}. Age: {case.get('age', '')}. Allergies: {case.get('allergies', '')}. Conditions: {case.get('conditions', '')}. Pregnancy: {case.get('pregnancy', '')}."
        response = self.process_consultation(patient_query)
        try:
            parsed_response = json.loads(response)
        except json.JSONDecodeError:
            parsed_response = {"error": "Invalid JSON response", "raw_response": response}
        return parsed_response