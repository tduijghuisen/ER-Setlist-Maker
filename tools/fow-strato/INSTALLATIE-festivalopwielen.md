# Festival op Wielen live zetten op festivalopwielen.nl (Strato)

Opdracht voor een Claude-sessie die in de Chrome van Teun kan. Vanessa's Strato-account staat daar al open.

## Doel
`https://festivalopwielen.nl` en `https://www.festivalopwielen.nl` tonen de nieuwe site uit `festivalopwielen.zip`, met een werkend slotje.

## Situatie op 2 januari 2027
- Het domein staat bij Strato en stuurt nu door naar `https://nezzevents.nl`.
- Er is nog geen werkend SSL-certificaat: `https://festivalopwielen.nl` geeft een fout.
- E-mail op het domein loopt via Strato (MX `smtp.rzone.de`).

## Wat zit er in de zip
Eén map `festivalopwielen/` met gewone bestanden. Geen database, PHP of installatie nodig.

| Onderdeel | Functie |
|---|---|
| `index.html` | de site, met alle teksten van 29 december erin |
| `content.json` | kopie van de inhoud, alleen ter referentie |
| `img/` | foto's, logo en achtergrondvideo |
| `beheer/` | stuurt door naar het bestaande beheer |

De site haalt bij elk bezoek de nieuwste teksten en foto's op van `https://explosionrockets.com/concept/fow/`. Daar publiceert Vanessa naartoe. Wijzigingen verschijnen dus vanzelf, zonder opnieuw te uploaden. Is die plek onbereikbaar, dan toont de site de versie uit de zip.

## Grenzen
- **Blijf van nezzevents.nl af**: geen bestanden, domeininstellingen of certificaat daarvan wijzigen.
- **Overschrijf of verwijder niets** op de webspace. Alles komt in een nieuwe map.
- **Wijzig geen DNS-, MX- of e-mailinstellingen.**
- **Koop, upgrade of verleng niets.** Kost een stap geld, stop dan en vraag Teun.
- Vraag niet om wachtwoorden en neem ze niet over. Is er opnieuw een login nodig, laat Teun dat doen.

## Stappen
De menunamen komen uit de Duitse Strato-hulp. In het Nederlandse scherm kunnen ze iets anders heten.

### 1. Eerst kijken
1. Noteer het pakket waar `festivalopwielen.nl` in zit en of daar **webspace** bij hoort.
2. Noteer de huidige omleiding (doel en type), zodat die terug te zetten is.
3. Kijk of er een gratis SSL-certificaat vrij is, of dat het al aan een ander domein hangt.

**Stop en meld het aan Teun** als het pakket geen webspace heeft, als het enige certificaat al in gebruik is, of als het domein in een ander pakket zit dan de webspace.

### 2. Uploaden
1. Open het webspacebeheer (**Databases en webspace > Webspace beheren**).
2. Maak in de hoofdmap een nieuwe map `festivalopwielen`, precies zo en in kleine letters. Bestaat die al en staat er iets in, stop dan en vraag het.
3. Upload de **inhoud** van de map uit de zip, inclusief de submappen `img/`, `img/u/` en `beheer/`.
4. Lukt uploaden vanuit Chrome niet, vraag Teun dan de uitgepakte map zelf in het webspacevenster te slepen.

`index.html` moet direct in `/festivalopwielen/` staan, niet in `/festivalopwielen/festivalopwielen/`. In totaal zijn het 14 bestanden.

### 3. Domein koppelen
1. Ga naar **Domeinen > Domeinbeheer** en open via het tandwiel de instellingen van `festivalopwielen.nl`.
2. Vervang de externe omleiding naar nezzevents.nl door een **interne omleiding** naar `/festivalopwielen/`.
3. Controleer `http://festivalopwielen.nl` voordat je verdergaat.

### 4. Slotje (SSL)
1. Ga naar **Beveiliging > STRATO SSL** (of **SSL beheren**) en wijs het gratis certificaat toe aan `festivalopwielen.nl`.
2. Wacht tot het certificaat actief is. Strato noemt geen vaste wachttijd.
3. Zet pas daarna **SSL afdwingen** aan, met een permanente omleiding (301). Eerder aanzetten maakt de site onbereikbaar.

### 5. Controleren
- [ ] `https://festivalopwielen.nl` en `https://www.festivalopwielen.nl` openen met slotje
- [ ] `http://festivalopwielen.nl` gaat vanzelf naar https
- [ ] Geen codescherm en geen balk "Conceptpresentatie"
- [ ] Logo, foto's en bewegende achtergrond laden, ook op een smal scherm
- [ ] Data kloppen: Zevenbergen 17 april, Sint Willebrord 1 mei, Ridderkerk 29 mei
- [ ] `https://festivalopwielen.nl/beheer/` komt uit op het inlogscherm
- [ ] `https://nezzevents.nl` werkt nog zoals voorheen

## Terugdraaien
Zet bij Domeinbeheer de externe omleiding naar `https://nezzevents.nl` terug (type zoals genoteerd in stap 1) en zet **SSL afdwingen** uit. De geüploade map mag blijven staan.

## Terugmelden aan Teun
Meld wat er is gewijzigd, de uitkomst per controlepunt en wat nog openstaat. Werkt alles, geef dat dan door aan de Claude Code-sessie van de site: die past daarna de knop "Bekijk de website" in het beheer aan, want die opent nu nog de conceptpagina.
