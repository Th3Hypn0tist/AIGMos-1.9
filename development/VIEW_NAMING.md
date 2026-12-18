# AIGMos 1.9 — View, Panel ja View Engine

**Tila:** Panel-nimi, View/Panel-erottelu ja litteä nimi.tmpl vahvistettu (D-023); toteutus ja manifestin yksityiskohdat vielä avoimia.  
**Vahvistettu semanttinen suunta:** nykyinen `.tmpl`-template vastaa **View'tä**, ja View muodostuu pienemmistä UI-moduuleista.  
**Vahvistettu nimi pienelle UI-moduulille:** **Panel**.

## 1. Käsitteet eivät saa mennä päällekkäin

| Uusi käsite | Nykyinen AIGMos 1.8 | Omistaa | Ei omista |
|---|---|---|---|
| **View** | `system/library/layout/*.tmpl` | deklaratiivinen UI-rakenne, panelien yhdistely, järjestys, sidonnat | panelin toteutuskoodi, rendering runtime |
| **Panel** (valittu nimi) | `system/layout/modules/*.py` | yksi rajattu esitys-/vuorovaikutustoiminto, esim. label, list, cs, q, monitor | koko View'n rakenne |
| **View Engine** | `system/layout/` | View'n lataus, sidonta, layoutin laskenta, fokuksen/inputin hallinta, renderöintielinkaari | View'n käyttötapauskohtainen sisältö |
| **View backend/renderer** | 1.8:n TUI-toteutus; tuleva LMTS UI -integraatio | vaihtoehtoinen View Engineen sidottu käyttöliittymätoteutus | CS-/STATE-/TER-semanttiikka |

**Sääntö:** `View = koostumus(Panel[])`. `Panel` on vahvistettu käyttöliittymämoduulin nimi. `View` ei ole yksittäisen panelin synonyymi. `Layout` viittaa tarvittaessa vain View'n tilalliseen asetteluun, ei erilliseen moduulityyppiin.

## 2. Todellinen esimerkki 1.8:sta

Vanha `system/library/layout/help.tmpl` sisältää `<layout>`-juuren sekä `<label>`, `<q>` ja `<cs>`-osat. Niiden toteutus on erillisinä Python-tiedostoina `system/layout/modules/`-hakemistossa.

Uusi käsitteellinen tulkinta:

```text
View: help
├── Panel: label
├── Panel: q
└── Panel: cs
```

Yksi Panel voi olla käytössä useassa View'ssä. Yksi View voi sisältää useita saman Panelin instansseja. Panel ei saa toista identiteettiä vain siksi, että se esiintyy eri View'ssä.

## 3. Historiallinen ehdotettu hakemistorakenne (View-polku korjattu D-023:ssa)

```text
AIGMos-1.9/
├── system/
│   ├── cs/                       # CS parser ja dispatch, ei komentomoduuleita
│   ├── state/                    # Coren state
│   ├── runtime/                  # TER + muut tarkistettavat runtimet
│   ├── view/                     # valinnainen View Engine (entinen layout/)
│   └── library/
│       ├── commands/<module_id>/
│       ├── inputs/<module_id>/
│       ├── backends/<module_id>/
│       ├── adapters/<module_id>/
│       ├── panels/<panel_id>/  # Panelin koodi + manifesti + testit
│       └── views/<view_id>/      # deklaratiivinen View, ei panel
└── library/                      # USER-puolen vastaava jako
    ├── commands/<module_id>/
    ├── inputs/<module_id>/
    ├── backends/<module_id>/
    ├── adapters/<module_id>/
    ├── panels/<panel_id>/
    └── views/<view_id>/
```

D-023 korvaa aiemman .view-ehdotuksen: `.tmpl` säilytetään, View-tiedosto on `views/<name>.tmpl` ilman välihakemistoa. View'n sisältö voidaan alkuvaiheessa pitää samana. Ensimmäisenä muutetaan käsitteellinen vastuu ja vasta testien jälkeen tiedostonimet, latauspolut ja mahdolliset skeemat.

`views` on tässä **View-määritysten kirjasto**, ei erillinen kuudes primitiivimoduulityyppi.

## 4. USER-primitiivien vaikutus

Aiemmissa, pinnaatuissa 2.0-lähdesopimuksissa viiden tyypin joukko on `command / input / output / adapter / view`, missä `view` tarkoittaa deklaratiivista UI-kompositiota.

Käyttäjän nyt määrittelemä 1.9-nimimalli **erottaa komposition ja sen toteuttavan pienemmän moduulin**. D-026:n jälkeen nykyinen viiden toiminnallisen moduulityypin joukko on:

```text
command / input / adapter / backend / panel
```

`view` olisi tällöin **deklaratiivinen kompositio**, ei Panelin moduuliluokka. Output→Backend on erillinen D-026-tyyppijoukon muutos, ei Output-koodin automaattinen uudelleennimeäminen. Tämä on 1.9:n **tietoinen skeemamuutos**, ei alkuperäisen locked USER-sopimuksen tämänhetkinen sisältö. Sitä EI saa ottaa käyttöön pelkällä hakemiston uudelleennimeämisellä:

- [x] UI-komponenttimoduulin nimeksi on valittu `panel` (nimeämispäätös; manifestimuutos ei vielä tehty).
- [ ] Määritä uuden `panel`-manifestin sopimus 1.9:n omana versiona, mukaan lukien identiteetti ja näkyvät entrypointit.
- [ ] Määritä erillinen View-komposition tiedostomuoto ja mahdollinen metadata (ei oleteta `module.json`:ia View'lle).
- [ ] Tee vanhan `type=view` -moduulisopimuksen eksplisiittinen migraatiokartta: mikä muuttuu Paneliksi, mikä View-määritykseksi.
- [ ] Säilytä alkuperäiset pinnaatut lähdesopimukset muuttumattomina. Ero kirjataan 1.9-versiointiin.

**Ei päätetä kuudetta tasavertaista USER-primitiiviä hiljaisesti.** Tavoite on pitää varsinaiset toiminnalliset moduulit järkeistettyinä ja erottaa deklaratiivinen View omaksi kompositioartefaktikseen.

## 5. UI-renderöinnin riippuvuusrajat

- Minimal Core ei tarvitse View Engineä, Panel-lataajaa eikä LMTS UI:ta.
- P1: LMTS:n UI-palikka toteutetaan **yhdeksi valinnaiseksi View-toteutus-/renderöintiratkaisuksi**, ei itsenäiseksi View-kompositioksi.
- P2: `|BUILD` on View, joka kokoaa tarvittavia Panelejä ja käyttää Build Engineä deklaroitujen komentojen/toimintojen kautta.
- Panel ei saa käyttöoikeutta, CS-komentojen suoritusvaltaa tai mielivaltaisia STATE-kirjoitusoikeuksia pelkän View-sidonnan perusteella.
- Expose säilyy erillisenä ulkoisten näkyvyys-/verkkopintojen omistajuusmallina; View-nimen muutos ei määrittele Exposea uudelleen.

## 6. P0-migraatio ja testit

- [ ] Pinnaa 1.8:n nykyinen View/layout-resolver, loader, templatet ja panelit.
- [ ] Inventoi `system/layout/modules/` ja `extensions/layout/modules/` — mitkä ovat itsenäisiä Panelejä ja mitkä sisäisiä helper-toteutuksia?
- [ ] Todenna olemassa oleva `help.tmpl`-View ja sen `label`, `q`, `cs`-komponentit regressiotestillä.
- [ ] Siirrä yksi panel uudelle polulle, säilytä täsmälleen sama näkyvä ja vuorovaikutteinen käytös.
- [ ] Siirrä muut panelit; keskitetty discovery korvaa `system/layout/loader.py`:n kovakoodatut moduulipolut.
- [ ] Siirrä View-määritykset `views/`-kirjastoon ja päivitä `system/layout/definitions.py`:n resolver hallitusti.
- [ ] Selvitä ja toteuta `system/layout/` → `system/view/` -rename ilman rikottuja Python-importteja.
- [ ] Tarkista kaikkien templateiden, dokumenttien, help-teksteiden, testien ja `new |name /view`-komentojen polut.
- [ ] Todennetaan View- ja Panel-discovery erikseen; Minimal Core ei importoi kumpaakaan, kun View on pois käytöstä.

**Koodimigraatio ei ole alkanut:** View/Panel-nimet on vahvistettu, mutta toteutus ja manifestisopimuksen muutos ovat vielä avoimia.

## F09.1 — selected View composition and synchronous menu host

Read pinned legacy system/layout/parser.py, definitions.py, loader.py and
help.tmpl/cs.tmpl at 20383e681. Preserve .tmpl layout/row/cell and legacy
open-only panel tags, quoted/unquoted attributes. New bounded vertical-row
subset only: one panel per row, optional single cell, max nine panels,
64 KiB template. Unsupported multi-cell/nested/mixed content fails closed.
No new .view format. Legacy Help template syntax tested, not its Q behavior.
Selected sealed PanelRegistry accepts only trusted factories. ViewEngine
resolves all types before constructing instances, supports repeated panel
types with distinct instance IDs, focus, ViewFrame/LayoutPane projection,
cleanup on failure and close. No automatic discovery or persistence yet.
Synchronous menu host reuses existing CursesViewHost.choose and CursesDialogs,
selected through a trusted host binding; no second renderer engine or
runtime scheduler. Only pre-BOOT synchronous use intended. No automatic
registration or launch yet, and no interactive curses validation.
Menu host currently uses one focused MenuPanel; complete multi-panel
renderer/layout/focus binding, general .tmpl resolver and legacy panel
migration remain F09. Provisional factory ABI, not canonical manifest.
Separate VIEW_CP_ROOTS extends selected Panel closure; base runtime unchanged.
4 new native cases (3 VIEW under panel + 1 BUILD), expected 252.
No assistant-side test execution or Model/Q changes. Next F10.2 actual
onboarding resources, pre-BOOT configuration creation and first setup import.

## F09.2 — restore 1.8 interactive startup and CS View

Owner requested clear -> original ASCII greeting -> View interface.
Reuse the greeting from pinned 1.8 system/boot.py and the monitor / label /
cs row sequence from system/library/layout/cs.tmpl at 20383e681. On successful
interactive BOOT, clear the screen, center the original greeting and wait for
a key (legacy 1.8 behavior), clear again, then render the CS View. Scheduler
continues stepping during the splash and input wait. The greeting is not
appended automatically to the monitor. The local instance name is the label.
The selected ViewEngine composes system/library/views/cs/view.tmpl, with
explicit monitor/label/cs factories and a CP curses host. Monitor occupies
remaining rows, bordered label and editor at bottom. History, cursor edit,
page scrolling, /clear, /greeting and /exit are local presentation controls.
All ordinary commands execute through existing BOOT CS. Local help and /help
are explicitly selected read commands listing the selected registry, with
initial usage text. No AC help projection or full recursive help yet.
Noninteractive input/output preserves the original plain line host. No new
runtime, dependencies, Model, HC or Q changes. First implementation supports
only the CS template's three-row renderer, not arbitrary panel layouts or
persistent View state. Three added native cases, expected 262 (258 owner
confirmed, one modal cleanup test pending, three new). Actual curses
rendering acceptance and modal repaint acceptance remain pending.

## F09.3 — restore recursive layout geometry rather than fixed CS rows

Owner noted the new View was far from 1.8. Inspected pinned legacy
parser.py, definitions.py, render.py, module_api.py, border/payload and
instance/binding/persistence surfaces. Replace the initial flattened
vertical parser with a bounded recursive layout/row/cell tree (including
implicit cells, direct text, nested rows, percentages h/w). Adapt the
1.8 minimum/scalable measurement and percentage allocation algorithms.
View.layout(width,height) returns renderer-independent placements.
Trusted panel factories still resolve all types before instantiation;
no dynamic imports or authority from templates. Preserve existing
parse_template flat projection for callers. Bounds 128 panels, 512
nodes, depth 32, viewport up to 8192 cells per axis. Explicit malformed
percentages and mixed direct/explicit cell content rejected.

CS host no longer assumes three fixed rectangles: consume View.layout
placements, respect per-panel border/align/flow, and compute input
cursor within the editor rectangle. Template may reorder or nest the
selected panel types; one editor per session remains required. Panel
measurement provides (minimum_height, scalable_y), with border added
by layout engine. CS label centering specified in .tmpl, not screen
geometry. Actual renderer still selected CP terminal; text wrapping,
width-sensitive text measurement, persistent view handles/bindings,
general per-panel input focus and legacy Q/list panels remain open.
This is geometry parity work, not a claim of full 1.8 engine parity.
One new regression covering nested percentage allocation, resize and
fixed-height rows, plus updated parser acceptance. Expected TOTAL 263
(258 confirmed; previous four new cases and this one pending).
No assistant-side execution, no Model/HC/Q changes.

## F09.4 — owner-provided 1.8 View corpus

Ten actual owner templates (xx, coder, cs, dblw, help, q, qcs, qcue,
qmon, qq) retained as test fixtures under tests/fixtures/views/1.8/.
Insignificant whitespace/line endings may be normalized; tags, content
and attributes preserved. Do not install these as active runtime Views.
Use them as the backward-compatibility regression corpus. qmon is the
strongest geometry case: three columns, nested rows, mixed fixed and
scalable panels, and h=5 in an inner row. xx requires two separate CS
instances. qcue.tmpl contains a literal text row, not a qcue panel.

Tests compose with geometry-only stand-ins for every referenced panel,
verify panel identity and attribute preservation, nonoverlapping coverage
at two sizes, nested row percentage, separate editor instances, and
literal text. They do not execute Q or resolve external View references.
Actual selected registry must reject an unselected panel type.

Correct nested h allocation relative to containing cell; previously the
recursive planner ignored nested h even though it parsed the attribute.
This interprets the owner's nested h=5 as an actual requested percentage
(legacy 1.8 render.py also used min/scalable allocation inside cells,
so do not claim identical legacy behavior). Top-level behavior unchanged.

Remaining gaps evidenced by corpus: directional border W/WS/WE is present
in templates but not interpreted by current renderer; legacy pinned
border_enabled also only recognizes boolean full borders. Need confirm
directional semantics before locking. Multiple independent real CS panels,
literal label input, local and cross-View handles (|, |:q, |Q:q,
|CODER:code, |HELP:q), target/qtarget routing, Q role/alias admission,
queue/monitor panels, persisted View instances and switching are not
complete. Separate generic renderer and panel contracts from CS host
before enabling these templates in normal runtime. No Model/HC/Q changes.

One new native geometry corpus case: expected 264, last owner-confirmed
258. No assistant-side test execution or interactive acceptance claim.

## Primary View acceptance target — owner clarification

qmon.tmpl is the primary integration View, projecting three independent
chat Views: Q, CODER and HELP. All three expose their chat Panel as q.
Current target bindings: |Q:q, |CODER:q, |HELP:q.
CODER is a chat at this stage, not a separate code-editor Panel.
For the 1.9 target, coder.tmpl uses q id="q" and cs qtarget="|:q";
qmon.tmpl uses target="|CODER:q". Preserve the original uploaded 1.8
templates as historical regression fixtures, including |CODER:code.
No special-case renderer or new Panel type for CODER. QMON projects
existing instances without creating new bots. Runtime implementation
and acceptance remain open. Documentation clarification only.

## F09.5 / F10.6 — Expose as its own View instance

Owner clarification: Expose tool is a MenuPanel and therefore requires
its own View instance, not a nested selection-dialog loop.
Added system/library/views/expose/view.tmpl, binding the generic
menupanel to #SETUPS:menupanel:expose. Shared ViewSession registers
trusted named instances |ONBOARDING and |EXPOSE. Setup / Expose
activates |EXPOSE; the same terminal host renders the focused panel.
Back at Expose root restores |ONBOARDING and its existing menu
selection/draft. Switching does not recreate or close either View.
Shutdown closes both. No nested curses wrapper or custom Expose menu
renderer. Removed obsolete Expose menu-dialog resource. Port and order
dialogs remain ordinary dialog resources, not View definitions.

ViewSession is an initial in-memory named-instance/navigation mechanism;
not yet a persistent installed-instance registry or global | symbol
resolver. Separate installed-instance Expose launch, runtime config
updates and concrete transport integration remain pending. No new
dependencies or Model changes. Existing Expose test now checks separate
View identity, reopening, return and port/order actions. One additional
ViewSession regression; expected TOTAL 267, owner execution pending.


## D-023 — current required template and Expose tool shape (2026-12-10)

Owner: "view templatet on nyt hakemisto/view.tmpl, kun ne pitäs olla vaan nimi.tmpl"; "työkalu expose.tmpl ja paneelin nimi exposes".

Target (not yet implemented):
```text
system/library/
  views/
    cs.tmpl
    onboarding.tmpl
    expose.tmpl
  panels/
    exposes.py
```

The USER View library follows the same flat filename convention. View is a declarative composition; exposes is a reusable panel type. Keep |EXPOSE as its own View instance. Four primary fields: IP/port (USB also possible), service name, started, status. Read from actual Expose status via CS; start/stop commands through the same CS executor; no raw transport access, duplicate lifecycle store or authority from template. Use common selected PanelRegistry bindings rather than launcher-specific concrete imports; keep physical selection and explicit dependencies. Preserve pre-BOOT onboarding navigation/return, no network activation merely by opening a View. The earlier MenuPanel-based Expose implementation is evidence to retain, not the final installed tool. Current repo still contains nested cs/view.tmpl, onboarding/view.tmpl, expose/view.tmpl and no exposes.py. Update actual loader paths, resource closure, tests and selected registry together. Do not rename original 1.8 fixture corpus. No code change in notes checkpoint. W05.02/03, W06.09, W08.02 remain open.
