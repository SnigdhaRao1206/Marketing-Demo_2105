# Agentic Campaign Optimization Engine

A Streamlit workshop application that demonstrates how an AI-style agent can autonomously analyze marketing performance, identify underperforming segments, rewrite ad copy, and reallocate budget toward better outcomes.

## Project Structure

- `app.py` - Main Streamlit application entrypoint.
- `data/data_generator.py` - Generates dummy marketing campaign data and exports it to `marketing_data.xlsx`.
- `data/agent_logic.py` - Simulated agent logic for anomaly detection, creative recommendation, and budget reallocation.
- `marketing_data.xlsx` - Generated sample dataset for workshop reference.
- `requirements.txt` - Python dependencies.

## Key Workshop Features

- Interactive campaign dashboard with spend, conversions, and CPA charts.
- Automated anomaly detection for low CTR and high CPA segments.
- AI-style creative optimization with tailored headline and primary text variants.
- Budget reallocation engine that shifts spend away from underperformers and projects conversion lift.

## Getting Started

1. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```
2. Run the workshop app:
   ```bash
   streamlit run app.py
   ```
3. Open the app in your browser and explore the four pages.

## Notes

- The generator intentionally creates weak performance in 2-3 audience segments to make the agent's actions obvious.
- The app is designed for training and demonstration, so the AI behavior is simulated with explainable output.
