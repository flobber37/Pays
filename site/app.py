# Projet Flask
# Lancer ce programme, puis ouvrir l'adresse http://127.0.0.1:5000 dans un navigateur.
# Après une modification de ce fichier, relancer le programme : l'ancien serveur s'arrête tout seul.

import io
import os
import sqlite3

import matplotlib
matplotlib.use("Agg")              # matplotlib dessine dans une image, sans ouvrir de fenêtre
import matplotlib.pyplot as plt
from flask import Flask, render_template, request, redirect, send_file

app = Flask(__name__)

# la base est cherchée dans le même dossier que ce programme
BASE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "pays.db")


# Outils

def lire(requete, parametres=()):
    """Exécute une requête SELECT et renvoie la liste des lignes du résultat."""
    connexion = sqlite3.connect(BASE)
    curseur = connexion.cursor()
    curseur.execute(requete, parametres)
    lignes = curseur.fetchall()
    connexion.close()
    return lignes


def modifier(requete, parametres=()):
    """Exécute une requête INSERT, UPDATE ou DELETE et enregistre la modification."""
    connexion = sqlite3.connect(BASE)
    curseur = connexion.cursor()
    curseur.execute(requete, parametres)
    connexion.commit()
    connexion.close()


def envoyer_figure():
    """Envoie au navigateur le graphique matplotlib en cours, sous forme d'image PNG."""
    image = io.BytesIO()
    plt.tight_layout()
    plt.savefig(image, format="png")
    plt.close()
    image.seek(0)
    return send_file(image, mimetype="image/png")


# Pages du site

@app.route("/")
def accueil():
    return render_template("accueil.html")

@app.route("/pays")
def pays():
    continent_choisi = request.args.get("continent", "")       # choix du menu déroulant, "" si aucun
    if continent_choisi == "":
        pays = lire("""
            SELECT pays.code, pays.nom, pays.drapeau, pays.superficie, Continent.nom
            FROM Pays
            JOIN Continent ON Pays.id_continent = continent.id_continent
            ORDER BY Pays.nom;
        """)
    else:
        pays = lire("""
            SELECT Pays.code, Pays.nom, Pays.drapeau, Pays.superficie, continent.nom
            FROM Pays
            JOIN Continent ON Pays.id_continent = continent.id_continent
            WHERE continent.nom = ?
            ORDER BY Pays.nom;
        """, (continent_choisi,))
    pays1 = lire("SELECT * FROM pays;")
    return render_template("pays.html", pays=pays, nombre=len(pays),
                           pays1=pays1, continent_choisi=continent_choisi)

@app.route("/pays/<code>")
def fiche(code):
    lignes = lire("""
        SELECT Pays.code, Pays.nom, Pays.drapeau, Pays.superficie, Pays.enclave, pays.membre_onu
        FROM pays
        WHERE Pays.code = ?;
    """, (code,))
    if len(lignes) == 0:
        return "Aucun pays ne porte ce code.", 404
    code1=str(code)
    fronts = lire("""
        SELECT Pays.nom
        FROM pays
        JOIN Frontiere ON frontiere.code_pays = pays.code
        WHERE Frontiere.code_voisin = ?;
    """, (code1,))
    front_pays=[]
    for i in fronts:
        front_pays.append(i[0])
        
    pays_Langues = lire("""
        SELECT Langue.nom
        FROM Langue
        JOIN pays_Langue ON Langue.code = pays_Langue.code_Langue
        WHERE pays_Langue.code_pays = ?;
    """, (code,))
    continent = lire("""
        SELECT Continent.nom
        FROM continent
        JOIN pays ON pays.id_continent = continent.id_continent
        WHERE pays.code = ?;
    """, (code,))
    cont = ", ".join([t[0] for t in continent])
    return render_template("paysinfo.html", pays=lignes[0],fronts1=front_pays,pays_langue=pays_Langues, cont=cont)



if __name__ == "__main__":
    # serveur.py lance le site, après avoir arrêté un ancien serveur resté ouvert
    from serveur import lancer
    lancer(app)


