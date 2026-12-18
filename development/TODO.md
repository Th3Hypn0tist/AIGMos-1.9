# AIGMos 1.9 — TODO

## Backend/common manifest integration (2026-12-18)

See [integration checkpoint](BACKEND_MANIFEST_INTEGRATION.md). Runtime baseline `a087d9f6`; 0.6.9 CW model, checkpoint 0.1.2 actual BASIC/MEM/FILE/EXPOSE_CONTROL manifest static preflight and native registry correspondence; production admission still open. Existing foundation queue remains active; prior dated baseline counts are historical.

## Active restoration queue (2026-12-05, v0.2.0)

[FOUNDATION_WORKLIST_v0.2.0.md](FOUNDATION_WORKLIST_v0.2.0.md) is the active 74-task execution and status queue. [BASIC_CAPABILITY_AUDIT_v0.1.0.md](BASIC_CAPABILITY_AUDIT_v0.1.0.md) is evidence, not completion status. New-session handover: [AIGMos-1.9-handover-2026-12-05-v0.2.0.json](AIGMos-1.9-handover-2026-12-05-v0.2.0.json). Begin W00.00 (owner baseline), then W00.01 (protected import gap). Earlier task order/status notes below are historical. No canonical Model changes.


Päivitetty 2026-12-02. Tilat: `[ ]` avoin · `[x]` todennettu kyseisessä rajatussa tehtävässä. Työlista ei ole kanoninen semanttinen auktoriteetti eikä validaattoriraportti.

## Aktiivinen vaihe — CW-first / UNLOCKED

Nykyinen mallikandidaatti 0.6.9: 75 #CTRCT + 16 #LOGIC + 10 #ABS, 101 shardia + root. Aiemmat inventaarioluvut kuvaavat historiallisia lähtötiloja.

SSOT: [Model/model.cw](../Model/model.cw). Lähtötilanne: [CW-handover 2026-11-28](../developer/handovers/AIGMos_1.9_CW_Handoff_2026-11-28_v0.1.0.md). Malli tarkastettu revision `9f82a8985fce0f41ba55bbf708ca1445c9d545cf` pohjalta.

**CW-perussääntö: One truth. Many topologies.** Hyödynnä rekursiivisia abstraktioita kaikessa CW-mallinnuksessa; ei entiteettien tai semantiikan kopiointia, ei piilotettuja riippuvuuksia eikä katkennutta jäljitettävyyttä. Arkkitehtuurihierarkia on yksi olennainen topologia, ei ainoa. Pinned CW Core 1.6.0 määrittelee `#ABS` / `abs` -topologian sekä eksplisiittiset topologiakohtaiset hierarkia-Linkit. Älä päättele semantiikkaa hakemistosta tai piirroksesta.

### CW-00 — Lähtötila ja validointi

- [x] Lue handover, Model README, root ja inventaarion preflight.
- [x] Varmista pinnattu spesifikaatiobundle blob-identiteetillä: CW_CORE 1.6.0 / CCF 2.6.0 / NodeTypes 1.19.0 / Rulesets 4.4.0.
- [x] Tarkasta rootin ilmoittama laajuus: 63 #CTRCT, 4 #LOGIC, 0 #ABS, 67 shard-viitettä; repositoryssa 68 .cw-tiedostoa.
- [ ] Suorita virallinen cw_spec_lint.py täsmälleen pinnatulla spec-setillä.
- [ ] Suorita virallinen cw_validate.py koko Model-sulkeumalle; tallenna komennot, tool-versio, commit, tulos ja löydökset.
- [ ] Korjaa tai raportoi erikseen specification/model/implementation-ongelmat; ei READY-väitettä ennen virallista arviointia.

Validointiraja: virallista validaattoria ei ajettu tässä projektissa. CW-linterin kehitys kuuluu erilliseen CW-projektiin. Tämä ei estä mallinnusta, ainoastaan validaatioon perustuvan hyväksynnän. Käytä ajantasaisena referenssinä CW:n [fix/linter-pinned-spec-resolution](https://github.com/Th3Hypn0tist/CW/tree/fix/linter-pinned-spec-resolution) -branchia ja Modelin pinnattua CW_CORE 1.6.0 -spec-settiä. Aiempi koko shard-inventaarion connector-ajo osui työkalukutsurajaan.

### CW-01 — Abstraktiot, sopimukset ja kattavuus

- [x] Varmista pinnatusta Rulesets 4.4.0:sta #ABS-topologian mekanismi; topologia-Linkin link_type_ref on eksplisiittinen kanoninen topologiaidentiteetti.
- [x] Lue ensimmäinen Hardcore-otos: 6 #CTRCT ja kaikki 4 #LOGIC-shardia. Hardcore-joukon sopimus nimeää täsmälleen INPUT, STATE, TER, CS, EXPOSE. Vain CS Execution -sopimuksella on näistä kuudesta jäsenviite; INPUT/STATE/TER/EXPOSE-logiikkaidentiteetit eivät vielä ole rootissa.
- [x] Mallinna ensimmäinen arkkitehtuurinen #ABS-hierarkia ja osittainen sopimusnavigaatio: 16 #ABS, 18 arkkitehtuurilinkkiä ja 43 sopimusnavigaatiolinkkiä. Olemassa olevat CS, Error, Logging ja BOOT LOGIC-identiteetit käytössä sellaisinaan. Build Tool on navigaation System View, ei uusi pakollinen kerros. Core Modules mukana; yksittäisen structured-moduulin LOGIC-identiteetti vielä avoin. Rajattu paikallinen rakennepreflight: uniikit Entity- ja owner-local Property-ID:t, sulkeutuvat uudet Link-viitteet, ei syklejä tai duplikaattilinkkejä kummassakaan topologiassa. Virallinen validointi edelleen avoin.
- [ ] Täydennä sopimusnavigaatio koko 63 sopimuksen aineiston tarkastamisen yhteydessä; nykyinen kattavuus 20/63 sopimusta.
- [ ] Priorisoi ESP8266:n seuraavan noden edellyttämä INPUT–STATE–TER–CS–EXPOSE-ketju, MP-minimal ja tarvittavat valinnaiset featuret. Varmista tarvittavat toiminnallisuudet lähdesopimuksista; älä muuta platform-, config- tai transport-päätöksiä pelkän kiireen vuoksi.
- [ ] Käytä sopimus-, dependency-, causality-, data-, security- ja build-topologioita silloin, kun ne selkeyttävät mallia. Ei rinnakkaista SSOT:ia tai automaattista yksi-näkymä-yksi-entiteetti -kopiointia.
- [ ] Tarkasta kaikki 63 #CTRCT atomisuuden, vastuurajojen, päällekkäisyyksien, puuttuvien featureiden ja primitiivien osalta; luokittele 1.8-pariteetti erikseen.
- [ ] Tarkasta Hardcore-jakoehdokkaat: TER_EXECUTION (TER-rakenne, STATE/CS-raja, trigger-predikaatti), EXPOSE_BOUNDARY (binding/transport, OSC-omistajuus, fyysinen karsinta). Nämä ovat tarkastuskohteita, eivät hyväksyttyjä uusia sopimusjakoja.
- [ ] Tarkasta 110 sijoitettua lähdevaatimusta ja 7 eksplisiittistä poissulkemista suhteessa täyteen lähdeaineistoon. Luokittelukattavuus ei tarkoita feature-pariteettia.
- [ ] Formalisoi normatiiviset vaatimukset Ruleset/Profile/Link/Property-semanttiikaksi siellä, missä vaatimuksen pitää olla koneellisesti arvioitavissa. Inertti vaatimusproosa ei todista käyttäytymistä.

- [x] Atomisoi TER_EXECUTION ja EXPOSE_BOUNDARY neljäksi lisävastuuksi: TER_CS_BOUNDARY, TRIGGER_PREDICATES, EXPOSE_OSC_OWNERSHIP, EXPOSE_TRANSPORT_PRUNING. Säilytä kaikki kuusi alkuperäistä vaatimustietuetta täsmälleen kerran ja alkuperäiset sopimusidentiteetit jäljelle jääville vastuille.
- [x] Lisää kuusi lähdeperusteista Hardcore #LOGIC -roolia: INPUT, STATE, Trigger, Event, Runner, EXPOSE. Korvaa vastaavat abstraktioiden leaf-placeholderit; TER-abstraktio säilyy. 16 tarkastetun sopimuksen normatiivinen jäsenkartta; ei toteutusvastaavuusväitettä.
- [x] Rajattu preflight: uusien LOGIC-funktioiden owner-local I/O, topology closure, unique IDs, syklittömyys, tarkastettujen sopimusten lähde-ID:t. Virallinen validointi suorittamatta.
- [ ] Seuraavaksi formalisoidaan MP-kriittisen ketjun käyttäytyminen lähdevaatimuksista, tarkat tietoskeemat ja sallitut CS-kutsut; ei arvattuja funktiobodyja tai importteja. Sopimusnavigaation kattavuus nyt 27/67.

### CW-02 — Logic ja jäljitettävyys

- [x] Inventoi olemassa olevat LOGIC-shardit: ERROR, LOGGING, HC.CS, BOOT; yhteensä 5 Function Propertya ja 3 eksplisiittistä Link Propertya. Kyseessä ovat skeletonit, ei toteutusnäyttö.
- [ ] Johda lähteisiin perustuvat #LOGIC-jäsenet ja Function/Data/Link-semanttiikka sopimuksista; erottele Contract.members ja contract_affiliation.
- [ ] Mallinna riippuvuudet, authority, I/O ja kausaalireitit ilman arvailua tai päällekkäisiä derived dependency -totuuksia.
- [ ] Varmista StructureTree-projektio ja edestakainen navigointi kaikilla abstraktiotasoilla.
- [x] Korjaa G-003:n luokittelu käyttäjän 2026-12-01 täsmennyksen perusteella: emit ja abort ovat Event-semanttiikkaa, eivät puuttuvia logiikkaprimitiivejä. Ei primitive-muutosesitystä.
- [x] Mallinna CS- ja BOOT-abort Eventit sekä niiden owner-local event_handler-Linkit ja handler-roolit.
- [ ] Formalisoi abortin ehdollinen kausaaliketju, käynnissä olevan operaation keskeytys ja failure propagation; Eventin olemassaolo ei vielä todenna hard fail -käyttäytymistä. G-003 säilyy avoimena mallinnusgapina.
- [ ] Ratkaise rootin G-001–G-010 eksplisiittisillä päätöksillä ja todennuksella. Uudet löydökset kirjataan erikseen.

- [x] Lisää MP cooperative schedulerin lähdeperusteinen LOGIC-rooli (A19-068); ei kuudetta Hardcore-mekanismia eikä lukittua scheduler API:a.
- [x] Lisää neljä vahvistettua capability dependency -Linkkiä (INPUT→STATE, CS→STATE, Trigger→CS, Runner→CS) ja kolme eksplisiittistä semanttista rajapintalinkkiä; ei väitteitä Python-importtisuunnista.
- [x] TER:n ensimmäinen CW-kausaalinen rajaus: Trigger activation → Event admission request → Event handler; Event dispatch → Runner request → Runner handler. CW Event ei ole ylimääräinen runtime Event-jono. Event emission ja dispatch-to-admission onnistumisen tarkka logiikka avoinna.
- [x] Normalisoi onnistuneen CSo:n puhdas projektio (CSO-02/03). Owner-local syötteet ovat tagged outcome -kenttien näkymiä, eivät itsenäistä tilaa. Rajatun JS-viiteevaluoinnin 7/7 tapausta PASS; ei virallista CW-validaatiota eikä runtime-testiä.
- [ ] Täydennä queue/admission/reload/scheduler/ERROR -suoritussemantiikka; Emit ja abort mallinnetaan Event/Link-semanttiikalla; FIFO-operaatioiden ja Event-dispatchin tarkka suoritusmalli säilyy avoimena. Älä keksi korvaavia primitiivejä. Cross-owner function_call kielletty.
- [ ] ESP8266 node: selvitä todellinen laitevariantti, käytettävä firmware/runtime, flash/RAM-budjetti, sensorit ja kuljetusadapteri, sekä mahdollinen provisioning ja crypto-tarve. MP-profiili ei itsessään takaa ESP8266-yhteensopivuutta. ESP32-C6-N16 säilyy hyväksyttynä constrained reference targetina.
- [ ] ESP8266 node: kokoa rajattu target closure ja todenna INPUT→STATE→TER→CS→EXPOSE, valittu transport, persistointi ja boot, todellinen laitemuisti ja regressiot. Ei rinnakkaista Hardcorea. Ei automaattista #I/structured-vaatimusta.

- [x] Erottele STORAGE/TER-vastuut: TER_DEFINITION_DOCUMENTS, ATOMIC_FILE_SAVE ja PERSISTED_REFERENCE_CLOSURE. Viisi alkuperäistä vaatimustietuetta säilyivät muuttumattomina täsmälleen kerran tarkastetussa joukossa.
- [x] Mallinna MEM ja FILE omiksi lähdeperusteisiksi adapterirooleiksi STATE:n alle. MEM oletus, FILE eksplisiittinen; ei automaattista peilausta. TER omistaa omat määrittelynsä, STATE ei ole semanttinen omistaja.
- [x] Mallinna TER-kohtaiset definition-data ja validointifunktiot, trigger priming ilman Eventiä sekä BOOTin protected config, mount validation, restore ja boot.cs -funktioroolit. Ei lukittuja toteutusrajapintoja.
- [x] Rajattu preflight: uusien ja muutettujen identiteettien ja viittausten tarkastus, lähdetietueiden säilyminen, topologioiden syklittömyys. Sopimusnavigaation kattavuus 34/70.
- [ ] Täsmennä STATE-osoiteskeema, MEM/FILE-adapterien konkreettiset rajapinnat, config.json/mount-skeema ja TER-definition schema. Ratkaise avoimet lähdepäätökset ennen toteutusta.
- [ ] Formalisoi reloadin atominen vaihto ja BOOT/CS abort -kausaalisuus tapahtumina; virheellistä dataa ei hyväksytä, aiempi tiedosto/aktiivinen määritelmä säilytetään.
- [ ] Toteutuksen ensisijainen ESP8266-polku: rajattu ajastus, syötteet, STATE, CS, TER ja valittu EXPOSE-transport. Todellinen laiteprofiili ja lähdekoodipohja puuttuvat tästä mallinnusvaiheesta.

- [x] Mallinna TER atomic reload -vastuu: candidate, active selection, validointi, commit/reject Eventit, onnistuneen reloadin trigger priming sekä enqueue-time snapshotin säilytys. Ei uutta pakollista Hardcore-mekanismia tai rinnakkaista definition registryä.
- [x] Mallinna Event- ja Runner-admission-predikaatit sekä CS:n tagged ERROR -predikaatti. Rajattu JS-viiteevaluointi 12/12 PASS; ei jono-operaatioiden eikä runtime-käyttäytymisen hyväksyntä.
- [x] Kytke CS:n ja BOOTin failure cause → abort Event. Tarkasta owner-local handlerit ja Event-viittaukset. G-003 edelleen avoin toteutettavan keskeytyksen osalta.
- [ ] G-011: varmista reloadin validointiskeemat, yhden loogisen vaihdon todellinen atomisuus, vanhojen snapshotien elinkaari, trigger priming/quiescence ja virheen propagaatio. Event condition expected_value on tässä AIGMos-mallin metadataa, ei todennettu CW-suoritussääntö.
- [ ] Seuraavaksi ESP8266:n OSC out (ei EXPOSE) ja build closure; tarkasta actual firmware/source evidence ennen toteutuksen väittämistä. Exact STATE/TER/config-skeemat ja Runner 1.8-pariteetti avoinna.

- [x] Korjattu 2026-12-02: OSC in kuuluu EXPOSEen, OSC out ei. Siirrä OSC out -funktio ja sen data pois HC.EXPOSEsta erilliseen LOGIC-rooliin. Aiemmat A19-014 ja ESP8266-001 superseded; korvaavat lähdepäätökset OSC-DIR-001 ja ESP8266-002.
- [x] ESP8266: OSC out on outbound-kyvykkyys; lisäksi vähintään yksi EXPOSE-rajapinta ohjauksen konfigurointiin (ESP8266-003 korvaa ESP8266-002:n).
- [x] ESP8266:n konfigurointirajapinta Serial EXPOSE; NodeManager sisältää serial-cs-asiakastoiminnon. CS suoritetaan nodessa, ei NodeManagerissa.
- [ ] G-013: toteuta serial-cs ja Serial EXPOSE, määritä serial framing/CS-status, sallitut konfigurointikomennot sekä säilytys konfiguroinnin jälkeen. Ei raakaa /config-oikeutta. Todista lähdekoodi- ja laitevastaavuus.
- [ ] G-012: vahvista OSC outin oikea moduuli-/kirjasto-omistaja, konfiguraatio ja rajapinta. LOGIC-rooli navigoitavissa sopimustopologiassa, ei arvattua arkkitehtuurista sijoitusta.
- [ ] ESP8266: todenna OSC out -komento, encoder, verkkoadapteri ja niiden todellinen riippuvuussulkeuma. Karsi valitsemattomat EXPOSE-transportit ja niiden yksinomaiset riippuvuudet; älä karsi yhteisiä tarvittavia riippuvuuksia. Muut feature-valinnat ja laiteprofiili edelleen avoinna.

### CW-03 — Toteutus ja hyväksyntä

- [ ] Varmista 1.8:n source/feature-pariteetti validien 1.9-buildien unionissa.
- [ ] Kytke toteutuksen lähdeidentiteetit, CodeMarkup ja importit kanonisiin identiteetteihin; todenna mallin ja toteutuksen vastaavuus erikseen.
- [ ] Suorita Error/Loggingin 65 määriteltyä testiskenaariota, regressio-, MP/CP-, build/pruning- ja C6-laitetestit.
- [ ] Arvioi LOCKED-kelpoisuus vasta virallisen validaation ja sovellettavien readiness-ehtojen jälkeen. Runtime-todennus on erillinen väite.

## Aiempi toteutustyölista — säilytetty vertailu- ja migraatioaineistona

Alla olevat tehtävät eivät ole nykyisen CW-vaiheen toteutusjärjestys. Niiden yksityiskohdat on sovitettava aktiivisiin 1.9-päätöksiin ja Modeliin ennen toteutusta. Vanhoja ehdotuksia ei tulkita uusiksi päätöksiksi. Roadmapin vaiheistus on edelleen toteutusvaiheen lähtöaineisto.

## P0 — Minimal Core, ensin

- [ ] Hanki/tarkasta AIGMos 1.8:n lähtökoodi ja määritä siirrettävä lähtöversio.
- [ ] Kirjaa 1.8:n nykyiset käyttäytymiset, käytössä olevat komennot, rajapinnat ja regressiotestien lähtötaso.
- [ ] Korjaa tai validoi `RISKS.md`-auditoinnin R-01–R-08 riskit ennen laajaa tiedostojen siirtoa (View/Panel-sopimus, bootstrap-importit, loader-polut, template-semanttiikka, UI-dispatch, moduuli-identiteetit, MicroPython-discovery, polkurajat).
- [ ] Määritä mitattava optimointibaseline (RAM, flash/paketin koko, käynnistysaika, suoritusaika sekä mittausympäristö).
- [ ] Inventoi 1.8:n moduulit, importit, käynnistysketju ja alustariippuvuudet.
- [ ] Inventoi myös resurssit, ulkoiset palvelut, dynaamiset importit, implisiittinen aktivointi ja ehdolliset riippuvuudet; dokumentoi todellinen riippuvuusverkko.
- [ ] Erota Core-alustan palvelut (esim. `CORE.STATE`) Core-moduuleista (esim. `#`) ja dokumentoi niiden julkiset rajapinnat.
- [ ] Määritä jokaisen moduulin riippuvuusluokka: Core Module, System Module, AIGM User Module tai User Module.
- [ ] Kirjaa kaikki suorat riippuvuudet jokaisen moduulin manifestiin, mukaan lukien `# → CORE.STATE`.
- [ ] Ota `DEPENDENCY_RULES.md` pakolliseksi **FAIL**-portiksi: ilmoittamaton riippuvuus, Core-moduuli→Core-moduuli, kielletty kerrosriippuvuus, tuntematon provider, väärä target tai yllättävä import estää buildin.
- [ ] Testaa, että AIGM User -moduuli ei voi ottaa ulkoista riippuvuutta, mutta User-moduulin manifestoitu ulkoinen riippuvuus hyväksytään, kun target- ja käyttöoikeusvaatimukset täyttyvät.
- [ ] Toteuta/todenna resolverin deterministinen transitiivinen riippuvuussulkeuma ja riippuvuuksien syyketjut.
- [ ] Lisää Minimal Core -testi, jossa kaikki valinnaiset moduulit ja View on fyysisesti poistettu; ei implisiittisiä latauksia.
- [ ] Tee `SYSTEM_MODULES.md`-dokumentin mukainen SYSTEM-module/engine/resource-inventaario; selvitä `system/cs/commands`, `system/inputs`, `system/adapters`, `system/layout/modules` ja `system/library/layout`.
- [x] Päätä UI-moduulin uusi nimi: **Panel**. View tarkoittaa entistä template-kompositiota (päätös kirjattu; koodia ei vielä muutettu).
- [ ] Versioi USER-moduulien vanhan `type=view`-sopimuksen semanttinen muutos 1.9:ään; älä muuta lähteen locked-sopimusta hiljaisesti.
- [ ] Yhtenäistä SYSTEM-moduulipakettien sijainnit ehdotettuun `system/library/{commands,inputs,adapters,backends,panels}/<module_id>/`-rakenteeseen ja sijoita deklaratiiviset View-määritykset `system/library/views/<view_id>/`-rakenteeseen. Panel-nimi on vahvistettu; tiedostomuoto ja manifestisopimus vahvistetaan ennen koodisiirtoja.
- [ ] Erottele View (kokonainen näkymä), Panel (yksittäinen UI-toiminto) ja valinnainen View Engine (runtime) sekä tee vanhoille `layout`, `module`, `.tmpl` ja `view` -nimille migraatiokartta.
- [ ] Päivitä moduulien discovery, importit, reload, template-resoluutio ja polkuviittaukset hallitusti; todenna regressiot.
- [ ] Selvitä ja erota Core-/engine-infrastruktuuri varsinaisista SYSTEM-moduuleista. SYSTEM-/USER-identiteetti ei yksin anna runtime-valtuuksia.
- [ ] Mittaa 1.8:n nykyiset RAM-/flash-/käynnistysvaatimukset soveltuvassa testissä.
- [ ] Erottele pakolliset Core-toiminnot: INPUT, STATE, TER, CS, Runnerin `&`; tee `CORE_SPLIT.md`:n pohjalta tiedostokohtainen riippuvuus- ja luokittelutodennus.
- [ ] Erota Core-perusta ja Core-moduulit: `#` tarvitsee `CORE.STATE`, mutta Core-moduulit eivät saa importoida toisiaan.
- [ ] Luokittele muu toiminnallisuus valinnaiseksi USE- tai USER-moduuliksi; kirjaa perustelut.
- [ ] Vertaile 1.8:n USER-moduulirakennetta aiemmin lukittuun viiteen primitiiviin: command, input, output, adapter, view.
- [ ] Selvitä valmiin USER-manifestin, #UM-namespace-eristyksen ja elinkaarisopimuksen toteutettavuus 1.8-pohjassa; säilytä sopimusten rajat.
- [ ] Inventoi 1.8:n ulkoiset web-/verkko-/human-pinnat; sovita ne Expose = nanoCMS + NetworkService -omistajuuksiin irrottamatta Minimal Coreen uusia pakollisia riippuvuuksia.
- [ ] Selvitä `#`-rakenteisen puutilan ja `&`-rutiinien toteutusriippuvuudet; `&` pysyy Coressa.
- [ ] Irrota Full View, valinnaiset palvelut ja ylimääräiset paketit Coresta.
- [ ] Tunnista todelliset muistia, koodikokoa ja käynnistystä kuormittavat rakenteet; optimoi vain havaittujen ongelmien perusteella.
- [ ] Todenna, että refaktorointi säilyttää sovitut 1.8-käyttäytymiset tai dokumentoi eksplisiittiset muutokset.
- [ ] Varmista, ettei Core importoi Build Engineä, Full View'tä tai USER-moduuleja.
- [ ] Määritä minimaalisen STATE:n datamalli, rekisteröinti ja elinkaari.
- [ ] Määritä INPUT-moduulin suora STATE-päivitys ilman CS-parseria.
- [ ] Toteuta/todenna Trigger → Event → Runner → CS -ketju ja usean Eventin sidonta.
- [ ] Toteuta/todenna `&`-arrayn komennot järjestyksessä CS:n kautta.
- [ ] Määritä C6-N16:n MicroPython-firmware-/ominaisuusrajoitukset ja muisti-/flash-budjetti.
- [ ] Suorita yhteiset Core-käyttäytymistestit CPythonissa ja ESP32-C6:lla.
- [ ] Mittaa C6-laitteella RAM, flash, käynnistys, toimintaviiveet; dokumentoi mittaustapa.
- [ ] Todenna C6-Minimal Coren hyväksymiskriteerit.

## P1 — LMTS UI → AIGMos View Engine / renderer

Edellytys: P0:n View/Panel-nimeämisen migraatio ja erilliset moduuli-/View-discoveryt on toteutettu ja testattu.

- [ ] Tarkasta LMTS:n UI-palikan nykyinen koodi ja jo suunniteltu irrotettava rajapinta.
- [ ] Määritä View-renderöintitoteutuksen rajapinta ilman Coreen tehtävää View-sidosta; sovita se uusiin View/Panel-käsitteisiin ja Expose-rajaukseen.
- [ ] Integroi LMTS UI yhden View-toteutuksen pohjaksi.
- [ ] Todenna View'n käynnistys, irrotettavuus ja Core-only-ajon toiminta.
- [ ] Dokumentoi View-integraation esimerkit ja testit.

## P2 — Self-Projection Build

- [ ] Ota pohjaksi aiempi lukittu USER module.json -sopimus; määritä 1.9:n buildin target-/riippuvuustietojen tarvitsemat lisäkentät eksplisiittisesti muuttamatta lähtösopimusta hiljaisesti.
- [ ] Toteuta moduulien rekisteröinti/discovery ilman builderin lähdekoodimuutoksia.
- [ ] Toteuta deterministinen riippuvuusratkaisu ja ristiriitojen näkyvä raportointi.
- [ ] Määritä target-profiilit ja kyvykkyys-/resurssivalidaatio (C6 ensimmäisenä).
- [ ] Toteuta Build Engine valinnaiseksi USE-moduuliksi ja tarjoa CS-rajapinta.
- [ ] Toteuta LMTS-pohjaiseen View'hun `|BUILD`-näkymä.
- [ ] Muodosta valittujen moduulien koodi ja riippuvuudet sisältävä rajattu kompositio.
- [ ] Määritä target-paketointi, firmware-työkaluketjun kutsu ja artefaktin muoto.
- [ ] Tuota build-manifesti, lukittu riippuvuusjoukko ja jäljitettävyysraportti.
- [ ] Todenna discovery, kaksi erilaista kompositiota, ristiriitatilanteet ja ylimääräisen runtimen poissulku.

## Backend-moduuli ja Output-migraatio (D-026)

- [x] Yleinen Backend-sopimusehdokas ja viiden primitiivin aktiivinen CW-luokittelu kirjattu: [Backend Module v0.1.0](../developer/contracts/AIGMos_1.9_Backend_Module_v0.1.0.json).
- [x] Määritä yhteisen manifestin versioitu skeemaehdokas, operation-/Command-sidonta ja yhteinen elinkaari: [Common Module Manifest v0.1.0](../developer/contracts/AIGMos_1.9_Common_Module_Manifest_v0.1.0.json).
- [x] Aja virallinen CW-validointi samalla pinnautuneella CW_CORE_v1.6.0:lla; koko 0.6.7-malli READY (0 löydöstä), spec lint PASS. 22 skeematapausta ja 24 matriisisolua tarkistettu.
- [ ] Toteuta ja todenna runtime-adapterin ABI, registry/admission, elinkaaren resurssienhallinta ja Build Tool -integraatio.
- [ ] Ratkaise todellisten Q/KE/U3DME-kompositioiden riippuvuusluokat ennen hyväksyntää; älä salli System→System- tai ulkoisia riippuvuuksia manifestilla.
- [x] Tarkista pinnautunut 1.8-lähde: hpost ja tiedostoviennit jo Command-kutsuja, Q:n provider-IO yhteisessä moottorissa; ei erillistä Output-moduulihakemistoa tarkastellussa puussa.
- [ ] Todenna kaikkien vaikutusten ja mahdollisten ulkoisten legacy-pakettien migraatiopariteetti; säilytä vaikutus-, turvallisuus- ja käyttöoikeusrajat.
- [ ] Aja BEM-T01–T10 ja olemassa olevat MEC-T01–T06; mallinna todelliset operation/implementation-viitteet ja todenna CW sekä toteutus erikseen.

## Yhteinen moduulimanifesti — external_communication (D-025)

- [x] Integroi skeemaehdokkaaseen [External Communication -sopimuksen](../developer/contracts/AIGMos_1.9_Module_Manifest_External_Communication_v0.1.0.json) pakollinen kenttä 1.9:n yleiseen manifestiskeemaan (kaikki moduulityypit).
- [ ] Validoi deklaroinnit, yksilölliset tunnisteet, protokollakohtaiset sidonnat ja todennetut ilmoittamattomat kommunikaatiopinnat; ei hiljaista hyväksyntää.
- [x] Johda valitun lähdekoodisulkeuman kommunikaatiopinnat Build Toolin eksplisiittisessä metadata-preflightissa (MEC-006:n inventaario-osuus, fixture-todennus).
- [ ] Todenna kaikkien todellisten moduulien manifestit ja kommunikaatiopintojen sidonnat sekä implementaatiohavainto; MEC-T01–MEC-T06 kokonaisuutena vielä avoin.

## Avoimet kysymykset

- [ ] Valitaanko ja miten valinnainen `#` toteutetaan?
- [ ] Mitkä pysyvyystoiminnot kuuluvat Coreen ja mitkä USEen?
- [ ] Mitkä ovat ESP32-C6:n MicroPythonin todelliset rajoitteet käytettävällä firmwarella?
- [ ] Mikä on LMTS View -palikan tarkka kytkentäsopimus?
- [ ] Missä muodossa ensimmäinen self-projection-tuotos toimitetaan?

## Ei tässä vaiheessa

- LLM:n vaatimus ohjausketjuun.
- Build Engine tai Full View pakollisena sulautetussa Core-runtimeympäristössä.
