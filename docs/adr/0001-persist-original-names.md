# Persister les noms originaux et décorés en base

Pour chaque élément décoré, le bot enregistre en SQLite son nom original, l'icône ajoutée et le nom décoré exact. La restauration ne retire la décoration que si le nom actuel est identique au nom décoré enregistré ; sinon l'élément est considéré comme renommé par un humain et n'est pas touché.

## Alternatives écartées

Détecter l'icône dans le nom par motif, sans rien stocker : plus simple, mais elle ne distingue pas un nom renommé par un humain d'un nom décoré, et risque d'écraser ou de corrompre un nom changé depuis. Elle ne permet pas non plus de restaurer le pseudo de serveur d'origine d'un membre (y compris l'absence de pseudo).

## Conséquences

Le bot dépend d'un fichier SQLite à conserver (volume Docker). Perdre la base empêche la restauration fiable.
