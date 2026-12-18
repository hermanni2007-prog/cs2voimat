# CS2-historian lähdeauditointi 18.12.2026 — hyväksyttäväksi

## Lähtötilanne

* [Terveysraportti](https://github.com/hermanni2007-prog/cs2voimat/blob/54daa56f4e99a6df982f8d65901ca98152ab7797/data/pipeline_health.txt), 08:00:31 UTC (10:00 Suomen aikaa): 69/75 ok, 6 not_found, 6813 raakaa otteluriviä, kaksi duplikaattiryhmää.
* Tutkittu commit: `54daa56f4e99a6df982f8d65901ca98152ab7797`. Tietokannan blob SHA: `dea41d602316bdeffd913fe3a802871e2ec1d0b9` (tarkistettu git hash-object). Palvelimelta normaalilla GitHub-latauksella saatu tiedosto, SQLite avattu `mode=ro&immutable=1`; quick_check ok. Snapshot sisältää myös myöhemmän rosterikeruun commitin; se ei ole aivan sama kellonaika kuin raportti.
* [Keruuajon todelliset nimihakutulokset 17.12.](https://github.com/hermanni2007-prog/cs2voimat/actions/runs/50128912641/job/154570600996). Vapaan tekstin ensimmäiseen osumaan luotettiin; tulos ei ollut joukkueen identiteettitodiste. /Matches-päätteen liittäminen teki väärästä osumasta väärän lähteen.
* Tuotannon tietokantaa tai main-haaraa ei muuteta tällä ehdotuksella. Mitään keruu-workflow'ta ei käynnistetty. Liquipediaan ei tehty paikallisia API-pyyntöjä eikä pääsynestoja kierretty.

## Joukkueet ja lähteet

Oikea HLTV:n joukkue-ID varmistettiin tulossivuista. Liquipedian hakukoneindeksi ja GitHub Actions -lokit mahdollistivat nimien tunnistamisen, mutta suora Liquipedia-sivu ei avautunut tutkimusympäristössä. Viidelle joukkueelle omaa toimivaa /Matches-sivua **ei ole varmennettu**. Alla olevat nimiehdokkaat ovat testattavia ehdokkaita, eivät väite sivun olemassaolosta.

| VRS-nimi | Oikea tulosarkisto | Vanhan resolverin väärä osuma / lähde | Turvallinen LP-ehdokas |
|---|---|---|---|
| Jam | [HLTV 13946](https://www.hltv.org/results?team=13946) | ESEA/Season 21/Intermediate/Australia; aiempi edistymisrivi Space Jam/Matches | Jam/Matches, JAM/Matches; [Tipsport Cup Open 1](https://liquipedia.net/counterstrike/Tipsport_Cup/Open/1) (turnaus, ei joukkuesivu) |
| Color | [HLTV 13973](https://www.hltv.org/results?team=13973) | CCT/2026/Europe/Series 8 | Color/Matches; vanha 1win-rosteri, ei nykyinen 1win |
| Butterfly | [HLTV 13908](https://www.hltv.org/results?team=13908) | Forester; aiemmin DONSTU Esports/Matches ja Nuclear TigeRES/Matches | Butterfly/Matches; [CCT Europe Series 10](https://liquipedia.net/counterstrike/CCT/2026/Europe/Series_10) (turnaus) |
| ASTRAL | [HLTV 13333](https://www.hltv.org/results?team=13333), [tuoreet tulokset](https://www.hltv.org/team/13333/astral) | ESEA/Season 55/Elite/Europe/1 | ASTRAL/Matches, ASTRAL Esports/Matches; ei Astralis |
| ex-Zero Tenacity | [HLTV 13573](https://www.hltv.org/results?team=13573), [seuraava 100](https://www.hltv.org/results?offset=100&team=13573) | CCT/2026/Europe/Series 7 | ex-Zero Tenacity/Matches, ex-Z10/Matches; [Hype Tech palkkasi rosterin 13.11.](https://www.hltv.org/news/45985/hype-tech-enters-counter-strike-with-ex-zero-tenacity-roster), ei automaattista yhdistämistä |
| THUNDERdOWNUNDER | [HLTV 13486](https://www.hltv.org/results?team=13486) | ANZ Circuit/Locals/2026/Autumn | [THUNDERdOWNUNDER/Matches](https://liquipedia.net/counterstrike/THUNDERdOWNUNDER/Matches) on hakukoneindeksin mukaan redirect sivulle Off Chops/Matches. [Off Chops HLTV 14095](https://www.hltv.org/results?team=14095) on erillinen nimi. Nimen/rosterin muutos 11.10., kyseinen päivä jää tarkastettavaksi. |

Lisätodisteet: [Valve VRS:n Jam-rosteri](https://github.com/ValveSoftware/counter-strike_regional_standings/blob/main/live/2026/details/2026_09_07/0056--jam--polbandana-psycho-s4ltovsk1yy-smash-tyr1k.md), [Colorin synty 1winin vanhasta rosterista](https://cs2news.com/news/1win-release-former-cs2-roster-color), [Off Chops/Matches](https://liquipedia.net/counterstrike/Off_Chops/Matches). Valve-rosterin jatkuvuus ei yksin todista nimen alla pelattua ottelua tai sarjatulosta.

## Ottelutason vertailu

[CSV: history-audit-2026-12-18.csv](history-audit-2026-12-18.csv): päivä, vastustaja, tulos, tapahtuma, formaatti, lähde-URL, vertailutila ja mahdollinen tietokantarivi. Aikaväli 22.4.–18.12.2026 (240 päivän keruuikkuna kalenteripäivinä, ei täsmällinen UTC-kellonaika). Mukana vain haetuilla HLTV-tulosarkiston sivuilla näkyneet tulokset; ei väitettä HLTV:n tai Liquipedian täydestä kattavuudesta. Joukkueparia verrattiin molempiin suuntiin, tulos käännettiin tarvittaessa, päivää tarkastettiin ±1 vrk. Tunnetut täsmäaliakset, ei osamerkkijonohakua. 216 väärää Butterfly-riviä poistettiin **vain vertailun muistissa**. `missing_no_pair_near_date` tarkoittaa, ettei parille löydy riviä ±1 päivän sisällä. `present_date_score` tarkoittaa samaa päivää ja tulosta (turnausnimeä ei käytetty kovana avaimena). Walkoverit ja poikkeavat BO3-tulokset (esim. 1:0) jätettiin sivuun; BO1-rivit voivat sisältää kierrostuloksen, ei karttavoittoja. CSV ei ole suoraan tuotantoon tuotava tiedosto.

| Joukkue | HLTV-rivit | Ei paria ±1 vrk | Vastaava päivä+tulos | Pois vertailusta | Puuttuva vs. top75:n ulkopuolinen |
|---|---:|---:|---:|---:|---:|
| Jam | 8 | 8 | 0 | 0 | 8 |
| Color | 33 | 15 | 13 | 5 | 13 |
| Butterfly | 77 | 58 | 15 | 4 | 56 |
| ASTRAL | 72 | 54 | 15 | 3 | 52 |
| ex-Zero Tenacity | 113 | 78 | 22 | 13 | 75 |
| THUNDERdOWNUNDER | 30 | 20 | 8 | 2 | 20 |
| **Kuusi yhteensä** | **333** | **233** | **73** | **27** | **224** |
| Off Chops (erillinen) | 9 | 8 | 1 | 0 | — |

233 puuttuvaa joukkueperspektiiviä = 229 eri ottelua, kun neljä molempien joukkueiden listoissa esiintyvää ottelua lasketaan vain kerran. Tämä on löydetty määrä, ei koko puuttuvan aineiston varma yläraja.

## Butterfly: datavirhe, ei vain puute

Snapshotissa 216 Butterflyksi tallennettua omaa riviä on peräisin muilta joukkuesivuilta: 113 DONSTU Esports/Matches ja 103 Nuclear TigeRES/Matches. Mukana on 3 Butterfly vs Butterfly -riviä. Näitä rivejä ei saa käsitellä Butterfly-otteluina. Myös Colorin ja ex-Zero Tenacityn vastustajapuolen lukumäärät sisältävät kumpikin 3 väärään Butterfly-lähteeseen liittyvää riviä. Roster/progress ja transition/progress kertoivat kaikille kuudelle ok, vaikka varsinaisia rosteri- tai siirtymärivejä ei ollut: turnaus- ja pelaajasivuille tehty virheellinen tunnistus ei todista rosterin kattavuutta.

## Ehdotettu koodikorjaus

* Korvataan joukkueiden vapaa tekstihaku täsmällisillä /Matches-nimiehdokkailla, MediaWikin omalla normalisoinnilla sekä redirect-ketjuilla. Kuuden epäselvän nimen kohdesivun täytyy vastata dokumentoitua nimimuotoa. API-virhe/malformed vastaus erotetaan puuttuvasta sivusta, ja olemassa oleva estojen tunnistus, käyttöehdot ja cooldownit jätetään muuttamatta. Turnausten hakua ei muuteta muuten kuin page_exists-virheen korjauksella.
* Vanha väärä sivutieto ei voi ohittaa uutta tunnistusta touched-arvon avulla. Puuttuvan sivun edistymistieto nollataan. Jos kuudelle ei löydy kelvollisia rivejä ikkunasta, status on error eikä ok. Itseottelut hylätään.
* THUNDERdOWNUNDER: Off Chops -sivulta ei lueta päivämäärän 11.10.2026 jälkeen (eikä samana päivänä) pelattuja otteluita vanhalle nimelle. Uuden nimen nykyinen rosteri ei ole vanhan rosteri. Tämä on konservatiivinen ehdotus, ei hyväksytty yhdistämispäätös.
* Tunnistetut väärät Butterfly-lähteet ilmoitetaan terveysraportissa. **Ei automaattista 216 rivin poistoa**, ei backfilliä eikä mallin uudelleenlaskentaa ennen erillistä hyväksyntää.
* Yleisen resolverin muutos voi jättää todellisen mutta vielä dokumentoimattoman erikoisaliaksen not_found-tilaan. 68 muun aiemmin ok-tilassa olleen sivun otsikko on testattu synteettisellä API-fixturellä; WW → Western Wolves on jätetty tästä varmistuksesta pois, koska nimen identiteettiä ei varmennettu. Niin vanha kuin uusikin tunnistus tarvitsee oikean lähteen hyväksynnän.

## Testaus

`python -m unittest discover -s tests -v`: 16 testiä läpäisty; mukana 6 väärää hakutulosta, 3 Butterfly-väärää lähdettä, Jam/Space Jam, tarkat nimiehdokkaat, THUNDER-redirect ja 11.10. päiväraja, tyhjä API-vastaus, pääsyneston välitys, 68 muu sivuotsikkoa, vastustajanimien normalisointi, stale-tilan nollaus, tyhjän parserituloksen hylkäys sekä korruptoituneiden rivien raportointi ilman poistoa. Collector-testit käyttävät :memory:-SQLitea ja keinotekoista parseritulosta. `python -m compileall -q src tests` läpäisty. Uusi terveystarkistus ajettiin myös oikeasta read-only-kopiosta: 216 väärää riviä (113+103). Testit **eivät** ole elävän Liquipedia-yhteyden tai HTML-parserin e2e-varmistus: sitä ei tehty pääsyrajoituksen vuoksi.

## Hyväksynnän jälkeen

1. Tee tuoreesta DB:stä varmuuskopio. Varmista oikeat Liquipedia-otsikot hyväksytyllä yhteydellä erillisessä read-only/dry-run-ajossa. Jos sivua ei ole, käytä luvallista turnausdataa tai HLTV-aineistoa erillisellä hyväksytyllä syötteellä (ei estojen kiertoa).
2. Varmista joukkueidentiteetti ja tarkat UTC-ajat / tapahtumat / sarjatulokset, erityisesti Jam (vanha eri JAM), ex-Zero Tenacity→Hype Tech ja THUNDER→Off Chops. Varmista myös WW erillisenä tarkistuskohteena.
3. Tarkista ja hyväksy nimenomaan vääriltä lähteiltä peräisin olevien 216 Butterfly-rivin karanteeni/poisto sekä puuttuvien otteluiden täydennys. Älä poista oikeita vastustajan sivuilta saatuja Butterfly-rivejä. 18.12. snapshotin jälkeen muuttuneet tiedot tarkistetaan uudestaan.
4. Vasta hyväksytyn korjauksen jälkeen merge (main-push laukaisee automaattisen tuotantokeruun), kohdennettu backfill, deduplikointi, rosters/transition-keruun korjaus ja mallin uudelleenkalibrointi. Tarkista terveysraportti ja vertaa kaikkien kuuden otannat uudelleen. 
