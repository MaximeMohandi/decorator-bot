# Discord Decorator Bot

Un bot Discord pour un serveur entre amis qui ajoute des icônes aux noms des membres, des salons et des rôles sans jamais modifier le texte d'origine.

## Language

**Décoration**:
L'ajout d'une ou plusieurs icônes autour du nom d'origine d'un élément. Elle n'enlève ni ne remplace jamais de texte.
_Avoid_: Skin, thème, renommage

**Élément**:
Ce qui peut être décoré : un membre, un salon texte, un salon vocal ou un rôle.
_Avoid_: Cible, objet

**Catégorie**:
Un regroupement de salons dans le serveur. C'est un élément décorable, comme les rôles et les salons vocaux.
_Avoid_: Dossier, groupe

**Nom original**:
Le nom d'un élément tel qu'il était avant toute décoration par le bot, ou tel que son propriétaire l'a modifié depuis. Le bot le mémorise pour pouvoir le restaurer.
_Avoid_: Nom de base, nom brut

**Icône**:
Un emoji choisi au hasard par le bot pour décorer un élément.
_Avoid_: Emoji décoratif, symbole

**Préfixe**:
Une icône placée avant le nom original.

**Encadrement**:
Une icône avant et une icône après le nom original. Utilisé seulement si la longueur maximale du nom le permet ; sinon la décoration se limite au préfixe.
_Avoid_: Double décoration

**Décorer tout**:
La commande qui applique une décoration à tous les éléments existants du serveur.

**Nom décoré**:
Le nom d'un élément juste après sa décoration, tel que le serveur l'affiche réellement (et non tel que le bot l'a demandé : un salon texte, par exemple, voit ses espaces devenir des tirets). Le bot le mémorise pour reconnaître ce qu'il a lui-même ajouté.
_Avoid_: Nom final, nom décoré demandé

**Renommage externe**:
Un changement de nom d'un élément décoré, fait par quelqu'un ou quelque chose d'autre que le bot : le nom actuel ne correspond plus au nom décoré. Le bot n'y touche pas à la restauration ; à la prochaine décoration ou redécoration, le nom actuel devient le nouveau nom original. Les messages affichés disent « renommé par un humain ».
_Avoid_: Modification manuelle, conflit

**Restauration**:
Le retour d'un élément à son nom original, par retrait de la décoration ajoutée par le bot. Elle ne retire que ce que le bot reconnaît avoir ajouté, c'est-à-dire quand le nom actuel est encore le nom décoré ; en cas de renommage externe, l'élément est ignoré et le souvenir du bot reste intact.
_Avoid_: Undo, annulation, reset

**Redécoration**:
Le remplacement de la décoration d'un élément par une nouvelle icône tirée au hasard. Limitée à une fois par heure par élément.
_Avoid_: Reroll, refresh
