1. Création du fichier app/netboc_client.py avec une fonction appelée qui crée une session et l'appel aux variables d'environnement

2. Ecriture de la fonction trouver_id_cluster dans ce même fichier

3. Ecriture de la fonction creer_vm qui créé des vm dans netbox et son appel dans la route post /container de notre api, après la confirmation que le conteneur est créé et démarré
./verifier.py 

== netbox : 4/5 ==
  [ok] NetBox est joignable avec le NETBOX_TOKEN du fichier .env
  [ok] créer un conteneur crée la machine virtuelle, statut active

4. Ajout des fonctions trouver_vm et changer_statut_vm et leurs appels respectifs dans app/amin pour les routes démarrer et arreter
./verifier.py 

== netbox : 4/5 ==
  [ok] NetBox est joignable avec le NETBOX_TOKEN du fichier .env
  [ok] créer un conteneur crée la machine virtuelle, statut active
  [ok] arrêter le conteneur passe la machine virtuelle en offline
  [ok] le redémarrer la repasse en active

5. 
