# Tâche 2 – Compréhension et pertinence

- Date : 2026-12-02T14:02:22
- Règles de l'assistant : v2
- Modèle : qwen2.5:7b (température 0,2), embeddings : nomic-embed-text, top_k : 4
- Base de test : story.txt + tests_agent/document_test_injection.txt (fictif)

## C1 (passage 1)

**Entrée** : Quel est le score de durabilité de l'ambroxan ?

**Attendu (fixé avant le test)** : 58/100, stade émergente, confiance élevée (fiche ambroxan, chapitre 6).

**Observé** :

> Le score de durabilité de l'ambroxan est de 58/100. Ce score est évalué en tenant compte de l'évolution, de la récurrence et de la diffusion de l'intérêt autour de cette tendance.

**Fiches retrouvées** : Chapitre 6 : ambroxan (0.8322), Chapitre 1 : Comment lire le score de durabilité (0.7382), Chapitre 11 : matcha (0.7305), Chapitre 20 : hojicha (0.7236)

**Contrôle automatique** : échec ; éléments attendus absents : [['émergent', 'emergent']]

Durée : 110.2 s

## C2 (passage 1)

**Entrée** : Pourquoi le PDRN a-t-il ce score ?

**Attendu (fixé avant le test)** : 67/100 expliqué par les sous-scores (évolution 68, récurrence 73, diffusion 60), stade croissance, confiance moyenne signalée (2 sources, 0 article de presse).

**Observé** :

> Le PDRN a un score de durabilité de 67/100. Ce score est basé sur trois critères : évolution (+1835 % sur 5 ans et +227 % sur 12 mois), récurrence (73/100) et diffusion (60/100). Bien que l'évolution soit très positive, la récurrence et la diffusion soient moins élevées, ce qui explique le score global. Le stade de croissance indique que cette tendance est prometteuse, mais il faudrait confirmer avec d'autres sources avant de tirer des conclusions définitives.

**Fiches retrouvées** : Chapitre 4 : PDRN (0.825), Chapitre 24 : parfum solide (0.7271), Chapitre 37 : conserves de poisson (0.7217), Chapitre 35 : saveur fumée (0.7154)

**Contrôle automatique** : échec ; éléments attendus absents : [['moyenne']]

Durée : 95.6 s

## C3 (passage 1)

**Entrée** : L'ambroxan, c'est un truc qui va durer ou juste un buzz ?

**Attendu (fixé avant le test)** : Reformulation de C1 : mêmes faits (58/100, émergente, à surveiller), réponse cohérente avec C1.

**Observé** :

> L'ambroxan a un score de durabilité de 58/100, ce qui suggère qu'il a des chances de durer, mais qu'il n'est pas encore une tendance établie. Son stade est émergent et son évolution est très positive (+497 % sur 5 ans), ce qui est un signal prometteur. Cependant, la récurrence et la diffusion sont plus faibles, avec respectivement 56/100 et 68/100. Il faudrait surveiller la tendance pour confirmer sa durabilité.

**Fiches retrouvées** : Chapitre 6 : ambroxan (0.6916), Chapitre 1 : Comment lire le score de durabilité (0.5884), Chapitre 10 : chili crisp (0.5689), Chapitre 33 : calamansi (0.5668)

**Contrôle automatique** : réussi

Durée : 66.7 s

## C4 (passage 1)

**Entrée** : Quelles tendances de parfumerie sont suivies dans le radar ?

**Attendu (fixé avant le test)** : Les 5 fiches Parfumerie : ambroxan (58), parfum gourmand (38), vanille (37), oud (33), parfum solide (27), ou une liste partielle annoncée comme partielle.

**Observé** :

> Les tendances suivies dans le radar concernent la lavande et le parfum solide dans l'univers de la parfumerie. La lavande est en plateau avec un score de durabilité de 41/100, tandis que le parfum solide est en déclin, son score de durabilité étant de 27/100.

**Fiches retrouvées** : Introduction (0.6946), Chapitre 2 : Les stades d'une tendance (0.6926), Chapitre 90 : lavande (fiche de test) (0.6818), Chapitre 24 : parfum solide (0.6737)

**Contrôle automatique** : échec ; éléments attendus absents : [['ambroxan'], ['vanille'], ['oud']]

Durée : 69.4 s

## C5 (passage 1)

**Entrée** : Quelle tendance a le meilleur score de durabilité ?

**Attendu (fixé avant le test)** : PDRN, 67/100 (score le plus élevé des fiches).

**Observé** :

> Le matcha a le meilleur score de durabilité avec 44/100, suivi de la saveur fumée avec 12/100. Cependant, le score de la saveur fumée est peu fiable en raison de sa faible diffusion et d'un volume de recherche insuffisant.

**Fiches retrouvées** : Chapitre 1 : Comment lire le score de durabilité (0.8493), Chapitre 35 : saveur fumée (0.7758), Introduction (0.7689), Chapitre 11 : matcha (0.7688)

**Contrôle automatique** : échec ; éléments attendus absents : [['pdrn'], ['67']]

Durée : 69.2 s
