"""
Bot d'automatisation web : extrait les articles de Hacker News et les exporte en CSV.
Version pro : config YAML, gestion d'erreurs, logging.
"""

from playwright.sync_api import sync_playwright
from bs4 import BeautifulSoup
import csv
import yaml
import logging
import argparse
import os
import sys
from datetime import datetime


# === CONFIGURATION DU LOGGING ===

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler("bot.log", encoding="utf-8"),
        logging.StreamHandler(sys.stdout),
    ],
)
logger = logging.getLogger(__name__)


# === CHARGEMENT DE LA CONFIG ===

def charger_config(fichier="config.yaml"):
    """Charge le fichier de configuration YAML."""
    try:
        with open(fichier, "r", encoding="utf-8") as f:
            return yaml.safe_load(f)
    except FileNotFoundError:
        logger.error(f"Fichier de configuration introuvable : {fichier}")
        sys.exit(1)
    except yaml.YAMLError as e:
        logger.error(f"Erreur dans le fichier YAML : {e}")
        sys.exit(1)


# === RECUPERATION DU HTML ===

def recuperer_html(url, timeout_ms, headless):
    """Visite une URL avec Playwright et retourne le HTML complet."""
    logger.info(f"Recuperation du HTML de {url}")

    try:
        with sync_playwright() as p:
            navigateur = p.chromium.launch(headless=headless)
            page = navigateur.new_page()
            page.goto(url, timeout=timeout_ms)
            page.wait_for_load_state("networkidle")
            html = page.content()
            navigateur.close()
        return html

    except Exception as e:
        logger.error(f"Erreur lors de la recuperation de {url} : {e}")
        return None


# === EXTRACTION DES ARTICLES ===

def extraire_articles(html):
    """Parse le HTML et retourne une liste de dictionnaires d'articles."""
    logger.info("Extraction des articles")

    soup = BeautifulSoup(html, "html.parser")
    articles = []

    lignes_articles = soup.find_all("tr", class_="athing")

    for ligne in lignes_articles:
        try:
            titleline = ligne.find("span", class_="titleline")
            if not titleline:
                continue

            lien_titre = titleline.find("a")
            if not lien_titre:
                continue

            titre = lien_titre.get_text(strip=True)
            url_article = lien_titre.get("href", "")

            ligne_subtext = ligne.find_next_sibling("tr")
            score = 0
            commentaires = 0
            auteur = ""

            if ligne_subtext:
                span_score = ligne_subtext.find("span", class_="score")
                if span_score:
                    try:
                        score = int(span_score.get_text(strip=True).split()[0])
                    except (ValueError, IndexError):
                        score = 0

                lien_auteur = ligne_subtext.find("a", class_="hnuser")
                if lien_auteur:
                    auteur = lien_auteur.get_text(strip=True)

                for lien in ligne_subtext.find_all("a"):
                    texte = lien.get_text(strip=True)
                    if "comment" in texte.lower():
                        try:
                            commentaires = int(texte.split()[0])
                        except (ValueError, IndexError):
                            commentaires = 0
                        break

            articles.append({
                "titre": titre,
                "lien": url_article,
                "auteur": auteur,
                "score": score,
                "commentaires": commentaires,
                "date_extraction": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            })

        except Exception as e:
            # Si une ligne pose probleme, on log et on continue avec les autres
            logger.warning(f"Article ignore (erreur de parsing) : {e}")
            continue

    logger.info(f"{len(articles)} articles extraits")
    return articles


# === SAUVEGARDE CSV ===

def sauvegarder_csv(articles, dossier_sortie):
    """Sauvegarde la liste d'articles dans un fichier CSV horodate."""
    # On cree le dossier de sortie s'il n'existe pas
    os.makedirs(dossier_sortie, exist_ok=True)

    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    nom_fichier = os.path.join(dossier_sortie, f"hackernews_{timestamp}.csv")

    colonnes = ["titre", "lien", "auteur", "score", "commentaires", "date_extraction"]

    try:
        with open(nom_fichier, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=colonnes)
            writer.writeheader()
            writer.writerows(articles)

        logger.info(f"Resultats sauvegardes dans {nom_fichier}")
        return nom_fichier

    except IOError as e:
        logger.error(f"Erreur d'ecriture du fichier CSV : {e}")
        return None


# === AFFICHAGE DU RESUME ===

def afficher_resume(articles, top_n):
    """Affiche les meilleurs articles par score."""
    if not articles:
        logger.warning("Aucun article a afficher")
        return

    print("\n" + "=" * 80)
    print(f"  TOP {top_n} DES ARTICLES PAR SCORE")
    print("=" * 80)

    tries = sorted(articles, key=lambda a: a["score"], reverse=True)

    for i, article in enumerate(tries[:top_n], 1):
        print(f"\n{i}. {article['titre']}")
        print(f"   Score        : {article['score']} points")
        print(f"   Commentaires : {article['commentaires']}")
        print(f"   Auteur       : {article['auteur']}")
        print(f"   Lien         : {article['lien'][:70]}...")

    print("\n" + "=" * 80)


# === FONCTION PRINCIPALE ===

def main():
    # 1. Parser les arguments en ligne de commande
    parser = argparse.ArgumentParser(description="Bot de scraping de Hacker News")
    parser.add_argument("--url", help="URL a scraper (sinon: celle du config.yaml)")
    parser.add_argument("--config", default="config.yaml", help="Fichier de config YAML")
    args = parser.parse_args()

    # 2. Charger la configuration
    config = charger_config(args.config)

    # 3. Determiner l'URL : argument > config > erreur
    url = args.url or config.get("url_par_defaut")
    if not url:
        logger.error("Aucune URL fournie")
        sys.exit(1)

    logger.info("=" * 60)
    logger.info(f"DEMARRAGE DU BOT - URL : {url}")
    logger.info("=" * 60)

    # 4. Recuperer le HTML
    html = recuperer_html(
        url=url,
        timeout_ms=config.get("timeout_ms", 15000),
        headless=config.get("headless", True),
    )

    if not html:
        logger.error("Echec de la recuperation du HTML. Arret du bot.")
        sys.exit(1)

    # 5. Extraire les articles
    articles = extraire_articles(html)

    if not articles:
        logger.warning("Aucun article extrait")
        sys.exit(0)

    # 6. Sauvegarder en CSV
    fichier_csv = sauvegarder_csv(articles, config.get("dossier_sortie", "./resultats"))

    # 7. Afficher le resume
    afficher_resume(articles, config.get("top_n", 5))

    logger.info("Bot termine avec succes")


if __name__ == "__main__":
    main()