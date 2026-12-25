Continue AIGMos 1.9 development from the existing repository, not a new implementation:
https://github.com/Th3Hypn0tist/AIGMos-1.9/tree/coderunner

First read the current handover and GUI architecture owner decisions:
https://github.com/Th3Hypn0tist/AIGMos-1.9/blob/coderunner/development/coderunner/HANDOVER.md
https://github.com/Th3Hypn0tist/AIGMos-1.9/blob/coderunner/development/coderunner/GUI_ARCHITECTURE.md
Also read the latest WORKLIST.md, SYSTEM_ROUTINES.md, relevant CW/CCF contracts and actual code on the branch. Verify the current HEAD; the handover's code baseline is 3c9064c59a890aebc28c122f56ba8c35e12cfa0b.

The next goal is a minimal usable Studio layout editor on the normal AIGMos instance. #SITE comprises .tmpl data; directories define navigation/main pages/submenus, .tmpl recursively composes panes and basic layouts. TUI and WebEngine derive the same hierarchy and bindings; WebGUI renders panes and Style freely arranges them. Studio places existing panes in the whole page layout and saves .tmpl; every editor has a .tmpl, including Studio's own hand-authored seed. No duplicate layout engine, HTML application per editor, or second canonical hierarchy. Reconcile the existing #SITE/#WEB DWH contracts instead of inventing a competing format.

One ordinary startup: python3 AIGMos.py. Module-specific install is separate from System Library import; #R/#P are library definitions, & is only installed routine state. Coder currently has two local save services and unbound .tmpl declarations; verify them, do not claim a working web editor. Studio first on UI side, then compose Routine/Prompt views, then Chat Editor with shared component/tools and separate histories. WebEngine starts via /expose; bind/config/port handling and real CS/TER/STATE/IAM/AC boundaries stay as specified. Keep optional CP capabilities out of minimal MP/HardCore. No standalone Coder profile/root or web process, no hardcoded IP, no autonomous code/tests/git by Coder bots.

Work directly on coderunner; check the current branch before each coherent commit. Keep notes/contracts aligned. Do not run cloud code or tests; I run local verification. Report exact owner-run tests, commit links, blockers and missing pieces. Do not merge main, overwrite owner configuration, change KE integration, or claim success without evidence. KISS. Start by auditing the existing parser, view/panel primitives, #SITE and WebEngine projection and the current install slice; then implement the smallest coherent shared layout/Studio vertical that I can test from normal AIGMos. 
