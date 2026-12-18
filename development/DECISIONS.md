# AIGMos 1.9 — Architecture decisions

Tämä tiedosto erottaa **vahvistetut** linjaukset ehdotuksista ja avoimista suunnittelukysymyksistä. Kirjaus ei muuta AIGM- tai CW-standardia.

## Vahvistetut linjaukset

### D-001 — 1.9:n varsinainen kehitysrepo
**Päätös:** `Th3Hypn0tist/AIGMos-1.9` on 1.9-kehityksen repository.

### D-002 — Kehityksen vaiheistus
**Päätös:** (1) modularisoi Core ESP32-C6:lle; (2) integroi LMTS UI yhdeksi View-toteutukseksi; (3) toteuta build-työkalu tämän käyttöliittymän päälle.

### D-003 — Pakollinen Core
**Päätös:** INPUT, STATE, TER ja CS muodostavat Minimal Coren.

### D-004 — `&` kuuluu Coreen
**Päätös:** `&` on Runnerin olennainen, järjestetty komentolista (array). Se on pakollinen Core-toiminto, **ei** valinnainen USE-moduuli. Tämä täsmentää aiemman 1.9-kehitysehdotuksen avointa kohtaa.

### D-005 — Valinnainen View
**Päätös:** LMTS:n UI-komponentista tehdään yksi vaihtoehtoinen View-moduulin toteutus. Minimal Core ei tarvitse Full View'tä.

### D-006 — Build-työkalun sijoitus
**Päätös:** Build-työkalu tehdään LMTS-pohjaiseen View-toteutukseen. Build Engine pidetään erillisenä valinnaisena USE-moduulina, jonka toiminta ei saa riippua yksinomaan käyttöliittymästä.

### D-007 — Standardi ja toteutus erillään
**Päätös:** AIGM on alustariippumaton standardi; AIGMos on referenssitoteutus. TER on AIGMos:n mekanismi eikä AIGM-yhteensopivuuden ehto.

### D-008 — Nykyinen kehitysfokus on 1.8-pohjainen optimointi ja modularisointi
**Päätös:** 1.9 rakennetaan nykyisen AIGMos 1.8 -toteutuksen pohjalta. Ensimmäinen ja ainoa aktiivinen vaihe on 1.8:n riippuvuuksien kartoitus, Coren modulaarinen irrotus ja mitattava optimointi ESP32-C6-N16-tavoitetta varten. Uudelleenkirjoitus ei ole itseisarvo. LMTS View ja Build Engine jäävät myöhemmiksi 1.9-vaiheiksi.

### D-009 — Vain 1.9:n toteutustarpeet ohjaavat nykyistä kehitystä
**Päätös:** Ei oteta tulevien tuoteversioiden uusia moduleita, domain-kompositioita tai arkkitehtuurivaatimuksia tämänhetkiseen työlistaan. Valmis 1.9-modularisointi tuottaa myöhemmin uudelleenkäytettävän pohjan ilman ennakoivaa laajentamista.

### D-010 — Aiemmista määrityksistä säilytetään vain USER ja Expose
**Päätös:** Aiemmista 2.0-määrityksistä tuodaan AIGMos 1.9:ään **vain** (1) USER-moduulien järkeistetty viiden primitiivin malli sopimuksineen ja (2) Expose-kokonaisuus (nanoCMS + NetworkService). Näiden valmista määrittelytyötä ei toisteta. Lähdespesifikaatioiden sisältö ja Git-revisio on dokumentoitu [REUSED_SPECS.md](REUSED_SPECS.md). Kaikki muut 2.0-määritykset jäävät pois 1.9:n kehitysscopesta. Lähteen locked-tila ei tarkoita, että 1.9-integraatio olisi tehty.

### D-011 — SYSTEM-moduulien yhtenäinen hakemistorakenne
**Päätös:** 1.8:n hajallaan olevat SYSTEM-moduulien toteutukset ja omat resurssit kootaan yhden `system/library/`-juuren alle. View tarkoittaa jatkossa nykyistä deklaratiivista näkymätemplatea; sen pienemmät toteutusmoduulit saavat erillisen nimen (ehdotus: panel). Alkuperäinen alustava juurijoukko (D-026 korvaa outputs/-tyypin backends/-tyypillä): `system/library/{commands,inputs,outputs,adapters,panels}/<module_id>/` ja `system/library/views/<view_id>/`. Core-/engine-koodi ei muutu moduuleiksi pelkän polkusiirron vuoksi. SYSTEM- ja USER-moduulien oikeudet pidetään eksplisiittisesti erillään. Todelliset vanhat polut, lataajat sekä migraatio on kuvattu [SYSTEM_MODULES.md](SYSTEM_MODULES.md). Yhdenmukaistaminen on sovittu tavoite; lopullinen pienmoduulin nimi Panel on vahvistettu; tiedostomuoto on avoin ja migraatio on vielä toteuttamatta.

### D-012 — View tarkoittaa kompositiota, ei pienmoduulia
**Päätös:** 1.9:n **View** on nykyistä View-templatea vastaava kokonainen, deklaratiivinen näkymä, joka koostuu pienemmistä UI-moduuleista. Näiden UI-moduulien uudeksi nimeksi on vahvistettu **Panel**. Nykyinen `system/layout/modules/*.py` ja `system/library/layout/*.tmpl` erotetaan omiin tehtäviinsä. `view → panel` -tyyppimuutos poikkeaa aiemmasta lukitusta USER-sopimuksesta ja tehdään vain eksplisiittisenä, versionhallittuna 1.9-muutoksena. Ks. [VIEW_NAMING.md](VIEW_NAMING.md).

### D-013 — Panel on View'n komponenttimoduulin nimi
**Päätös:** View on deklaratiivinen kompositio, joka koostuu **Panel**-moduuleista. Käsite `widget` ei ole 1.9:n moduulityyppi eikä uusi nimi. SYSTEM- ja USER-puolella käytetään `panels/`-hakemistoa. Aiemman lukitun `type=view`-lähdesopimuksen muutokset dokumentoidaan 1.9-migraationa; alkuperäistä lähdesopimusta ei kirjoiteta uudelleen. View-tiedostopääte ja tarkka manifestimuoto jäävät avoimiksi.

### D-014 — Ei piiloriippuvuuksia (ehdoton arkkitehtuurisääntö)
**Päätös:** AIGMos 1.9 ei saa sisältää piiloriippuvuuksia. Kaikki moduulien, ajomoottorien ja Coren suorat riippuvuudet (koodi, palvelut, alusta, resurssit ja ehdolliset ominaisuudet) on määriteltävä eksplisiittisesti. Resolverin on voitava muodostaa koko transitiivinen riippuvuusverkko ja validoida kompositio ennen käynnistystä/buildiä. Ilmoittamaton tai ratkaisematon riippuvuus on **hard fail**, ei varoitus; valinnainen moduuli ei saa latautua tai tulla pakettiin valitsematta. SYSTEM-/USER-oikeudet eivät synny polusta. Yksityiskohdat ja verifiointi: [DEPENDENCY_RULES.md](DEPENDENCY_RULES.md). Päätös on vahvistettu; toteutus on vielä avoin.

### D-015 — Neljä moduulien riippuvuusluokkaa ja Core-perustan rajaus
**Päätös:** **Core-perusta** sisältää yhteiset julkiset palvelut (esim. `CORE.STATE`); **Core-moduuli** saa riippua vain tästä perustasta, ei toisesta Core-moduulista. `# → CORE.STATE` on sallittu. **System-moduuli** saa riippua Coresta. **AIGM User -moduuli** saa riippua Coresta ja Systemistä, mutta ei ulkoisista. **User-moduuli** saa riippua mistä tahansa, myös ulkoisista kirjastoista/palveluista. **Kaikki riippuvuudet ilmoitetaan kunkin moduulin manifestissa**, myös silloin kun luokka sallii ulkoiset riippuvuudet. Riippuvuus ei itsessään myönnä käyttöoikeuksia. Tarkka kerrosmatriisi ja validaattorin fail-ehdot: [DEPENDENCY_RULES.md](DEPENDENCY_RULES.md). Kirjattu sääntö ei tarkoita vielä toteutettua validointia.

### D-016 — Primitivisointi ennen migraatiota: sama toiminnallisuus toteutetaan vain kerran

**Päätös (2026-12-05):** Kaikki palautettavat toiminnot primitivisoidaan. Vanhoja komentototeutuksia ei kopioida yksi yhteen uusiksi moduuleiksi. 1.8:n lähdekoodi, omistajan arkisto, sopimukset ja testit ovat toimintasemantiikan lähteitä; 1.9:n nykyinen toteutus ja riippuvuusrajat määräävät sijoittelun ja käytettävät palvelut. Sama semanttinen toiminto toteutetaan yhdessä omistavassa primitiivissä ja sitä tarvitsevat kompositiot käyttävät sen määriteltyä rajapintaa. Olemassa olevaa primitiiviä käytetään ennen uuden toteuttamista. Kopiointi ei ole itsenäinen migraatiomenetelmä.

**Soveltaminen:** tunnista toistuvat operaatiot yli komentoperheiden, erota yhteinen toiminnallisuus komentokohtaisesta orkestroinnista ja omistajuusrajoista, määritä jokaiselle primitiiville yksi toteutusomistaja ja eksplisiittiset riippuvuudet. Säilytä aidosti eri semantiikat erillisinä. Yhteinen primitiivi ei tarkoita automaattista siirtoa HardCoreen, yleiskirjastoa kaikelle, uutta rekisteriä tai moduulirajojen ohittamista. CP/MP- ja valinnaisten buildien rajat sekä AC:n valtuutus säilyvät. Alkuperäisten testien vaatimukset säilytetään, yhteiset fixturet ja primitiivikohtaiset testit käytetään uudelleen; kompositioiden rajapinta- ja integraatiotestit säilytetään tarpeen mukaan.

**Kehitysportti:** ennen kunkin toiminnon toteutusta jäljitetään vaatimus → nykyinen/puuttuva primitiivi → omistaja → kuluttajat → riippuvuudet → testit. W00.03:n vaatimusmatriisi laajennetaan sisältämään tämä jäljitettävyys. Uutta rinnakkaista toteutusta ei luoda jo toteutetulle semantiikalle. Tarkat primitiivit johdetaan lähdeaineistosta, niitä ei keksitä ennakkoon.

### D-017 — TER ei tarvitse EXP:tä

**Päätös (2026-12-05):** TER ei tarvitse EXP:tä mihinkään. Tämä koskee koko TER-mekanismia, ei vain trigger-predikaatteja. TER:n toteutuksella, käyttöönotolla, testauksella ja build-sulkeumalla ei saa olla EXP-riippuvuutta. Triggerin predikaatit kuuluvat TER:iin (A19-010); TER käyttää olemassa olevaa CS-rajapintaa (A19-009). EXP on valinnainen System Lib (A19-025). EXP:n valinta tai puuttuminen ei saa vaikuttaa TER:n perustoiminnallisuuteen. Erillinen valinnainen CS-komento voi käyttää EXP:tä omana deklaroituna riippuvuutenaan, mutta se ei tee EXP:stä TER:n mekanismiriippuvuutta. Primitivisointi ei muuta tätä rajaa.

### D-018 — Portti kuuluu Expose-identiteettiin; myös USB

**Päätös (2026-12-06, omistaja):** Portti on osa identiteettiä, mutta portti voi olla myös USB. Expose-identiteettiä ei siis saa mallintaa pelkkänä protocol:name-parina tai rajata porttia TCP/UDP-kokonaislukuun. Yhteinen porttikäsittely kattaa myös fyysiset liitynnät; protokolla- ja porttikohtainen semantiikka säilyy omistajalla. Tämä on 1.9:n nimenomainen poikkeama pinnaatun Port Editor v0.2.0 -lähteen identiteettisäännöstä. Lähteen LOCKED-sopimusta ei muuteta. Tarkka osoiteserialisointi, USB-portin yksilöintitapa ja portinvaihdoksen elinkaarivaikutukset johdetaan lähteistä ennen toteutusta; niitä ei päätellä tästä tarkennuksesta yksin. Ei uusia oikeuksia identiteetin perusteella.

### D-019 — Expose-listan olennaiset tiedot

**Päätös (2026-12-06, omistaja):** Expose-listassa näkyvät IP/portti, palvelun nimi, käynnistysajankohta ja status. D-018:n mukaisesti portti voi olla myös USB. Käynnistysajankohta tarkoittaa palvelun käynnistymistä, ei listan päivityshetkeä. Toteutuksen lähtökohta: käytä Exposen todellista elinkaaritietoa, älä päättele palvelun identiteettiä tunnetusta porttinumerosta. IP:tä ei keksitä paikalliselle liitynnälle; tuntematonta käynnistysaikaa tai statusta ei esitetä todennettuna. Tarkka sarakeotsikointi, aikamuoto, pysäytetyn palvelun aikaleiman säilytys ja ulkopuolisten prosessien inventaarion laajuus eivät ole tässä päätöksessä lukittuja.

### D-020 — Suojattu konfiguraatiohakemisto

**Omistaja:** kaikki configit /config alle, Expose omaan exposes.json. Järjestelmädokumentti on `config/config.json`, Expose `config/exposes.json`; muut omistajat käyttävät valittua `config/<owner>.json`-dokumenttia. Tarkentaa A19-016:n aiempaa sijaintitulkintaa, ei muuta Modelia tässä kehityshaarassa. Ei vanhan juuripolun fallbackia eikä yleistä CS-tiedostopääsyä.

### D-021 — Puuttuva config.json laukaisee onboardingin

**Omistaja:** config.jsonin puute laukaisee onboardingin. Vain kanonisen järjestelmädokumentin puuttuminen ratkaisee. Olemassa oleva virheellinen dokumentti ei ole puuttuva. Interaktiivinen CP-host avaa olemassa olevan onboardingin; ilman TTY:tä ilmoitetaan onboarding-tarpeesta eikä tehdä automaattista provisiointia. Olemassa olevat owner-tiedostot ja vanha juuritiedosto säilytetään; olemassa oleva exposes.json on tässä vaiheessa onboardingissa read-only. Järjestelmädokumentti julkaistaan viimeiseksi eksplisiittisellä vahvistuksella. Ei automaattista migraatiota tai ylikirjoitusta.

### D-022 — Static HTML on valinnainen Expose

**Omistaja, tämän kehityskierroksen vaatimus:** "static html, lukee library/statichtml hakemiston ja exposee sen sellasenaan määriteltyyn porttiin joka on defaulttina staticille 80". Käynnistys ja pysäytys Expose-työkalun kautta. Käyttökohde on myös palvelin, ei vain localhost. Toteutettu CP-transportissa 7ca5827, konfiguraatio erotettu D-020:n mukaisesti 1967e8d. Nykyinen oletusbind 127.0.0.1, erikseen valittu bind_ip esim. 0.0.0.0; omistaja ei määrännyt uutta yleistä oletusbindia. Portti kuuluu identiteettiin (D-018). Ei WebEngine-, EXP-, MCP- tai tietokantavaatimusta. Staattinen HTTP ei ole CS-ingressi eikä nanoCMS. Ei väitettä MP- tai internet-tuotantovalmiudesta.

### D-023 — View-templatet ja Expose-paneeli

**Omistaja:** "view templatet on nyt hakemisto/view.tmpl, kun ne pitäs olla vaan nimi.tmpl"; "työkalu expose.tmpl ja paneelin nimi exposes". `system/library/views/<name>.tmpl` ja USER-puolen vastaava `library/views/<name>.tmpl` ovat tavoiterakenne; ei uutta .view-formaattia. Nykyiset cs, onboarding ja expose -templatet siirretään litteään nimeämiseen; kaikki aktiiviset latauspolut, valitut resurssit ja testit päivitetään. `expose.tmpl` koostaa `exposes`-Panelin, joka näyttää D-019:n neljä olennaista tietoa ja käyttää start/stop-toimintoja olemassa olevan CS:n kautta. Ei rinnakkaista lifecycle-tilaa, toista renderer-moottoria tai oikeuksia UI-sidonnan perusteella. Säilytä onboardingin paluu ja olemassa oleva MenuPanel-toiminnallisuus. Paneelin tarkka näppäimistöohjaus ja pre-BOOT-käynnistysrajat eivät ole tässä lukittuja. Toteutus avoin W05.02/03, W06.09, W08.02.

### D-024 — TER:n toiminnallinen suunta ja CS:n suoritusvastuu

**Omistaja 2026-12-09:** "triggerit lukee statea. eventit triggereitä ja ne käynnistää käskyn cs:ssä. CS = runner käytännössä."

Tietovirta: STATE → Trigger (!) → Event (@) → CS (käskyn suoritus). Lukuriippuvuudet vastakkaiseen suuntaan: Trigger lukee STATE-tietoa, Event lukee Trigger-tietoa. Runner (%) on TER:n suorituksen ohjauksen, rutiinien ja elinkaaren rooli; varsinaisen käskyn suorittaa sama CSi/CS, ei toinen komentomoottori. Ei Event → Trigger -käynnistyssuuntaa. Ei EXP-riippuvuutta (D-017). INPUT kirjoittaa vain rajattuun STATE-alueeseen. A19-009:n olemassa oleva CS-välitteinen STATE-lukuraja ja A19-008:n TER-kokonaisuus säilyvät, ellei omistaja erikseen muuta rajapintasopimusta: semanttinen lukusuhde ei yksin määrittele suoraa koodi-importtia tai ohitusreittiä. Nykyisen trigger_step / event_step / runner_step -toteutuksen ja omistajan Event-lukusemantiikan täsmällinen vastaavuus tarkistetaan W04.02/04/05/10:ssa; ei poisteta jonoja, %:n elinkaaritoimintoja tai palautumista kuvan perusteella. Ei uutta hyväksyntää tai runtime-muutosta.

### D-025 — Ulkoisen kommunikaation deklarointi yhteisessä moduulimanifestissa
**Päätös:** Jokainen moduuli deklaroi `module.json`-manifestissa suorat ulkoiset kommunikaatiopintansa `external_communication`-taulukkona. Tyhjä taulukko tarkoittaa, ettei suoraa kommunikaatiota ole; puuttuva kenttä on virhe. Deklaraatio kertoo mekanismin, suunnan, protokollan, kohteen/sidonnan, tarkoituksen, tietovirrat ja omistajan. Backendin suoraa kommunikaatiota ei kielletä, mutta se on tietoinen hallintarajan ylitys eikä manifesti myönnä oikeuksia tai todista valvontaa. Ilmoittamaton todennettu kommunikaatio on hard fail. Sopimus: [External Communication v0.1.0](../developer/contracts/AIGMos_1.9_Module_Manifest_External_Communication_v0.1.0.json). Kenttäskeema on UNLOCKED; toteutusta tai validaattoria ei ole todennettu. Ei muuta lähdekoodin deps/libs/target-auktoriteettia.

### D-026 — Backend korvaa Output-primitiivin
**Päätös:** Viisi toiminnallista moduulityyppiä ovat Command, Input, Adapter, Backend ja Panel. Output ei tarjoa erillistä primitiivivastuuta Commandiin nähden; olemassa olevien ulkoisten vaikutusten sopimusrajat säilytetään migraatiossa. Backend omistaa toiminnallisen moottorin ja sen rajatun domain-tilan, Command rekisteröidyn CS-käyttöpinnan. View on kompositio, Expose pysyy Hardcoressa. Backendin suora ulkoinen kommunikaatio noudattaa D-025:ta; se ei oikeuta ohittamaan sisäisiä CS/STATE/AC-rajoja. [Backend Module v0.1.0](../developer/contracts/AIGMos_1.9_Backend_Module_v0.1.0.json) kokoaa handoffin yleiset Backend-vaatimukset UNLOCKED-ehdokkaaksi; hakemistopolku, yhteisen manifestin entrypoint-ABI, elinkaari ja luokkakohtainen riippuvuussovitus ovat vielä avoimia. A19-022 korvataan BEM-001:llä; vanhoja locked-lähdesopimuksia ei kirjoiteta uudelleen.

#### D-026:n rakennejohdettu manifestisidonta (tarkennusehdokas)
[Common Module Manifest v0.1.0](../developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.0.json) johtaa yhteisen versionoidun module.json-skeeman, rekisteröityjen Commandien ja Backend-operationien sidonnan sekä elinkaaren pinnatuista lähtösopimuksista. Ei uutta loaderia, scheduleria tai ABI:a kaikkiin kieliin. D-015:n matriisi on fail-closed: samantason System→System ja AIGM User→AIGM User eivät ole sallittuja ilman erillistä päätöstä. Pakollinen Backend-sidonta on riippuvuus myös Core-resolverin kautta. Manifesti ei myönnä oikeuksia. Tarkat kenttänimet ovat UNLOCKED-sidontaehdotus; ajonaikainen toteutus ja valittujen domainien luokitus todentamatta.

**Viiteidentiteettien sovitus:** spec/backend-module-0.1.0 -haaran D-016 (external communication) ja D-017 (Backend) ovat tässä kehityshaarassa D-025 ja D-026. Runtime-haaran aiemmat D-016 (primitivisointi) ja D-017 (TER ilman EXP:tä) sekä D-018–024 säilyvät. Alkuperäisten pinnautuneiden JSON-sopimusten historialliset lähdeviitteet luetaan niiden oman lähderevision kontekstissa; BEM/MEC/CMM-identiteetit eivät muutu.

## Avoimet päätökset

- **O-001:** `#`-puutilan sijoitus: Core vai USE? Lähtöhypoteesi on USE, ei vielä lukittu.
- **O-002:** STATE:n minimisemantiikka ja datan elinkaari.
- **O-003:** `&`-rutiinien tallennus sekä sähkökatkosta palautuminen.
- **O-004:** Yhteinen versionoitu skeemaehdokas määritelty (CMM); runtime-rekisteröinnin ja migraation toteutus/todentaminen.
- **O-005:** View-rajapinnan ja LMTS UI -palikan täsmällinen toteutussopimus.
- **O-006:** ESP32-C6:n firmware-tuki, suoritusympäristö ja mitatut resurssirajat.
- **O-007:** Build-tuloksen muoto (MicroPython-paketti tai valmis firmware-image).
- **O-008:** CPythonin ja MicroPythonin yhteisen koodipohjan tosiasialliset rajat.
- **O-009:** USER-view-primitiivin ja USE-tason LMTS View -toteutuksen rajapinnan yhteensovitus ilman Core-riippuvuutta.
- **O-010:** Expose-omistajuuksien käytännön sovittaminen nykyisen 1.8:n olemassa oleviin verkko-/web-/UI-pintoihin.
- **O-011:** Mitkä vanhat SYSTEM-toteutukset ovat oikeasti moduuleita ja mitkä Core-/View-engine-komponentteja, ja miten yhteinen discovery toteutetaan ESP32-C6:ssa resurssitehokkaasti?
- **O-012:** Miten Panel-moduulin manifesti erotetaan View-komposition määrityksestä ja versioidaan aiemman `type=view`-sopimuksen migraatio?
- **O-013:** RATKAISTU D-023: .tmpl säilyy, nimi.tmpl ilman view-kohtaista välisegmenttiä. Toteutus vielä avoin.

- **O-014:** Backend/Command-yhteissidonta ja elinkaari määritelty CMM:ssä; runtime-adapterin ABI, luokkakohtainen toteutustodennus ja elinkaaritestit vielä avoimia. System→System ei ole sallittu ilman erillistä päätöstä. Ks. CMM:n gap_reconciliation.

## Kehitysehdotus vs. toteutettu

AIGMos 1.9 self-projection -dokumentti v0.1.0 on kehitysehdotus. Aiemmista suunnitelmista johdetut käyttö- ja hyväksymiskriteerit kirjataan tavoitteiksi, kunnes lähdekoodi ja testitulokset todentavat ne. Ei hiljaisia arkkitehtuurioletuksia.
