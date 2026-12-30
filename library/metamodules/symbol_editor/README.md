# Symbol Editor

Generic local symbol projection for `#`, `$`, `&`. Uses the selected installed REST operation map, restricted EXP, native CS and actual TER completion. Specialized owners (including system libraries, BOT definitions, installed routines, operation maps, and configuration) are read-only here.

Fresh local instance: select the existing structured STATE, #SITE, #MM, #REST and EXP facilities. Run:

```cs
install metamodule symbol_editor
run.start symbol_editor:rest_save
run.start symbol_editor:rest_delete
```

Select a local REST SITE Expose using the normal configuration owner:

```json
{"type":"rest","mode":"#","port":8887,"site":"#SITE:symbol_editor","rest_modules":["symbol_editor"]}
```

Start the selected Expose via `expose.start >symbol_editor` if that is its configured name. The package does not create or start an Expose automatically. Local REST SITE is not the public WebEngine projection.

The list operation projects names and read-only flags, not bulk values. A selected item reads one exact typed snapshot through `?REST`. Save/delete use the same installed map, a captured value/presence and the existing TER lease/receipt. No automatic retry.
