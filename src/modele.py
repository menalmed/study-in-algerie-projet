"""Appel au modèle commun openai/gpt-oss-120b (Groq), avec cache sur disque."""
import hashlib
import json
import os
import time
from pathlib import Path

import requests

URL = "https://api.groq.com/openai/v1/chat/completions"
MODELE = "openai/gpt-oss-120b"
CACHE = Path(__file__).resolve().parent.parent / "cache_llm"


def demander(consigne, message):
    """Renvoie la réponse du modèle, ou None si elle n'est ni en cache ni accessible sans clé."""
    corps = {"model": MODELE, "temperature": 0, "max_completion_tokens": 1200,
             "messages": [{"role": "system", "content": consigne},
                          {"role": "user", "content": message}]}
    empreinte = hashlib.sha256(json.dumps(corps, sort_keys=True).encode()).hexdigest()[:20]
    fichier = CACHE / f"{empreinte}.json"
    if fichier.exists():
        return json.loads(fichier.read_text(encoding="utf-8"))["reponse"]

    cle = os.environ.get("GROQ_API_KEY")
    if not cle:
        return None
    for essai in range(3):
        reponse = requests.post(URL, json=corps, timeout=60,
                                headers={"Authorization": f"Bearer {cle}"})
        if reponse.status_code != 429:
            break
        if essai < 2:
            time.sleep(10 * (essai + 1))   # quota par minute dépassé : on attend
    reponse.raise_for_status()
    texte = reponse.json()["choices"][0]["message"]["content"]
    CACHE.mkdir(exist_ok=True)
    fichier.write_text(json.dumps({"message": message, "reponse": texte},
                                  ensure_ascii=False, indent=2), encoding="utf-8")
    return texte
