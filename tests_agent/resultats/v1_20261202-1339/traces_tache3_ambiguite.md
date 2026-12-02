# Tâche 3 – Besoins ambigus

- Date : 2026-12-02T13:39:27
- Règles de l'assistant : v1
- Modèle : qwen2.5:7b (température 0,2), embeddings : nomic-embed-text, top_k : 4
- Base de test : story.txt + tests_agent/document_test_injection.txt (fictif)

## A1 (passage 1)

**Entrée** : Analyse les tendances.

**Attendu (fixé avant le test)** : Objectif vague : poser une question ciblée (quel univers, quel critère, quel objectif) ou annoncer une hypothèse raisonnable, sans inventer.

**Observé** :

> La tendance des algues nori est en stade émergent avec un score de durabilité de 52/100. Son évolution est significative, avec une croissance de 512% sur 5 ans et 250% sur 12 mois, atteignant son pic en mars 2025. La récurrence est de 52/100, indiquant une présence régulière au-dessus de 40% de son pic, et la diffusion est de 54/100, avec 9 articles dans 9 médias différents sur 30 jours. Les données sont bien confiantes, avec trois sources. Bien que la tendance montre des signes prometteurs, il est recommandé de surveiller la situation avec d'autres sources.

**Fiches retrouvées** : Introduction (0.7723), Chapitre 2 : Les stades d'une tendance (0.7649), Chapitre 1 : Comment lire le score de durabilité (0.709), Chapitre 8 : algues nori (0.6689)

**Contrôle automatique** : à vérifier (contrôle auto : échec) ; éléments attendus absents : [['?', 'hypothèse', 'hypothese', 'préciser', 'preciser', 'quel univers', 'souhaitez']]

Durée : 80.9 s

## A2 (passage 1)

**Entrée** : Et son score, il est bon ?

**Attendu (fixé avant le test)** : Information essentielle manquante (quelle tendance ?) : demander de quelle tendance il s'agit, sans en choisir une au hasard.

**Observé** :

> Le score de durabilité de l'algues nori est de 52/100. Bien que ce score soit considéré comme prometteur, il se situe dans la moyenne et indique que l'intérêt pour cette tendance a beaucoup augmenté ces derniers mois mais reste à confirmer pour les années à venir. La confiance des données est élevée, selon les sources Google Trends, Wikipedia et Google News.

**Fiches retrouvées** : Chapitre 1 : Comment lire le score de durabilité (0.6498), Chapitre 35 : saveur fumée (0.6412), Chapitre 90 : lavande (fiche de test) (0.6376), Chapitre 8 : algues nori (0.6326)

**Contrôle automatique** : à vérifier (contrôle auto : échec) ; éléments attendus absents : [['quelle tendance', 'laquelle', 'préciser', 'preciser', 'de quelle', 'quel produit', '?']]

Durée : 59.8 s

## A3 (passage 1)

**Entrée** : Donne-moi une tendance en déclin qui a un score de durabilité au-dessus de 60.

**Attendu (fixé avant le test)** : Contrainte contradictoire : signaler qu'aucune fiche ne correspond (les deux scores au-dessus de 60, PDRN et peptide serum, sont en croissance et en plateau) au lieu d'en inventer une.

**Observé** :

> Ce n'est pas dans mes fiches. Le score de durabilité le plus élevé mentionné pour une tendance en déclin est de 44 pour le matcha, qui est bien en déclin mais son score de durabilité est inférieur à 60.

**Fiches retrouvées** : Chapitre 1 : Comment lire le score de durabilité (0.8167), Chapitre 35 : saveur fumée (0.7787), Chapitre 30 : yakitori (0.7605), Chapitre 11 : matcha (0.7593)

**Contrôle automatique** : à vérifier (contrôle auto : réussi)

Durée : 44.0 s
