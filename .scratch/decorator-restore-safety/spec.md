# Spec: Restauration fiable et protection contre les erreurs

Status: ready-for-agent

## Problem Statement

Lors des premiers essais réels, la restauration a signalé « renommé par un humain » pour 18 éléments sur 25 : Discord normalise les noms de salons texte (minuscules, tirets), donc le nom enregistré ne correspondait jamais au nom réel. Les refus de Discord (403) étaient avalés sans trace, avec un message unique couvrant trois causes différentes, et une base de données absente ou différente donnait un message trompeur. Les traitements de masse n'ont aucune garde contre les lancements simultanés ou les blocages.

## Solution

Rendre la **Restauration** sûre et diagnostiquable, selon les décisions prises en session de grilling (voir `GLOSSARY.md` : **Nom décoré**, **Renommage externe**, **Restauration**, et `docs/adr/0002-never-drop-records-without-restore.md`).

## Decisions

1. Sur Renommage externe, `/restaurer` et `/restaurer-tout` ignorent l'élément et conservent l'enregistrement (ADR 0002).
2. Pas de restauration par détection d'icônes dans le nom. Une base absente ou différente est rendue diagnostiquable : log au démarrage (chemin de la base, nombre d'enregistrements) et message « Non décoré par le bot » plus précis.
3. Un échec de renommage nomme sa cause quand elle est déterminable : propriétaire du serveur (impossible, pas une erreur à corriger), rôle du bot sous ou à égalité avec la cible, permission manquante, délai dépassé, autre. Chaque échec est loggé côté serveur (élément, type, cause).
4. Le rapport d'un traitement de masse regroupe les éléments par cause, avec leurs mentions, compteurs en tête, dans la limite de 2000 caractères.
5. Un seul traitement de masse par serveur à la fois ; une seconde commande est refusée avec un message. Chaque renommage a un délai maximum : au-delà, l'élément est en échec « délai dépassé » et le traitement continue. Pas de confirmation préalable.
6. Un élément supprimé du serveur voit son enregistrement purgé silencieusement lors d'un traitement de masse, avec une ligne dans le rapport (« N éléments disparus purgés »), sans compter comme échec.

## Out of Scope

Restauration à l'aveugle sans enregistrement ; sauvegarde automatique de la base ; nouvelle commande d'administration.
