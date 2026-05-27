# 🤖 Web Automation Bot

Bot d'automatisation web qui pilote un navigateur Chromium pour extraire automatiquement des données depuis des sites web. Démontre l'utilisation de Playwright pour le scraping moderne de pages dynamiques.

## ✨ Fonctionnalités

- 🌐 **Pilotage automatisé** d'un navigateur Chromium avec Playwright
- 📊 **Extraction structurée** de données depuis des pages web (titre, score, auteur, commentaires)
- 💾 **Export CSV** avec horodatage automatique
- ⚙️ **Configuration YAML** (URL, timeout, dossier de sortie)
- 📝 **Logging professionnel** dans un fichier `bot.log`
- 🛡️ **Gestion d'erreurs robuste** (le script continue malgré les pannes)
- 🖥️ **Interface en ligne de commande** avec `argparse`

## 🛠️ Stack technique

- **Python 3.12**
- **Playwright** — automatisation du navigateur
- **BeautifulSoup** — parsing HTML
- **PyYAML** — chargement de la configuration
- **csv** & **logging** — modules standards Python

## 📦 Installation

```bash