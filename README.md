# Buurtmelding

Een webapp waarmee bewoners problemen in de openbare ruimte melden, zoals grofvuil, een kapotte lantaarnpaal of een gat in de stoep. Je klikt op de kaart waar het is, kiest wat er aan de hand is en verstuurt de melding. Een medewerker zet de melding daarna stap voor stap op "in behandeling" en "afgehandeld".

Ik heb dit gemaakt voor een open sollicitatie bij de gemeente Amsterdam. Ik studeer in Amsterdam-Zuidoost en wilde iets bouwen dat laat zien hoe software bewoners en de gemeente kan helpen.

## Wat het doet

- Kaart van Amsterdam (Leaflet + OpenStreetMap). Je klikt om de plek te kiezen.
- Melding maken met categorie en beschrijving
- **Controles:** de plek moet in Amsterdam liggen, de beschrijving moet minimaal 10 tekens zijn, de categorie moet bestaan
- **Vaste stappen voor de status:**
  ```
  nieuw → in behandeling → afgehandeld → heropend → in behandeling ...
  nieuw → afgewezen
  ```
  Je kunt geen stap overslaan. Van "nieuw" direct naar "afgehandeld" wordt geweigerd.
- Kleur per status op de kaart en in de lijst, en filteren op status
- REST API met automatische documentatie op `/docs`

## Techniek

- Python 3, FastAPI, Pydantic
- SQLite
- JavaScript, Leaflet, HTML en CSS
- pytest

## Starten

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows (op Mac/Linux: source .venv/bin/activate)
pip install -r requirements.txt
uvicorn meldingen.api:app --reload
```

Ga naar http://localhost:8000. De API-documentatie staat op http://localhost:8000/docs.

Tests:

```bash
python -m pytest
```

## Keuzes die ik heb gemaakt

- De regels (`meldingen/rules.py`) staan apart van de API en de database. Zo zijn ze makkelijk te testen en te lezen, ook voor iemand die niet programmeert.
- Of een plek in Amsterdam ligt, controleer ik met een rechthoek om de stad. Dat is niet precies (een stukje Amstelveen valt er ook in), maar het houdt duidelijk foute invoer tegen. Een betere manier is de echte gemeentegrens als GeoJSON gebruiken.
- De beschrijving zet ik in de lijst met `textContent` en niet met `innerHTML`, zodat niemand een script in een melding kan stoppen.

## Wat ik nog wil verbeteren

- Een foto toevoegen aan een melding
- Inloggen voor medewerkers, zodat bewoners de status niet zelf kunnen veranderen
- Een bewoner een mail sturen als de melding is afgehandeld
- De echte gemeentegrens gebruiken in plaats van een rechthoek
