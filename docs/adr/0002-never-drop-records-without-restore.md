# Ne jamais supprimer un enregistrement sans restauration réussie

Un enregistrement de décoration (ADR 0001) n'est supprimé que dans trois cas : une restauration réussie, une nouvelle décoration ou redécoration qui le remplace, ou la disparition de l'élément du serveur. Quand la restauration constate un renommage externe (le nom actuel n'est plus le nom décoré), elle ignore l'élément et **garde l'enregistrement intact**.

Le nom original n'existe que dans cet enregistrement : si le bot se trompe en croyant à un renommage externe (comme avec la normalisation des noms de salons texte par Discord), supprimer l'enregistrement rendrait l'erreur irréparable. Le garder permet de corriger le bot puis de restaurer.

## Alternatives écartées

Supprimer l'enregistrement dès qu'un renommage externe est constaté (comportement initial) : l'élément repart proprement à la prochaine décoration, mais une fausse détection détruit définitivement le nom original.

## Conséquences

- Un enregistrement peut rester « périmé » tant que personne ne restaure ni ne redécore l'élément. `/décorer` et `/redécorer` le traitent déjà : le nom actuel devient le nouveau nom original.
- Un élément supprimé du serveur laisserait un enregistrement orphelin : les traitements de masse le purgent silencieusement et le signalent dans le rapport.
