"""Appel au modèle de langage, avec cache sur disque.

Avec une clé : le modèle commun du module, chez Groq. La clé est lue dans la variable
d'environnement GROQ_API_KEY, jamais dans le code.

Pour un autre service qui parle le même format (autre fournisseur, ou Ollama sur la
machine), on change les variables LLM_URL et LLM_MODELE, sans toucher au code.
"""
import hashlib
import json
import os
import time

import requests

from corpus import RACINE

URL_GROQ = "https://api.groq.com/openai/v1/chat/completions"
URL = os.environ.get("LLM_URL", URL_GROQ)
# Sans clé Groq, on rejoue les réponses du cache, faites avec gpt-oss-20b (voir README).
MODELE = os.environ.get("LLM_MODELE") or ("openai/gpt-oss-120b" if os.environ.get("GROQ_API_KEY") else "gpt-oss:20b")
SUR_LA_MACHINE = URL.startswith("http://localhost")  # pas de clé, mais plus lent
ATTENTE_MAX = 1200 if SUR_LA_MACHINE else 60  # secondes
CACHE = RACINE / "cache" / "llm_cache.json"
ESSAIS = 3
compteur = {"appels": 0}  # appels réellement envoyés, à noter dans le rapport


def appeler(messages, cache=CACHE):
    """Renvoie le texte du modèle, ou None s'il n'y a ni clé ni réponse en cache."""
    demande = {
        "model": MODELE,
        "messages": messages,
        "temperature": 0,
        "max_tokens": 2000,
        "reasoning_effort": "low",
        "response_format": {"type": "json_object"},
    }
    empreinte = hashlib.sha256(json.dumps(demande, sort_keys=True).encode()).hexdigest()
    memoire = json.loads(cache.read_text(encoding="utf-8")) if cache.exists() else {}
    if empreinte in memoire:
        return memoire[empreinte]

    cle = os.environ.get("GROQ_API_KEY")
    if not cle and not SUR_LA_MACHINE:
        return None
    for essai in range(1, ESSAIS + 1):
        compteur["appels"] += 1
        reponse = requests.post(URL, headers={"Authorization": f"Bearer {cle}"} if cle else {},
                                json=demande, timeout=ATTENTE_MAX)
        if reponse.status_code != 429 or essai == ESSAIS:
            break
        time.sleep(float(reponse.headers.get("retry-after", 5)))
    reponse.raise_for_status()
    texte = reponse.json()["choices"][0]["message"]["content"]
    memoire[empreinte] = texte
    cache.parent.mkdir(exist_ok=True)
    cache.write_text(json.dumps(memoire, ensure_ascii=False, indent=1), encoding="utf-8")
    return texte
