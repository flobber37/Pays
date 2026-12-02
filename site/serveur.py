# Lancement du site. Ce fichier n'est pas à modifier : app.py s'en sert dans ses dernières lignes.
#
# Un programme Flask mal arrêté peut laisser son serveur tourner en arrière-plan. Sous Windows,
# un nouveau lancement démarre alors sans erreur, mais le navigateur reçoit encore les pages et
# les images de l'ancien serveur : les modifications semblent ne pas être prises en compte.
# La fonction lancer arrête d'abord cet ancien serveur, puis lance le site.

import http.client
import socket
import sys
import time

PORT = 5000


def port_occupe():
    """Renvoie True si un serveur répond déjà sur le port du site."""
    with socket.socket() as s:
        return s.connect_ex(("127.0.0.1", PORT)) == 0


def arreter_ancien_serveur():
    """Demande à l'ancien serveur de s'arrêter, puis attend que le port soit libre."""
    try:
        connexion = http.client.HTTPConnection("127.0.0.1", PORT, timeout=3)
        connexion.request("POST", "/arret-du-serveur")
        connexion.getresponse()
    except OSError:
        pass                        # l'ancien serveur s'arrête sans répondre : c'est normal
    for _ in range(30):
        if not port_occupe():
            return True
        time.sleep(0.1)
    return False


def lancer(app):
    """Lance le site sur http://127.0.0.1:5000, après avoir arrêté un ancien serveur resté ouvert."""

    @app.route("/arret-du-serveur", methods=["POST"])
    def arret_du_serveur():
        raise KeyboardInterrupt     # un nouveau lancement arrête ce serveur, comme Ctrl+C

    @app.after_request
    def sans_cache(reponse):
        # le navigateur ne garde ni les pages ni les images : il les redemande toujours au serveur
        reponse.headers["Cache-Control"] = "no-store"
        return reponse

    @app.teardown_request
    def fermer_les_graphiques(erreur):
        # même après une erreur, le graphique suivant part d'une figure vide
        if "matplotlib.pyplot" in sys.modules:
            sys.modules["matplotlib.pyplot"].close("all")

    if port_occupe() and not arreter_ancien_serveur():
        print(f"Le port {PORT} est occupé par un programme qui ne s'arrête pas.")
        print("Fermer l'éditeur Python, ou terminer les programmes Python dans le Gestionnaire des tâches,")
        print("puis relancer ce programme.")
        sys.exit(1)

    # debug : les erreurs s'affichent dans le navigateur
    # threaded=False : une requête à la fois, car matplotlib ne dessine qu'un graphique à la fois
    app.run(port=PORT, debug=True, use_reloader=False, threaded=False)
