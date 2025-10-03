from doctor_agent import DoctorAgent
import csv

if __name__ == "__main__":
    # Initialize the DoctorAgent with the path to the knowledge base
    kb_path = "knowledge_base"  # Adjust this path as necessary
    agent = DoctorAgent(knowledge_base_path=kb_path)

    # Select one case in cases.csv for testing using proper CSV parsing
    with open("cases.csv", 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        cases = list(reader)
        if not cases:
            raise ValueError("The cases.csv file must contain at least one case.")
        
        # Get the first case
        chosen_case = cases[15]

        # Create a comprehensive patient query from the case data
        patient_query = f"I am experiencing the following symptoms: {chosen_case['symptoms']}"

        # Add additional context if available
        if chosen_case['conditions'] and chosen_case['conditions'].lower() != 'none':
            patient_query += f". I have the following medical conditions: {chosen_case['conditions']}"

        if chosen_case['allergies'] and chosen_case['allergies'].lower() != 'none':
            patient_query += f". I am allergic to: {chosen_case['allergies']}"

        patient_query += f". I am {chosen_case['age']} years old."

        if chosen_case['pregnancy'].lower() == 'yes':
            patient_query += " I am currently pregnant."

    # Process the consultation and get a response
    print("Case ID:", chosen_case['case_id'])
    print("\nGenerated Patient Query:")
    print(patient_query)
    print("\n" + "="*50)
    
    response = agent.process_consultation(patient_query)
    print("Doctor Agent Response:")
    print(response)