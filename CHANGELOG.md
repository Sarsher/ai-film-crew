# Changelog

## 2026-12-21, all roles completed

A comparison with the working notes behind this skill showed gaps in every role. Added:

- Screenwriter: choice of topic, from idea to approved script, measured openings, what to do with a stuck draft; new guide `story-formats.md`.
- Director: samples of style, live action that looks filmed, silent seconds, working from a sample film.
- Operator: how to write an important move in full, a move that came back wrong, animating one picture, camera by kind of film.
- Generation: number of references, voices for other beings, failed, slow and refused runs, slips and the words against them, one person speaking to the viewer.
- Editor: choice of voice per line, cover, description and upload; new guide `repairs.md`.
- Scripts: `check_prompt.py`, `locate.py`, `repair.py`, `still_shot.py`, `split_screen.py`, `cover.py`; for macOS `slow_frames.swift` and `person_masks.swift`.

Corrected: the clip's own voice is no longer the default; the silent opening second depends on the model; a voice shifted only in pitch still sounds like its owner. `build_cut.py`, `captions.py` and `finish.py` now write all four colour labels also when the source has none. The example prompt had one line running across two shots, now each shot closes its own quotation.

## 2026-12-21, camera angles

- Catalogue of unusual camera angles (`references/camera-angles.md`), checked against the returned clips of six films.
- For every new film the operator now invents similar angles from its own objects and places and chooses the best for about one shot in three.

## 2026-12-21, first version

First public version: four role guides (screenwriter, director, camera operator, editor), a guide to cards, voices and video runs, templates, one worked example, twelve scripts for the cut and its checks.
