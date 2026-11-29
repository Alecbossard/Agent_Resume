# Agent Resume

**Un profil vérifié + une offre choisie → un CV ciblé, une lettre et une analyse des écarts.**

Une méthode simple pour préparer une candidature avec Codex : des fichiers locaux,
des règles de rédaction et quelques commandes Python. Les documents sont adaptés
à votre expérience réelle, sans inventer de compétences ou de résultats.

[English quick start](README.en.md) · [Installation détaillée](docs/SETUP.md) ·
[Règles CV](rules/resume_rules.md) · [Guide lettre](COVER_LETTER_GUIDE.md)

## Ce que fait le projet

- Guide l'agent pour traiter **une seule offre explicitement sélectionnée**.
- Relie les exigences aux preuves du profil : VERIFIED, PARTIAL ou GAP.
- Prépare un nouveau CV et sa lettre avec sources LaTeX et PDF destinés au recruteur.
- Aide à vérifier les pages, extraire le texte et inspecter le rendu.
- Garde le profil, les offres et les candidatures hors du suivi Git par défaut.

La rédaction est réalisée par l'agent dans votre session. Les scripts ne font
aucun appel à un modèle ou à un service externe. Ils ne cherchent pas d'offres et
n'envoient aucune candidature. ResuMax est optionnel ; aucune connexion MCP ni clé
API n'est nécessaire aux scripts.

## Exemple fictif reproductible

Maya postule à un stage en logiciel robotique. L'exemple montre comment son
expérience en simulation répond aux exigences Python et tests, et comment le
dossier signale le manque d'expérience sur robot physique.

> **Extrait du CV** — Wrote a Python utility to compare simulator telemetry with
> reference trajectories and flag missing timestamps.

| Entrées | Analyse | Documents |
| --- | --- | --- |
| [Profil](docs/example/profile.md) et [annonce](docs/example/offer.md) | [Preuves et écarts](docs/example/proposal.md) | [CV LaTeX](docs/example/resume.tex), [lettre LaTeX](docs/example/cover_letter.tex) et [contrôle](docs/example/qa.md) |

Avec LaTeX et Poppler installés, lancez `python scripts/demo.py` depuis la racine.
Le script produit les deux PDF, le texte extrait et les images de contrôle dans
un nouveau dossier `tmp/resume-demo-*/` ignoré par Git.
Les exécutions réussies de [GitHub Actions](https://github.com/Alecbossard/Agent_Resume/actions/workflows/checks.yml)
fournissent aussi les deux PDF et le rapport à télécharger sous `fictional-application`.

## Démarrer

Prérequis : Git, Python **3.10+**, un agent ayant accès au dossier (Codex recommandé),
et, pour les PDF, LaTeX + les outils Poppler. Voir le [guide par système](docs/SETUP.md).

### 1. Cloner et initialiser

```sh
git clone https://github.com/Alecbossard/Agent_Resume.git
cd Agent_Resume
python scripts/workflow.py init
```

Selon votre système, utilisez `python3` ou `py -3` à la place de `python`.
Aucun `pip install` n'est requis. `init` préserve les fichiers personnels existants.

### 2. Renseigner vos sources

Complétez `profile/master_profile.md` avec vos faits vérifiés : formation,
expériences, contributions personnelles, projets, compétences, dates et preuves.
Retirez les consignes du formulaire et les TODO ; supprimez les champs optionnels
inutiles ou indiquez « Not provided » si l'information manque. Une inconnue ne
devient jamais un fait.

Remplacez le contenu de `jobs/offers.md` par une véritable annonce, avec ce format :

```md
## [A001] Intitulé exact du poste

Company: Nom de l'entreprise
Location: Localisation indiquée dans l'annonce
Original URL: URL complète de l'annonce officielle

### Responsibilities
Texte original des missions.

### Required qualifications
Texte original des exigences.

### Preferred qualifications
Texte original des préférences, ou Not provided.
```

Vous pouvez ajouter d'autres offres avec des identifiants uniques, sans les faire
traiter ensemble. Un fichier `jobs/offers.docx` est aussi accepté et **prioritaire**
s'il existe : appliquez un style Word **Titre 1/2 (Heading 1/2)** à chaque en-tête
`[A001] Intitulé`. Le texte entre cet en-tête et le suivant constitue l'offre.
Les mentions d'un ID dans le corps ne sont pas des limites d'offre.

Pour construire votre profil avec l'agent, utilisez [ce prompt](prompts/01_profile.md)
et fournissez uniquement les documents que vous souhaitez partager avec lui.

### 3. Vérifier et sélectionner une offre

```sh
python scripts/workflow.py doctor
python scripts/workflow.py select A001
```

`doctor` signale les outils ou fichiers manquants ; les TODO du profil sont
bloquants. `select` refuse les doublons, les sources incomplètes et l'écrasement
d'une candidature existante. Il crée seulement `job.md`, `resume.tex` et
`cover_letter.tex` dans `applications/A001/` : aucun document n'est encore rédigé.

### 4. Demander la rédaction dans Codex

Ouvrez **ce dossier cloné** dans Codex, puis envoyez :

> Traite uniquement [A001] en suivant AGENTS.md. Prépare la proposition et la
> couverture VERIFIED/PARTIAL/GAP après vérification et capture de l'annonce
> officielle, puis un nouveau CV et sa lettre. Compile les
> deux, vérifie les faits, le texte extrait et le rendu visuel. Présente les
> documents et les limites ensemble. N'invente rien et n'envoie aucune candidature.

Suivez la [procédure de vérification](docs/OFFER_VERIFICATION.md) pour conserver
le texte complet dans le dossier privé de la candidature. Si l'annonce ne peut
pas être vérifiée, la rédaction attend une source officielle lisible.

Le [prompt complet](prompts/02_tailor.md) est également disponible. Remplacez
toujours A001 par votre ID. La sélection autorise la préparation complète sans
validation intermédiaire de la proposition ; l'agent demande les faits essentiels
manquants. Les consignes du projet se trouvent dans [AGENTS.md](AGENTS.md).

### 5. Compiler et contrôler les sources terminées

L'agent peut lancer ces commandes lui-même. Pour le faire manuellement :

```sh
python scripts/workflow.py build A001 --stem First_Last_TargetRole
python scripts/workflow.py qa A001
```

Remplacez `First_Last_TargetRole` par votre nom et un rôle court, par exemple
`Prenom_Nom_Data_Intern`. Les noms de fichiers utilisent des caractères ASCII ;
gardez l'orthographe correcte de votre nom dans les documents. Le script refuse
les sources contenant encore des TODO et les PDF déjà présents. Pour une révision,
déplacez les anciens PDF dans un sous-dossier `archive/` avant de reconstruire.

La vérification automatique contrôle les pages, la présence de texte et les
placeholders, puis produit texte et images dans `applications/A001/qa/`. **Lisez
le texte et inspectez chaque image**. Les faits, les liens, les 250–350 mots du
corps de lettre, la pertinence et la lisibilité restent à vérifier. Un contrôle
automatique réussi ne garantit pas l'acceptation par un ATS.

## Résultat attendu

```text
applications/A001/                 # dossier privé, ignoré par Git
  job.md                          # seulement l'offre sélectionnée
  offer-sources/                  # copies datées de l'annonce officielle
  proposal.md                     # rédigé par l'agent : choix, preuves et écarts
  resume.tex
  cover_letter.tex
  First_Last_TargetRole_CV.pdf
  First_Last_TargetRole_Cover_Letter.pdf
  qa.md                           # revue factuelle, éditoriale et visuelle
  qa/                             # vérifications automatiques, texte et images
  build/                          # compilation locale
```

Le format demandé par l'employeur prime. L'outil compile des PDF ; un DOCX demandé
doit être créé et vérifié séparément. Si les preuves ne suffisent pas pour une
lettre fiable, l'agent explique précisément le manque. Le couple `build`/`qa`
attend normalement les deux documents : en cas de lettre explicitement omise,
compilez le CV séparément et consignez les contrôles manuels.

## Confidentialité et partage

Ce dépôt contient uniquement des règles, des modèles vierges, des prompts et des
outils. `.gitignore` ignore les fichiers à la racine par défaut, sauf le toolkit
public. Gardez vos profils, CV originaux, offres, candidatures, recherches et
secrets dans les dossiers locaux prévus. Ne les déplacez pas dans `templates/`,
`docs/` ou `tests/`, et n'utilisez pas `git add -f` sur vos données.

**Ignoré par Git ne signifie pas invisible au service d'IA.** Les fichiers lus par
votre agent peuvent être transmis selon son fonctionnement et vos paramètres.
Les scripts Python restent locaux ; n'ajoutez pas de secrets au dépôt.

Avant de contribuer ou publier une modification :

```sh
python -m unittest discover -s tests -v
git add README.md README.en.md AGENTS.md COVER_LETTER_GUIDE.md CONTRIBUTING.md LICENSE .gitignore .gitattributes rules templates prompts scripts docs tests .github/workflows/checks.yml
python scripts/check_public.py --tracked
git diff --cached
```

Le garde-fou vérifie **le contenu de l'index Git** : chemins autorisés, adresses
email non fictives, chemins personnels absolus et quelques formats de secrets.
Il ne détecte pas toutes les données personnelles. La lecture du diff reste
nécessaire. Les nouveaux fichiers publics doivent être ajoutés à la liste
autorisée si nécessaire.

## Structure publique

| Emplacement | Rôle |
| --- | --- |
| `AGENTS.md` | Workflow et limites de l'agent |
| `rules/resume_rules.md` | Rédaction CV, intégrité, ATS et QA |
| `COVER_LETTER_GUIDE.md` | Rédaction et QA de la lettre |
| `templates/` | Formulaires vides et mises en page LaTeX |
| `prompts/` | Messages prêts à utiliser avec l'agent |
| `scripts/` | Initialisation, extraction, compilation, QA et garde-fou Git |
| `tests/` | Tests des limites d'offres, de la préservation et des garde-fous |
| `docs/SETUP.md` | Installation et dépannage |

Projet indépendant, sans affiliation à OpenAI ou ResuMax. Licence [MIT](LICENSE).
