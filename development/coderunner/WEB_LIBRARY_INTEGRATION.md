# Web System Library source integration

Status: UNLOCKED development evidence; source import, not build/runtime admission.

The single primary source tree is `system/library/WebLayoutMONO/`. WebEngine,
WebGUI, WebSVG, S3D and Style remain independent package directories within it.
Do not maintain separate copies at other AIGMos paths. Host compositions choose
the libraries they actually use. The standalone repositories are prospective
backup destinations, not boot or installation dependencies.

## Provenance

- WebLayoutMONO source commit: `62164c3d19a698f63a6190502263b0414e6f8cf7`.
- Exact source tree: `5ec97a49fcd693b02c781155dd3990b1bb8031d7` (178 files, all subtree identities verified).
- WebEngine standalone main commit: `5b65a61169cd2df1751abe91eab2cec9aef5c0aa`; all standalone files match the imported WebEngine package.
- WebGUI standalone main commit: `0dea8e711e0de84bf9da26826f0f40af4d4d8396`; all standalone files except the default theme CSS line endings match the imported WebGUI package. Preserve the monorepo snapshot byte-for-byte.
- Existing upstream notices, contracts, source, tests and package metadata are retained.
  In particular S3D remains proprietary source-available under its existing LICENSE;
  the import does not grant downstream redistribution, integration or deployment rights.

## AIGMos integration boundary

The current selected CP build scanner validates Python source headers, not
browser JavaScript, and emits selected source only. The imported packages are
not silently selected or exported. Explicit non-Python resource selection and
provenance must be added to the existing builder before deployment. No new
module manifest type, resolver, runtime registry or access authority is introduced.

WebEngine runs browser projection logic; it is not itself an HTTP listener.
AIGMos HC.EXPOSE must own any selected machine front binding. DWH remains
declaration authority; IAM and AC remain identity and operation boundaries.
No private files, tests, package metadata, credentials or unselected libraries
are exposed merely because they exist in this source tree. No GitHub backup
mapping or credentials are provisioned by this import.

## Local verification (operator)

From the repository root:

```sh
git rev-parse HEAD:system/library/WebLayoutMONO
(cd system/library/WebLayoutMONO/WebEngine && node --test)
(cd system/library/WebLayoutMONO/WebGUI && node --test)
```

The expected initial tree identity is `5ec97a49fcd693b02c781155dd3990b1bb8031d7`. Tests have not been executed in this session. The embedded upstream workflow files remain historical package files and are not installed as root GitHub Actions workflows.

Next: selected resource closure and normal HC.EXPOSE binding, then shared CS/AC-backed projectors and MetaModule composition. Backup remains explicitly operator-authorized; no remote backup writes during development.
