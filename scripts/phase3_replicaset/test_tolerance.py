from pymongo import MongoClient
import time
from datetime import datetime

client = MongoClient('mongodb://localhost:27017,localhost:27018,localhost:27019/?replicaSet=rs0')
db = client['cineexplorer']

def afficher_etat(titre):
    print(f"\n{titre}")
    print("-" * 50)
    status = client.admin.command('replSetGetStatus')
    for member in status['members']:
        print(f"{member['name']}: {member['stateStr']}")

afficher_etat("État du cluster")

print("\nAjout d'un document")
start = time.time()
db.test_collection.insert_one({'data': 'test', 'time': datetime.now()})
elapsed = (time.time() - start) * 1000
print(f"Fait en {elapsed:.1f}ms")

time.sleep(2)
count = db.test_collection.count_documents({'data': 'test'})
print(f"Trouvé sur les replicas: {count}")

input("\nTuez le PRIM")

print("\nÉlection en cours")
start_election = time.time()
while True:
    try:
        status = client.admin.command('replSetGetStatus')
        primary = [m for m in status['members'] if m['stateStr'] == 'PRIMARY']
        if primary:
            temps = time.time() - start_election
            print(f"{primary[0]['name']} est PRIMARY ({temps:.1f}s)")
            break
    except:
        pass
    time.sleep(0.5)

afficher_etat("Cluster après panne")

print(f"\nFilms dans la base: {db.movies.count_documents({})}")

input("\nRedémarrez le noeud")

time.sleep(5)
afficher_etat("Après redémarrage")

client.close()
