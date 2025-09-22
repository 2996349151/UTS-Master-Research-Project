#!/usr/bin/env python3
"""
Doctor Agent - Medical Consultation System
==========================================

A straightforward doctor agent that combines:
- Doctor prompt for medical guidance
- Knowledge base for medical information
- Local LLM model for generating responses
- Output schema validation for structured results

Usage:
    python main.py
"""

from doctor_agent import DoctorAgent


def main():
    """
    Main entry point for the doctor agent application.
    """
    print("=" * 50)
    print("Doctor Agent - Medical Consultation System")
    print("=" * 50)
    
    # Initialize the doctor agent
    agent = DoctorAgent()
    
    # Check status of all components
    print("\nComponent Status:")
    status = agent.get_status()
    for component, state in status.items():
        print(f"  {component}: {state}")
    
    print("\nDoctor agent initialized successfully!")


if __name__ == "__main__":
    main()