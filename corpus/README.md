# Le corpus

13 documents officiels (ministère, université, ambassade), décrits dans [FICHES.md](FICHES.md).

- `originaux/` : les 10 documents publiés dans ce dépôt, tels qu'ils ont été téléchargés.
- `originaux_locaux/` : les 3 documents de studyinalgeria.dz (D11 à D13), **absents du dépôt**.
- `transcriptions/` : le texte du document D09, un scan, relu sur l'image.

## Conditions d'utilisation des sites

- **studyinalgeria.dz** : les [conditions d'utilisation](https://studyinalgeria.dz/pages/21664)
  interdisent de reproduire ou distribuer le contenu sans accord écrit. Le dépôt étant public, ces
  documents n'y figurent pas : `python src/collecte.py` les télécharge pour un usage local.
- **ambassade-algerie.ch** : mention « Tous droits réservés » en bas de page.
- **mesrs.dz** et **ummto.dz** : aucune condition de réutilisation repérée sur les pages collectées.
- Les fichiers `robots.txt` de ces sites, quand ils existent, n'interdisent pas les adresses collectées.

## Dates

Un document sans date imprimée ou affichée porte « date inconnue ». L'indice disponible (date du
fichier, événement cité) est noté à part et n'est pas présenté comme une date officielle.

## Contradictions repérées entre les sources

| Sujet | Versions |
|---|---|
| Photos d'identité pour l'inscription | 3 à l'UMMTO (D02, D03, D04), 4 sur la page du ministère (D06), 1 dans le guide Study in Algeria (D01) |
| Frais de formation (D12) | Le PDF est intitulé 2025-2026, la page du site qui y renvoie annonce 2026-2027 |
| Durée de séjour avec un visa | 90 jours cumulés sur 6 mois (D10), 90 jours par entrée et 180 jours par an pour les visas longs (D09, plus récent) |
| Calendrier UMMTO (D05) | Le titre de la période 3 indique « Août 2025 » dans un calendrier 2026 |

## Points à surveiller

- D09 et D10 viennent de l'ambassade d'Algérie en Suisse : un étudiant qui réside en Mauritanie doit
  confirmer auprès de l'ambassade d'Algérie à Nouakchott.
- D05 concerne les nouveaux bacheliers sur PROGRES. Les candidats de la plateforme Study in Algeria
  suivent l'échéancier D13.
- L'arrêté n° 1260 sur les équivalences (cité par D07) et le texte du décret 25-83 n'ont pas pu être
  téléchargés.
