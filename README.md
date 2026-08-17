# LOCK-it 24/7 Digitale Werkbon

Snelle mobiele werkbon voor spoedklussen. Tarieven worden uitsluitend via **Kantoor** beheerd per medewerker. De werkbon rekent automatisch de eerste 30 minuten + extra 15-minutenblokken, noodsluitwerk en materialen door.

## Render
- Maak een Web Service vanuit deze repo (Docker).
- Optioneel: voeg `DATABASE_URL` toe voor PostgreSQL. Zonder database-URL gebruikt de app SQLite voor tests.

## Eerste gebruik
1. Open `/kantoor`.
2. Voeg medewerkers en tarieven toe.
3. Open `/` en maak een werkbon.
4. Na opslaan: download Excel die gebaseerd is op `Slotambulance_Werkbon_met_medewerkertarieven.xlsx`.
