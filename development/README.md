# AIGMos 1.9 — Development

**Active coderunner target:** [architecture and mechanism catalogue](../README.md), [WORKLIST](coderunner/WORKLIST.md), [HANDOVER](coderunner/HANDOVER.md). Reuse system mechanisms before adding new ones. The older dated foundation roadmap below is historical where superseded by current owner decisions; locked contracts remain authoritative.


## Backend/common manifest integration (2026-12-18)

See [integration checkpoint](BACKEND_MANIFEST_INTEGRATION.md). Runtime baseline `a087d9f6`; 0.6.10 CW model, checkpoint 0.1.3 eight actual selected primitive manifests with native registry correspondence; production admission still open. Existing foundation queue remains active; prior dated baseline counts are historical.

## Active restoration queue (2026-12-05, v0.2.0)

[FOUNDATION_WORKLIST_v0.2.0.md](FOUNDATION_WORKLIST_v0.2.0.md) is the active 74-task execution and status queue. [BASIC_CAPABILITY_AUDIT_v0.1.0.md](BASIC_CAPABILITY_AUDIT_v0.1.0.md) is evidence, not completion status. New-session handover: [AIGMos-1.9-handover-2026-12-05-v0.2.0.json](AIGMos-1.9-handover-2026-12-05-v0.2.0.json). Current checkpoint 2026-12-10: read DECISIONS (D-016–024), current LOCAL_RUNTIME section and handover. Owner retest expected 290; next flat View templates and exposes Panel, then resume foundation queue. Earlier task order/status notes below are historical. No canonical Model changes.


**Native testing:** `python3 AIGMos.py` → CS `test all` / `test input` / `test cs`. Separate `development_host.py` removed; older instructions referring to it are historical.

Tämä hakemisto kokoaa AIGMos 1.9:n **tavoitteet, tehtävät ja arkkitehtuuripäätökset**.

**Nykyinen aktiivinen työ:** AIGMos 1.8:n toiminnasta johdettava MicroPython-yhteensopiva Hardcore (vaihe 1). Sen jälkeen Core Modules, System Modules, Build Tool ja vasta lopuksi varsinainen ESP32-C6-build ja mittaukset. Katso ensisijainen [ROADMAP.md](ROADMAP.md).

- [ROADMAP.md](ROADMAP.md) — ensisijainen viisivaiheinen toteutusjärjestys ja C6:n Expose/Transport-valinnat
- [GOALS.md](GOALS.md) — taustatavoitteet ja aiemmat hyväksymiskriteerit (vaiheistusksessa ROADMAP.md on ensisijainen)
- [TODO.md](TODO.md) — toteutettava työ vaiheittain
- [DECISIONS.md](DECISIONS.md) — vahvistetut linjaukset ja avoimet päätökset
- [REUSED_SPECS.md](REUSED_SPECS.md) — ainoat aiemmista 2.0-määrityksistä säilytettävät kokonaisuudet: USER ja Expose
- [SYSTEM_MODULES.md](SYSTEM_MODULES.md) — 1.8:n hajallaan olevien SYSTEM-moduulien yhtenäistämis- ja migraatiomalli
- [VIEW_NAMING.md](VIEW_NAMING.md) — View on kompositio; nykyisille View-moduuleille valittu nimi Panel sekä migraatiokysymykset

- [RISKS.md](RISKS.md) — 1.8-lähdekoodista tunnistetut modularisoinnin riskit ja migraation estoehdot
- [DEPENDENCY_RULES.md](DEPENDENCY_RULES.md) — kerroksittaiset riippuvuussäännöt, ei piiloriippuvuuksia
- [CORE_SPLIT.md](CORE_SPLIT.md) — 1.8-koodista johdettu kovaytimen ja modularisoitavien osien hakemistopuu

**Nykyinen 1.9-primitiivijoukko (D-026):** `command / input / adapter / backend / panel`. Output on poistettu omana tyyppinään; sen effect-toiminnot siirretään Command-vastuulle, tarvittaessa erilliseen Backend-moottoriin. View on kompositio. Katso [Backend Module v0.1.0](../developer/contracts/AIGMos_1.9_Backend_Module_v0.1.0.json).

## Roadmap (järjestys)

**Voimassa oleva vaiheistus:** **Core → Core Modules → System Modules → Build Tool → ESP32-C6 Build**.

Katso [ROADMAP.md](ROADMAP.md). C6-buildissä Expose/Transport voidaan valita: Serial, Telnet sekä ehdollisesti Web + REST, jos todellinen laitteella mitattu resurssibudjetti riittää. Tämä korvaa aiemman kolmivaiheisen järjestyksen.

## Ehdoton riippuvuussääntö

**Piiloriippuvuuksia ei sallita.** Neljä moduulien riippuvuusluokkaa: **Core-moduuli → vain Core-alustan palvelut** (esim. `# → CORE.STATE`), ei toisia Core-moduuleita; **System → Core**; **AIGM User → Core ja System**, ei ulkoisia; **User → mitä tahansa**, mutta kaikki riippuvuudet on ilmoitettava manifestissa. Core-perusta erotetaan Core-moduuleista. Validointi hylkää sekä ilmoittamattomat että luokkarajoja rikkovat riippuvuudet. Pakollinen hyväksymisportti: [DEPENDENCY_RULES.md](DEPENDENCY_RULES.md).

## Rajat

- **AIGM** on alustariippumaton standardi; **AIGMos** sen tekninen referenssitoteutus.
- **TER** (Trigger → Event → Runner) on AIGMos:n sisäinen toimintamekanismi, ei AIGM-standardin pakollinen piirre.
- **HardCore:** INPUT, STATE, TER, CS ja EXPOSE. TER on yksi mekanismi, Trigger lukee STATE-tietoa, Event Trigger-tietoa ja käynnistää CS-käskyn; CS suorittaa, Runner ohjaa suoritusta. &-rutiinilistat kuuluvat perustaan. Ei EXP-riippuvuutta.
- **USE:** valinnaiset järjestelmämoduulit, esimerkiksi Full View ja Build Engine.
- **USER:** käyttäjän asentamat/kehittämät toiminnallisuus- ja Input-moduulit.
- **View ja Build Engine eivät ole Minimal Coren riippuvuuksia.**
- Dokumentoitu tavoite ei tarkoita valmista toteutusta: hyväksyntä edellyttää testinäyttöä.

## Työtapa

- Pidetään tehtävätila eksplisiittisenä: `[ ]` avoin, `[x]` valmis vain todennetun tuloksen jälkeen.
- Kirjataan todelliset riippuvuudet, alustarajoitukset ja mittaustulokset. Tuntemattomia ei päätellä nimistä tai hakemistorakenteesta.
- Muutokset, jotka muuttavat Coren rajoja, moduulivastuita tai roadmapia, kirjataan DECISIONS.md-tiedostoon.
- Nykyisen toteutuksen toimivuus varmennetaan regressiotestein ennen optimointia ja sen jälkeen. Vältetään tarpeetonta uudelleenkirjoitusta.
- Kehitystehtävät rajataan **AIGMos 1.9:n** tarpeisiin: nykyinen 1.8-koodipohja, optimointi, modularisointi, myöhemmin View ja Build.
- SYSTEM-moduulit organisoidaan yhtenäisen `system/library/`-juuren alle; moduulirakenne ja SYSTEM/USER-oikeudet pidetään erillisinä kysymyksinä.
- View tarkoittaa 1.9:ssä kokonaisen näkymän deklaratiivista rakennetta (nykyinen template), ei yksittäistä UI-moduulia. Pienemmille moduuleille on ehdotettu nimeä **Panel**; Panel-nimi on vahvistettu; vanhan locked USER-view-sopimuksen versioitu yhteensovitus on vielä auki.
- **Ainoa poikkeus aiemman 2.0-suunnittelun sivuuttamiseen:** säilytetään USER-moduulien viiden primitiivin malli sekä Expose-kokonaisuuden valmiit sopimukset. Katso REUSED_SPECS.md. Muuta 2.0-arkkitehtuuria ei tuoda mukaan.

Lähtöaineisto: *AIGMos 1.9 — sisäinen kompositio- ja self-projection-build-järjestelmä*, kehitysehdotus v0.1.0 (ei toteutusraportti).

**Nykyiset käyttöohjeet:** [LOCAL_RUNTIME.md](LOCAL_RUNTIME.md), viimeisin päivätty osio. Konfiguraatiot `config/config.json`, `config/exposes.json`, valitut `config/<owner>.json`. Kuvat eivät ole arkkitehtuurin normatiivinen lähde. Käytä Modelin sopimuksia ja kirjattuja omistajapäätöksiä; mahdolliset erot kirjataan näkyviin.
