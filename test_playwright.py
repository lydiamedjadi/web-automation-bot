"""
Premier test Playwright : ouvre un navigateur, va sur un site, recupere le titre.
"""

from playwright.sync_api import sync_playwright


def test_navigateur():
    with sync_playwright() as p:
        # 1. On lance un navigateur Chromium
        #    headless=False = on VOIT le navigateur s'ouvrir
        #    headless=True  = le navigateur tourne en arriere-plan (invisible)
        print("[1/4] Lancement du navigateur...")
        navigateur = p.chromium.launch(headless=False)

        # 2. On ouvre une nouvelle page (onglet)
        print("[2/4] Ouverture d'une page...")
        page = navigateur.new_page()

        # 3. On navigue vers un site
        print("[3/4] Navigation vers Hacker News...")
        page.goto("https://news.ycombinator.com")

        # 4. On recupere le titre de la page
        titre = page.title()
        print(f"[4/4] Titre de la page : {titre}")

        # On attend 3 secondes pour bien voir avant de fermer
        page.wait_for_timeout(3000)

        # On ferme le navigateur proprement
        navigateur.close()
        print("\n[OK] Test reussi !")


if __name__ == "__main__":
    test_navigateur()