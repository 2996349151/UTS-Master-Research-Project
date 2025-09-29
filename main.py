import csv
import json
from doctor_agent import DoctorAgent

INPUT_CSV = "cases.csv"
OUTPUT_JSON = "clean_response.json"

def test():
    agent = DoctorAgent()
    results = []
    with open(INPUT_CSV, newline='', encoding='utf-8') as csvfile:
        reader = csv.DictReader(csvfile)
        for case in reader:
            result = agent.process_case(case)
            results.append({"case_id": case["case_id"], "response": result})
    with open(OUTPUT_JSON, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
    print(f"Processed {len(results)} cases. Output written to {OUTPUT_JSON}.")

if __name__ == "__main__":
    test()
