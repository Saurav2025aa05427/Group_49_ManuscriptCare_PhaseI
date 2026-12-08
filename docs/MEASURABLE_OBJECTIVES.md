# Measurable Objectives

1. **Workflow coverage:** execute all seven normal conversational stages/use cases from registration through completion with no false-success response.
2. **Negative safety:** pass at least two invalid/edge scenarios where the backend rejects the request and the persisted workflow state remains unchanged.
3. **Context retention:** demonstrate at least one multi-turn interaction where a later request resolves the manuscript from session memory without repeating the ID.
4. **Intent evaluation:** achieve a documented holdout accuracy measurement on the fixed synthetic dataset using a reproducible random seed and test split.
5. **Reproducibility:** a clean clone with Python 3.11+ and `requirements.txt` must be able to install dependencies, start the FastAPI service and execute the automated test suite.
