# SDD ledger — plan: docs/superpowers/plans/2026-11-27-edicion-videos-lumina.md
Ruling: no git repo and no git init — plan says no commits; ledger kept by hand, final review reads files — costs a diff-based review range if wrong
Pre-flight: T1->T2 retime/agrupar/base/marca.json match; T2->T3 armar CLI and verificar salida match. No conflicts.
Task 1: Ruling: added `verificar.py bases` (plan step 5 was manual ffprobe) — automates dims/sync/loudness/peak — costs nothing if wrong
Task 1: Ruling: added limiter after loudnorm — AAC overshoot gave +0.1 dBTP on v2 (tape noise) against a <= -1 requirement — loudness -14.4 instead of -14
Task 1: Ruling: v1 blur boxes widened/time-stepped (plan step 6 allows) — handwritten client data reached x=0.61 and y=0.95 — some faces briefly blurred during fast pans
Task 1: complete (no git; tests: verificar.py datos + bases → OK; privacy reviewed at 10 fps on base.mp4, nothing legible)
Task 2: Ruling: Inter shipped as plantilla/inter.woff2 (from local @fontsource-variable/inter, OFL) — lint requires @font-face to a local file and the HyperFrames cache only holds text subsets — none if wrong
Task 2: Ruling: hook box reaches y~600 (3 lines at 86px; plan table said 300–520), contact panel top 800, header pill 34px, end card top 330 — fit and legibility, all inside safe area — cosmetic
Task 2: Ruling: the planned full HyperFrames render froze and rebooted the machine (started 21:40, boot 21:46). Now: HyperFrames renders only overlays (png-sequence, transparent, no <video>), ffmpeg composites over base.mp4; every heavy process runs under systemd-run MemoryMax=1200M — same look; costs temp disk for PNG frames
Task 2: Ruling: added to `verificar.py salida` a frame comparison with base.mp4 — guards the new composite (opaque overlay or bt601 colour shift) — none
Task 2: complete (tests: verificar.py salida v3-anuncio → 27.300s -14.3 LUFS peak -2.5 OK; lint 0 errors; 55-frame sheet + full-size contact panel and end card read digit by digit)
Task 3: Ruling: AAC with -aac_coder fast (shared AAC constant) — root cause of the +2.3 dBTP failure on v1 final (and earlier +0.1 on v2 base) was ffmpeg's twoloop coder — marginally lower coding efficiency at 192k
Task 3: Ruling: peak limit tightened from -1.0 to -2.0 dBTP in verificar (RED on v1: base carried a twoloop click at 0.7 s, -1.6) — GREEN after rebuilding bases with AAC fast; all three finals re-rendered — a legit loud transient above -2 would fail the check
Task 3: Ruling: v2 final failed peak check (-1.6 > -2.0) from encoding AAC twice (base → final). base() now also writes lossless audio.wav (asplit, same pass) and render() encodes the final audio from it, once — costs ~5 MB per video in build/
Task 3: Ruling: loudnorm (dynamic) leaves a 33 ms timestamp gap at EOF so atrim cut the wav short; samples verified in sync (0 ms lag at 15 points) — asetpts=N/SR/TB + apad before final atrim; `bases` checks wav length within 5 ms — none
Task 3: Ruling: reviewer Important #1 (new audio.wav path unverified) — addressed by re-rendering all three and running `salida` on each — none
Final: minor (deferred): captions stretched to the next group cross a cut for 0.11–0.14 s in v1 (armar.py agrupar)
Final: minor (deferred): `datos` checks cuts against unrounded times (checked by hand with frame-rounded cuts: no word clipped)
Final: minor (deferred): unmatched `correcciones` keys fail silently (checked by hand: all keys match today)
Final: minor (deferred): `salida` HTML digit check is tautological; digits verified by reading rendered frames
Final: minor (deferred): captions are hidden only during the contact beat window; an earlier `a` would let them overlap the panel
Final: minor (deferred): no assert that source start_time == 0 (checked by hand: all 0)
Task 3: complete (tests: verificar.py datos + bases → OK; salida v3 27.300s -14.2/-2.9, v1 28.300s -14.4/-2.6, v2 45.400s -14.4/-2.3 → OK; 0 black frames; end cards read digit by digit; v1 privacy re-checked on final)
Final review: fresh reviewer (opus) — 0 Critical, 1 Important (fixed by re-render + salida), 6 Minor deferred
Ruling: plan workspace kept (no git repo, so this ledger is the only record) — a few KB on disk
Revision 2 (28/11, user: "muy plano"): punchy slams with whoosh/impact/pop aligned to landing, camera punch-zoom + shake (zoompan), flash; spotlight ellipse (feathered blur + brand side lights) replaces blur boxes on José/Miguel; Dropi screen unblurred + sharpened + slow push (user asked); 138 pedidos (Whisper "haciendo 38" = "ciento 38"); colour grade + denoise + CAS; voice EQ/comp/de-ess, pre-limit, -10.5 LUFS; FAAAH (TikTok @561.phanito, downloaded at user's request) over muted "Bueno muchachos" at v3 start.
Ruling: copyrighted song (La Clase) not downloaded or pitch-shifted to evade detection — refused; user can add it in-app or supply a file to place unaltered — costs the song if they don't
Ruling: voice target -10.5 LUFS (was -14) with a pre-limiter — user found it too soft; checks now [-12,-9] LUFS, final peak <= -1 dBTP — louder, slightly less dynamic
Ruling: pipeline runs detached (setsid) — sessions/machine restarted 3 times mid-run — none
