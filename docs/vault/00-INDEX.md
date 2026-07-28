# Dokumentations-Vault

## Struktur

- `decisions/` - Architekturentscheidungen (ADRs)
- `journal/` - Arbeitsjournal und Fortschrittsberichte
- `skills/` - Wiederverwendbare Fähigkeiten und Komponenten

## Arbeitsregeln

1. DOKUMENTATIONS-VAULT: Lies zu Beginn JEDER Aufgabe docs/vault/00-INDEX.md 
   und folge nur den für die Aufgabe relevanten Links. Lies niemals das ganze 
   Vault. Falls das Vault noch nicht existiert, ist dessen Anlage deine erste 
   Aufgabe.

2. PFLICHT ZUR NACHVOLLZIEHBARKEIT: Eine Aufgabe gilt erst als fertig, wenn 
   betroffene Vault-Notizen und das Journal (docs/vault/journal/) aktualisiert 
   sind. Entscheidungen werden als ADR in docs/vault/decisions/ festgehalten, 
   nicht im Fließtext versteckt.

3. KÜRZE: Notizen max. ~100 Zeilen. Wissen verlinken statt duplizieren.

4. VERSIONIERUNG: Jeder abgeschlossene Arbeitsschritt wird committed und auf 
   GitHub gepusht. Commits: klein, atomar, aussagekräftige Messages.

5. FREIGABEN: Keine Implementierung ohne Freigabe des Plans. Lieber Rückfragen 
   stellen als Annahmen treffen.

6. STACK: Python 3.12, Docker Compose, keine externen Paid-Services. Einfach & 
   robust vor clever.