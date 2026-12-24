# Changelog

Format: `(STAGE vX.Y.Z | dd/mm/yy) what changed`, newest first.
Version rules: last number +1 for bug fixes and small features, middle number +1 for new small features, first number +1 for overhauls.
Stage is ALPHA for now. (Versions before v0.10.0 were filled in afterwards from the build history.)

(ALPHA v0.15.6 | 24/12/26) Found the main cause of the GPU spike when changing maps: the animated theme-colour change repainted the whole page dozens of times. The theme colour now switches instantly (the background picture still fades in); in a profile this cut the painting work by about 30x.
(ALPHA v0.15.5 | 24/12/26) Map backgrounds are now small 1280x720 JPEGs (MapAssets/<Map>.jpg, about 100 KB each instead of 2-9 MB PNGs), so there is nothing big to decode when a map is chosen; the background layers are also isolated for cheaper compositing.
(ALPHA v0.15.4 | 24/12/26) The map background fade and the theme colour change now update about 24 times a second instead of every frame, to use less GPU.
(ALPHA v0.15.3 | 24/12/26) Removed the vignette; the map background is now completely still.
(ALPHA v0.15.2 | 24/12/26) The map background no longer moves at all; instead a vignette slowly darkens the edges each time a map is chosen. Removed the background-movement button.
(ALPHA v0.15.1 | 24/12/26) Lowered GPU use more: the background drifts once and then holds still (new 🌫 button turns the movement off), the background picture is shrunk to 1024 px in memory, and the selected-spot pulse is now a cheap ring animation that stops after a few pulses.
(ALPHA v0.15.0 | 24/12/26) Each lineup can now have 4 pictures (standing position, landmark, alignment, result): add them in the editor by choosing, dropping or pasting a screenshot (or an image link); the viewer shows them under the video and enlarges them on click. Packs carry image links only.
(ALPHA v0.14.4 | 24/12/26) Lowered GPU use: the toolbar no longer blurs the moving background, only the visible background layer drifts (no rotation), and the drift pauses when the window is hidden or not in front.
(ALPHA v0.14.3 | 21/12/26) Fixed the gap when a music loop restarts in the basic player: each loop copy rewinds as soon as it finishes and the hand-over timing adapts to the computer's real start-up delay.
(ALPHA v0.14.2 | 21/12/26) Fixed the pause between music tracks (intro to loop, loop to loop) in the basic player used when the page is opened from disk; the music button's tooltip now says which player is active.
(ALPHA v0.14.1 | 21/12/26) Map music now plays "<Map> Intro.wav" once and then loops "<Map> Loop.wav" seamlessly; if a map has no intro it just plays the loop. Music files converted to .wav and the old per-map .wav files removed.
(ALPHA v0.14.0 | 21/12/26) Viewer: picking a map fades in a faint, slowly drifting picture of it as the background, tints the theme to match the map, and plays quiet looping music for it (fades in and out, with a mute button).
(ALPHA v0.13.4 | 21/12/26) Reverted the Abyss molly size correction (back to the map's real scale).
(ALPHA v0.13.3 | 21/12/26) Made the molly circle on Abyss 15% smaller in radius (per-map size correction).
(ALPHA v0.13.2 | 21/12/26) Clarified that air time is measured from the moment the molly is fired to the first frame of the explosion.
(ALPHA v0.13.1 | 21/12/26) Fixed verified packs showing squashed in the bottom-left corner of the packs page (the version marker's CSS clashed with the verified-pack style).
(ALPHA v0.13.0 | 21/12/26) Added a tiny version marker (e.g. ALPHA v0.13.000) at the bottom-left of the viewer, editor and packs pages.
(ALPHA v0.12.1 | 21/12/26) Fixed molly circle size being too small: it now shows the real 4.5 m ability radius using each map's own scale (about 5.3% of the map width on Bind up to 7.0% on Split). Radius is set per agent in AGENTS.
(ALPHA v0.12.0 | 21/12/26) Authors can now update their own packs: swap lineups for newer versions from their library, add or remove lineups. Any edit removes the Fexr Verified tag until it is re-checked (enforced by the database).
(ALPHA v0.11.2 | 20/12/26) Fixed the molly circle (and START marker) changing size: they now scale with the map, so zooming or resizing keeps the same proportions.
(ALPHA v0.11.1 | 20/12/26) Fixed a stray "null" showing in the editor's wait box when no air time is entered.
(ALPHA v0.11.0 | 20/12/26) Added map zoom to the viewer and editor: +/− buttons, Ctrl+wheel or pinch, keys + - 0, and drag to pan.
(ALPHA v0.10.0 | 20/12/26) Added this changelog and version tracking, and autosync.py now uses the newest changelog line as the commit message.
(ALPHA v0.9.1 | 20/12/26) Filled in the Supabase URL, key and owner email in uploads.html and the setup SQL.
(ALPHA v0.9.0 | 20/12/26) Importing, adding from a pack or posting a pack now skips lineups that are near-identical to existing ones (landing spot, start spot and air time).
(ALPHA v0.8.1 | 20/12/26) Agent dropdown now shows the in-game agent headshots, with simple icons as a fallback.
(ALPHA v0.8.0 | 20/12/26) Added icons to the Agents dropdown; the selected agent is highlighted.
(ALPHA v0.7.0 | 20/12/26) Added accounts for uploading packs: unique usernames, password rules, only FriendlyFexr reserved.
(ALPHA v0.6.0 | 20/12/26) Added uploads.html: post packs of lineups, unpack them, download one lineup at a time, Fexr Verified filter; editor has an Upload button.
(ALPHA v0.5.0 | 20/12/26) Added a sticky toolbar and an Agents dropdown (Brimstone, Viper, Phoenix, Raze, Killjoy).
(ALPHA v0.4.0 | 20/12/26) Lineups are now saved in the browser with import, export, copy and paste; the editor is reachable from the viewer.
(ALPHA v0.3.0 | 20/12/26) Added spike cue labels (beeps speeding up, white sphere) showing when to fire.
(ALPHA v0.2.1 | 20/12/26) Fixed YouTube embed error 153.
(ALPHA v0.2.0 | 20/12/26) Wait time is now calculated from the spike timer, defuse time and air time plus burn; Duration counts air time only.
(ALPHA v0.1.1 | 20/12/26) Location and Origin are now X,Y points on the map image.
(ALPHA v0.1.0 | 20/12/26) First version: map viewer with molly lineups, editor and lineups.json.
