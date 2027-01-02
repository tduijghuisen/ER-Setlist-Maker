# Festival op Wielen zelfstandig live op festivalopwielen.nl (Strato)

Opdracht voor een Claude-sessie die in de Chrome van Teun kan. Vanessa's Strato-account staat daar al open. Deze versie vervangt het eerdere document en de eerdere zip.

## Doel
`https://festivalopwielen.nl` toont de nieuwe site en `https://festivalopwielen.nl/beheer/` het beheer. Alles draait op de webspace bij Strato, los van explosionrockets.com, GitHub en Cloudflare.

## Wat we weten (2 januari 2027)
- Het domein zit in **SmartWebsite Plus**, Strato's websitebouwer. Dat pakket heeft geen menu "Databases en webspace", dus eigen bestanden plaatsen kan daar niet.
- Het domein stuurt nu door naar `https://nezzevents.nl`. Die site lijkt ook met een websitebouwer gemaakt.
- `https://festivalopwielen.nl` heeft nog geen werkend SSL-certificaat.
- E-mail op het domein loopt via Strato (MX `smtp.rzone.de`). Op de site staat een Gmail-adres.

## Wat is nodig
Een Strato-**hostingpakket** met webspace, PHP 7.4 of hoger en SSL. Een database is niet nodig. Hosting Starter is genoeg (begin januari: € 3,50 per maand plus € 5 eenmalig; controleer de actuele prijs).

## Grenzen
- **Geen kosten zonder akkoord.** Bestel, wijzig of verhuis niets voordat Teun de prijs en gevolgen heeft gezien en ja zegt. Let ook op knoppen als "Kostenpflichtig umziehen".
- **Zeg niets op.** Ook SmartWebsite Plus niet.
- **Blijf van nezzevents.nl af**: geen bestanden, domein, certificaat of pakket daarvan wijzigen.
- **Overschrijf of verwijder niets** op de webspace.
- **Wijzig geen DNS-, MX- of e-mailinstellingen.**
- Vraag niet om wachtwoorden of de installatiecode en vul die niet in. Die stap doet Vanessa zelf.

## Stap 1: het juiste pakket vinden (alleen kijken)
Noteer:
1. Alle pakketten in het account en welk domein waarin zit.
2. Welk pakket het menu **Databases en webspace** heeft, welke PHP-versie daar staat en of er een SSL-certificaat vrij is.
3. Of er mailboxen op `@festivalopwielen.nl` bestaan.
4. De huidige omleiding van `festivalopwielen.nl` (doel en type).
5. Of `nezzevents.nl` in hetzelfde pakket zit als `festivalopwielen.nl`.

Kies daarna:

| Situatie | Route |
|---|---|
| Domein zit al in een pakket met webspace | Ga door naar stap 2. |
| Er is een pakket met webspace, maar het domein zit ergens anders | Het domein moet naar dat pakket verhuizen, via **Contracten > Domeinverhuizing**. Strato noemt € 20 per domein en meestal binnen 24 uur. **Leg dit eerst voor aan Teun.** |
| Er is geen pakket met webspace | Laat Teun of Vanessa aan Strato vragen of SmartWebsite Plus omgezet kan worden naar Hosting Starter, met behoud van domein en e-mail. Alternatief: Hosting Starter bestellen en het domein verhuizen. **Leg beide met prijs voor aan Teun.** |

**Let op bij een domeinverhuizing:** volgens Strato gaan e-mails daarbij verloren en moeten adressen opnieuw worden aangemaakt. Zijn er mailboxen, dan moet de mail eerst worden veiliggesteld.

Stop na stap 1 en meld je bevindingen, tenzij de eerste rij van toepassing is.

## Stap 2: uploaden
1. Open **Databases en webspace > Webspace beheren** in het gekozen pakket.
2. Maak in de hoofdmap een nieuwe map `festivalopwielen`, precies zo en in kleine letters. Bestaat die al en staat er iets in, stop dan en vraag het.
3. Upload de **inhoud** van de map uit `festivalopwielen-zelfstandig.zip`, met alle submappen. Strato kan een zip ook op de webspace uitpakken; dat gaat het snelst.
4. Lukt uploaden vanuit Chrome niet, vraag Teun dan het bestand zelf in het webspacevenster te slepen.

`index.php` moet direct in `/festivalopwielen/` staan, niet een map dieper. In totaal zijn het 33 bestanden. Controleer dat `beheer/prive/instellingen.php` erbij zit.

## Stap 3: domein koppelen
1. Ga naar **Domeinen > Domeinbeheer** en open via het tandwiel `festivalopwielen.nl`.
2. Vervang de externe omleiding naar nezzevents.nl door een **interne omleiding** naar `/festivalopwielen/`.
3. Controleer dat `http://festivalopwielen.nl` de site toont. Zie je PHP-code in plaats van de site, zet dan bij **PHP-versie** een actuele versie aan (8.x).

## Stap 4: slotje (SSL)
1. Wijs bij **Beveiliging > STRATO SSL** het certificaat toe aan `festivalopwielen.nl`. Is alleen een betaald certificaat mogelijk, vraag het dan eerst.
2. Wacht tot het actief is en zet pas daarna **SSL afdwingen** aan (301). Eerder aanzetten maakt de site onbereikbaar.

Het beheer werkt alleen via https, zodat het wachtwoord nooit onversleuteld wordt verstuurd.

## Stap 5: controleren
- [ ] `https://festivalopwielen.nl` en `https://www.festivalopwielen.nl` openen met slotje
- [ ] `http://festivalopwielen.nl` gaat vanzelf naar https
- [ ] Logo, foto's, lettertypen en bewegende achtergrond laden, ook op een smal scherm
- [ ] Data kloppen: Zevenbergen 17 april, Sint Willebrord 1 mei, Ridderkerk 29 mei
- [ ] `https://festivalopwielen.nl/beheer/` vraagt om een **installatiecode**, zonder foutmelding over opslaan
- [ ] `https://festivalopwielen.nl/beheer/prive/instellingen.php` toont een lege pagina. Zie je tekst, zet de omleiding dan terug en meld het direct.
- [ ] `https://nezzevents.nl` werkt nog zoals voorheen

Vul in het beheer niets in. Meld aan Teun dat Vanessa kan inloggen.

## Stap 6: Vanessa neemt het over
1. Teun geeft Vanessa de installatiecode. Vanessa opent `https://festivalopwielen.nl/beheer/`, vult de code in en kiest zelf een wachtwoord. De code werkt daarna niet meer.
2. Vanessa past iets kleins aan, publiceert en ziet het direct op de site staan.
3. Teun meldt aan de Claude Code-sessie van de site dat alles werkt. Die zet daarna het oude beheer uit.

## Later
- **Wachtwoord vergeten:** upload alleen `beheer/prive/instellingen.php` opnieuw uit de zip. De oorspronkelijke installatiecode werkt dan weer één keer. Teksten en foto's blijven staan.
- **Nieuwe versie van de site plaatsen:** overschrijf nooit `content.json`, `img/u/` en `beheer/prive/`. Daar staat Vanessa's werk.
- **Reservekopie:** download af en toe de hele map `festivalopwielen`.

## Terugdraaien
Zet **SSL afdwingen** uit en zet bij Domeinbeheer de omleiding naar `https://nezzevents.nl` terug, met het type uit stap 1. De geüploade map mag blijven staan.

## Terugmelden aan Teun
Meld de bevindingen uit stap 1, wat er is gewijzigd, de uitkomst per controlepunt en wat nog openstaat.
