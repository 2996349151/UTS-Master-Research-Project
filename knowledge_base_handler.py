import os
import json
from typing import List, Dict, Any


class KnowledgeBaseHandler:
    def __init__(self, knowledge_base_path: str):
        self.knowledge_base_path = knowledge_base_path
        self.diseases = {}
        self.symptoms = {}
        self.load_knowledge_base()

    def load_knowledge_base(self):
        if not os.path.exists(self.knowledge_base_path):
            return
        try:
            dfile = os.path.join(self.knowledge_base_path, "kb_diseases_300.jsonl")
            if os.path.exists(dfile):
                self.diseases = self.load_jsonl_file(dfile, "disease_id")
            sfile = os.path.join(self.knowledge_base_path, "kb_symptoms.jsonl")
            if os.path.exists(sfile):
                self.symptoms = self.load_jsonl_file(sfile, "symptom_id")
        except Exception as e:
            print(f"Error loading knowledge base: {e}")

    def load_jsonl_file(self, file_path: str, id_field: str) -> Dict[str, Any]:
        data = {}
        with open(file_path, 'r', encoding='utf-8') as f:
            for line in f:
                if line.strip():
                    entry = json.loads(line.strip())
                    if id_field in entry:
                        data[entry[id_field]] = entry
        return data

    def search(self, query: str) -> List[Dict[str, Any]]:
        if not self.diseases and not self.symptoms:
            return []

        query_terms = [term.strip('°c.,!?();').lower() for term in query.split() if len(term) > 2]
        relevant_knowledge = []

        for disease_id, disease_data in self.diseases.items():
            if any(term in disease_data.get('disease', '').lower() for term in query_terms):
                relevant_knowledge.append({
                    "source": f"Disease KB - {disease_id}",
                    "content": disease_data.get('definition', 'No definition available')
                })

        for symptom_id, symptom_data in self.symptoms.items():
            if any(term in symptom_data.get('name', '').lower() for term in query_terms):
                relevant_knowledge.append({
                    "source": f"Symptom KB - {symptom_id}",
                    "content": symptom_data.get('name', 'No name available')
                })

        # Debugging output
        print(f"Search Query: {query}")
        print(f"Relevant Knowledge: {relevant_knowledge}")

        return relevant_knowledge

    def get_status(self) -> str:
        if not os.path.exists(self.knowledge_base_path):
            return "directory_missing"
        elif not self.diseases and not self.symptoms:
            return "empty"
        return f"loaded ({len(self.diseases)} diseases, {len(self.symptoms)} symptoms)"