# Compte rendu 1 (brouillon à relire et à adapter avant le dépôt)

**Réalisé.** 11 documents officiels archivés avec leurs fiches (minimum demandé : 8), de 2023 à
2026, dont 2 signalés « date inconnue ». Prototype de bout en bout : découpage en 76 passages,
recherche BM25, réponse qui cite le document, sa date et sa source, ou refus. 9 tests
automatiques passent.

**Preuve.** Dépôt https://github.com/menalmed/study-in-algerie-projet. Exemple : à « Quelle est la date limite de dépôt des
candidatures ? », le système affiche l'extrait de l'échéancier officiel (D04) et signale deux
dates : 30 juin 2026, puis prolongation au 15 septembre 2026.

**Difficultés.**
- « Quelle est la capitale du Japon ? » n'était pas refusée au départ, car le mot « capitale »
  existe dans le guide. Correction : les mots rares ou absents du corpus pèsent plus lourd.
- Trois questions légitimes sont refusées à tort, faute de synonymes (« coûte » / « coût »).
  La recherche par le sens doit corriger cela.
- La page des frais annonce 2026-2027, mais le barème lié porte 2025-2026.
- studyinalgeria.dz interdit la reproduction de son contenu : ses 5 documents ne sont pas dans
  le dépôt public, un script les télécharge.
- La rédaction par `openai/gpt-oss-120b` est codée, mais pas encore essayée avec une vraie clé.
  Nombre d'appels au modèle : 0.

**Usage de l'IA.** Claude Code a repéré et téléchargé les documents, rempli les fiches, écrit le
code, les tests et ce brouillon. [À compléter : ce que j'ai vérifié et modifié moi-même.]

**Suite.** 12 questions annotées, embeddings multilingues, comparaison avec BM25.

**Question.** Faut-il considérer le barème 2025-2026 comme valable pour 2026-2027, puisque la
page officielle y renvoie ?
