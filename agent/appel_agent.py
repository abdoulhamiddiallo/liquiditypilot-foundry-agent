"""Appel de l'agent LiquidityPilot depuis Python, avec le SDK Microsoft Foundry.

L'agent garde dans le portail ses instructions, son moteur d'audit, ses données et son
programme d'audit : ce script lui envoie deux questions dans la même conversation,
puis affiche ses réponses.

Le point de terminaison du projet se trouve sur la page Accueil du projet Foundry. Le script le lit
dans la variable d'environnement FOUNDRY_PROJECT_ENDPOINT ; pour un usage personnel, vous pouvez
aussi le coller dans POINT_DE_TERMINAISON ci-dessous (ne publiez jamais ce fichier ainsi modifié).

Prérequis :
    pip install "azure-ai-projects>=2.3.0" azure-identity
    az login
Puis :
    python agent/appel_agent.py
"""
import os
import sys

from azure.ai.projects import AIProjectClient
from azure.identity import DefaultAzureCredential

POINT_DE_TERMINAISON = os.environ.get("FOUNDRY_PROJECT_ENDPOINT", "")
NOM_AGENT = "liquiditypilot-bce"

if not POINT_DE_TERMINAISON:
    sys.exit("Indiquez le point de terminaison de votre projet Foundry (variable FOUNDRY_PROJECT_ENDPOINT ou POINT_DE_TERMINAISON).")

projet = AIProjectClient(endpoint=POINT_DE_TERMINAISON, credential=DefaultAzureCredential())

# Client relié à l'agent : instructions, moteur, données et programme sont ceux du portail
client = projet.get_openai_client(agent_name=NOM_AGENT)
conversation = client.conversations.create()

print("Question 1 : rapport d'audit complet (environ 60 secondes)\n")
reponse = client.responses.create(
    conversation=conversation.id,
    input="Rédige le rapport d'audit complet pour le comité d'audit.",
)
print(reponse.output_text)

# Question de suivi dans la même conversation : l'agent garde le contexte
print("\n\nQuestion 2 : simulation hors de la période d'entrée de la Bulgarie\n")
suite = client.responses.create(
    conversation=conversation.id,
    input="Simule l'audit hors de la période d'entrée de la Bulgarie, du 1er décembre 2025 au 28 février 2026.",
)
print(suite.output_text)
