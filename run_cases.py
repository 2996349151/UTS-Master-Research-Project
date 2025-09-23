import csv
import json
import time
from doctor_agent import DoctorAgent

INPUT_CSV = "cases.csv"
OUTPUT_JSON = "clean_response.json"

def process_cases(input_csv: str, output_json: str, agent: DoctorAgent, case_ids: list, delay: int = 5):
    print(f"Processing case IDs: {case_ids}")  # Debugging statement

    # Load cases from CSV
    with open(input_csv, newline='', encoding='utf-8') as csvfile:
        reader = list(csv.DictReader(csvfile))
        print(f"Loaded {len(reader)} cases from {input_csv}")  # Debugging statement
        
        # Filter cases based on user-specified case IDs
        selected_cases = [row for row in reader if row['case_id'] in case_ids]
        print(f"Selected {len(selected_cases)} cases for processing.")  # Debugging statement

    results = []

    # Process each case
    for row in selected_cases:
        patient_query = f"Symptoms: {row['symptoms']}. Age: {row['age']}. Allergies: {row['allergies']}. Conditions: {row['conditions']}. Pregnancy: {row['pregnancy']}."
        print(f"Processing case ID {row['case_id']} with query: {patient_query}")  # Debugging statement

        # Retrieve knowledge base entries
        knowledge_base = agent.knowledge_base.get_all_entries()

        # Generate response
        response = agent.process_consultation(patient_query)
        try:
            parsed_response = json.loads(response)
        except json.JSONDecodeError:
            print(f"Error decoding JSON for case {row['case_id']}. Response: {response}")
            parsed_response = {"error": "Invalid JSON response", "raw_response": response}
        time.sleep(delay)
        results.append({"case_id": row['case_id'], "response": parsed_response})

    # Save responses to JSON
    with open(output_json, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"Responses saved to {output_json}")  # Debugging statement

    print(f"Processed {len(results)} cases. Output written to {output_json}.")

if __name__ == "__main__":
    agent = DoctorAgent()

    # Load all available case IDs for user reference
    with open(INPUT_CSV, newline='', encoding='utf-8') as csvfile:
        reader = list(csv.DictReader(csvfile))
        available_case_ids = [row['case_id'] for row in reader]
        print(f"Available case IDs: {', '.join(available_case_ids)}")

    # Prompt user for case IDs to process
    while True:
        case_ids_input = input("Enter case IDs to process (comma-separated): ").strip()
        if case_ids_input:
            case_ids = [case_id.strip() for case_id in case_ids_input.split(",")]
            if case_ids:
                break
        print("Invalid input. Please enter at least one case ID.")

    process_cases(INPUT_CSV, OUTPUT_JSON, agent, case_ids)
