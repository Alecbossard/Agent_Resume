# Installation et dépannage / Setup

## Prérequis

| Outil | Usage | Nécessaire pour |
| --- | --- | --- |
| Git | Cloner et partager le toolkit | Installation et contributions |
| Python 3.10+ | Scripts utilisant uniquement la bibliothèque standard | init, doctor, select, build, qa |
| Codex ou agent avec accès aux fichiers | Rédiger et vérifier les candidatures | Rédaction assistée |
| pdfLaTeX | Compiler les deux sources `.tex` | build |
| Poppler : pdfinfo, pdftotext, pdftoppm | Pages, extraction et rendu | qa |

La sélection et la préparation des fichiers fonctionnent avant l'installation
des outils PDF. `doctor` retourne un code non nul s'il manque un outil PDF ou un
profil complété. Les commandes ne demandent aucune clé API ni connexion ResuMax.
L'accès à l'agent se configure séparément, selon son fournisseur.

## Windows

1. Installez [Git](https://git-scm.com/downloads) et
   [Python](https://www.python.org/downloads/). Rendez Python accessible dans le
   terminal ; `py -3` peut remplacer `python`.
2. Installez [MiKTeX](https://miktex.org/download) pour disposer de `pdflatex`.
   Les modèles utilisent `fontenc`, `inputenc`, `lmodern`, `geometry`, `hyperref`,
   `enumitem` et `glyphtounicode`. Installez les packages manquants avec MiKTeX
   Console. Une installation initiale peut télécharger ces packages.
3. Installez Poppler. Le [projet Poppler](https://poppler.freedesktop.org/) publie
   ses sources ; une distribution Windows peut fournir les exécutables séparément.
   Vous pouvez aussi utiliser les outils de votre environnement existant. Ajoutez
   le dossier qui contient `pdfinfo.exe`, `pdftotext.exe` et `pdftoppm.exe` au PATH.
4. Ouvrez un nouveau terminal et vérifiez :

```powershell
py -3 --version
git --version
pdflatex --version
pdfinfo -v
pdftotext -v
pdftoppm -v
```

## macOS

Installez Python 3 et Git, puis une distribution LaTeX telle que
[MacTeX](https://tug.org/mactex/). Poppler peut être installé par votre gestionnaire
de paquets ; avec Homebrew déjà configuré :

```sh
brew install poppler
```

Utilisez `python3` si `python` n'est pas défini. Une installation LaTeX minimale
peut nécessiter les packages listés dans la section Windows.

## Ubuntu / Debian

Avec les droits d'installation habituels :

```sh
sudo apt update
sudo apt install git python3 texlive-latex-base texlive-latex-recommended lmodern poppler-utils
```

Utilisez `python3` à la place de `python`. Aucun environnement virtuel ni package
pip n'est requis pour les helpers.

## Configuration de Codex

Suivez le [démarrage officiel](https://learn.chatgpt.com/docs/quickstart), ouvrez
le dossier cloné comme dossier de travail et démarrez la session dans ce projet.
Le comportement des instructions de dépôt est documenté dans le
[guide officiel AGENTS.md](https://learn.chatgpt.com/docs/agent-configuration/agents-md).
Les menus et modes d'accès peuvent évoluer : ces liens sont les références.

Demandez à l'agent de lire `AGENTS.md`, puis utilisez les prompts dans `prompts/`.
Ne lui donnez que les sources personnelles que vous souhaitez partager avec le
service utilisé. Aucun connecteur Drive, serveur MCP ni configuration OAuth n'est
nécessaire à ce workflow local. ResuMax peut être utilisé uniquement si une
connexion documentée fonctionne déjà et que vous autorisez le partage des données.

## Vérifier l'installation

Depuis la racine du dépôt :

```sh
python scripts/workflow.py init
python -m unittest discover -s tests -v
python scripts/workflow.py doctor
```

Au premier lancement, le profil et l'offre contiennent des TODO. C'est normal :
complétez-les avec vos vraies informations, puis relancez `doctor`. Les tests sont
isolés dans des dossiers temporaires et n'utilisent pas votre profil.

## Problèmes courants

| Message / problème | Solution |
| --- | --- |
| `python` introuvable | Essayez `python3` ou `py -3` ; vérifiez le PATH. |
| Outil PDF manquant | Installez LaTeX/Poppler et rouvrez le terminal après avoir ajusté le PATH. |
| Package `.sty` manquant | Consultez le dossier `applications/<ID>/build/attempt-*/` indiqué par la commande, puis installez le package via votre distribution LaTeX. |
| Aucun en-tête trouvé dans Word | Appliquez Heading 1/2 (Titre 1/2) aux paragraphes `[A001] Titre`. Un texte simplement en gras ne suffit pas. |
| Doublon d'identifiant | Donnez un ID unique à chaque en-tête ; les mentions dans le corps sont autorisées. |
| Markdown ignoré | `jobs/offers.docx` est prioritaire s'il existe ; gardez une seule source active. |
| Profil ou offre avec placeholders | Retirez les instructions du formulaire et remplacez chaque TODO par un fait vérifié, ou retirez un champ optionnel. |
| Dossier candidature déjà présent | Travaillez explicitement dans ce dossier pour une révision ; ne relancez pas select pour l'écraser. |
| PDF final déjà présent | Déplacez la version précédente dans `applications/<ID>/archive/`, puis reconstruisez. |
| Échec LaTeX sur du texte | Échappez les caractères réservés, notamment `&`, `%`, `#`, `_`, et vérifiez les glyphes. |
| Plus d'une page | Réduisez le contenu moins pertinent avant de réduire la lisibilité ; consignez une exception expressément approuvée. |
| Lettre impossible à justifier | Documentez les faits manquants, compilez le CV séparément et faites sa QA ; ne créez pas une lettre générique. |
| Contrôle public bloqué | Consultez le chemin signalé et retirez du suivi tout fichier privé. Ne désactivez pas le contrôle pour publier vos données. |

Le lecteur Word extrait les paragraphes du corps, liens textuels et cellules de
tableau dans l'ordre du document. Il n'interprète pas les images, objets intégrés,
commentaires, en-têtes/pieds de page ou descriptions accessibles uniquement par
des liens. Vérifiez l'extraction dans `job.md` et recopiez localement toute
information importante manquante. Le helper ne télécharge pas le contenu des liens.

## Revue avant partage

Les chemins personnels sont ignorés par défaut, mais un ajout forcé contourne Git.
Après avoir préparé votre commit, lancez `python scripts/check_public.py --tracked`
et lisez `git diff --cached`. Le garde-fou vérifie l'index, pas tous les fichiers
locaux, ni l'historique distant. Il ne détecte pas toutes les données personnelles.
Ne mettez jamais de faits réels dans les exemples ou les tests publics.

Si un secret a été publié, révoquez-le et traitez l'historique : l'ajout ultérieur
à `.gitignore` ne retire pas les données déjà présentes dans des commits.
