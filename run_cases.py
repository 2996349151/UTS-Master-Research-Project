import csv
import json
import random
import time
from doctor_agent import DoctorAgent

INPUT_CSV = "cases.csv"
OUTPUT_JSON = "clean_response.json"

def process_cases(input_csv: str, output_json: str, agent: DoctorAgent, delay: int = 5):
    with open(input_csv, newline='', encoding='utf-8') as csvfile:
        reader = list(csv.DictReader(csvfile))
        random_cases = random.sample(reader, 5)

    results = []

    for row in random_cases:
        patient_query = f"Symptoms: {row['symptoms']}. Age: {row['age']}. Allergies: {row['allergies']}. Conditions: {row['conditions']}. Pregnancy: {row['pregnancy']}."
        print(f"Processing case {row['case_id']}...")
        response = agent.process_consultation(patient_query)
        print(f"Raw response: {response}")  # Debugging output
        try:
            parsed_response = json.loads(response)
        except json.JSONDecodeError:
            print(f"Error decoding JSON for case {row['case_id']}. Response: {response}")
            parsed_response = {"error": "Invalid JSON response", "raw_response": response}
        time.sleep(delay)
        results.append({"case_id": row['case_id'], "response": parsed_response})

    with open(output_json, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

    print(f"Processed {len(results)} cases. Output written to {output_json}.")

if __name__ == "__main__":
    agent = DoctorAgent()
    process_cases(INPUT_CSV, OUTPUT_JSON, agent)
