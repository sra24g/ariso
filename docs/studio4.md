# AR-ISO Studio 4

Open **Start Studio 4.cmd** from the installed skill. Keep the console open while using the local editor. Close it after a job completes. **Start Studio.cmd** still opens the classic panel. Only the new panel uses the new editor.

## First render

1. Start with the example or choose New project. Use a unique lowercase ID for each video. Reuse an ID to revise it.
2. Enter a topic, three short headlines, and optional separate voice lines. Use Bangla or English. Set seconds per scene for music-only cuts. When narrated, the actual duration of each take controls the scene.
3. Select Recommend three styles. The selection uses keyword matching and checks the chart data. You can also choose motion and palette independently. See [the three measured style designs](../newstyles.md).
4. Enter original and final values for Ledger, whole and part for Orbit. Both numbers must use the same unit. Leave these empty for a nonnumeric workflow.
5. Add the title, description, tags and sources under Publishing. Draft hooks generates five starting points and runs the bundled SEO skill's validator. Review generated copy, claims and duplicate warnings. Follow [the production checklist](../workflows/studio4-production.md).
6. Render preview. Watch the result, then export final. Re-render the preview after any changes. The editor uses 360p on small machines, otherwise 540p at 15 fps. Final export defaults to 1080p at 30 fps. Select 720p to reduce work. Both portrait and landscape layouts redraw their contents.
7. Find the MP4 under previews or exports and the thumbnail, review reports, plan and narration under projects/v4-<id>/. The pipeline also copies final media to the local cloud/drive_mirror/final_ads folder. It does not publish it online.

The monitor lists the original examples and new previews. A project selection loads saved inputs and available outputs. Save style defaults remembers the language, palette and format on this device. Do not put passwords, secrets or private tokens in the form.

## Scene artwork

Place PNG, JPEG or WebP artwork up to 12 MiB in assets/studio4/. Use simple filenames such as leaf.png. In Scene artwork choose Refresh artwork, then choose a file per scene. A supplied still replaces the illustration and receives a slow camera push. Leave the selector on Diagram to restore a generated illustration. Charts always draw the supplied data. For JSON jobs the artwork field is an array of three filenames or empty strings. Any change to the selected file requires a new preview.

## Speech, music and type

- Offline uses eSpeak NG. Natural, bright and calm change rate and pitch. Word times are estimated. It trims quiet edges of offline takes and caches matching takes. Copy config/example-pronunciation.json to config/pronunciation.json and add pronunciation substitutions there as a JSON object mapping source text to spoken text. Review resulting captions.
- ElevenLabs and Gemini use the existing local environment settings. A named provider is required to succeed when selected explicitly. Auto tries configured cloud providers first and can incur charges. For a CLI brief, voices and speaker_ids are optional arrays with one provider or ID per scene. Keep credentials out of briefs. Original speech takes are reused for a matching final where available.
- The supplied engine uses its existing synthesized music and transition effects. The classic panel also accepts external voice recordings and word timing files. Use original or licensed material.
- Data charts, step graphics, illustrated tiles, projected blocks and a simple speaking character run in the new editor. Nine existing guides are in styles/. Their color presets are starting points, not a reconstruction of every shot. Animated mouth timing follows word intervals. This is not phoneme animation or a 3D simulator.

## Local commands

Run in PowerShell from the installed folder. The examples run serially. Copy the sample JSON before editing. A matching preview must pass the gate before final export.

~~~powershell
$python = ".\.venv\Scripts\python.exe"
& $python -X utf8 core/studio4.py config/example.json --draft
& $python -X utf8 core/studio4.py config/example.json
& $python -X utf8 core/studio4.py config/example.json --final
& $python -X utf8 core/studio4.py config/batch.json
& $python core/style_probe.py exple projects/reference-review
& $python scripts/retention.py projects/v4-ledger-example/sync_config.json retention.csv
& $python scripts/style_pack.py plum "Plum steps" steps "#FFFAFF" "#24142A" "#842A68" "tutorial plum"
~~~

The local style probe writes palette measurements, motion peaks and frame strips. For long videos it retains at most 600 color samples and 30 representative frames. Review the underlying source for actual cut boundaries and typography. The retention CSV needs seconds and retention_percent columns from your own analytics. It measures drops in percentage points. The style installer accepts data-only JSON presets and checks contrast. Restart the dashboard to load new presets.

## Maintenance

Setup Studio 4.cmd uses uv, Python 3.12 and the pinned requirements. Run it for missing packages. Chrome, FFmpeg, FFprobe, Node and Git are separate dependencies. The YouTube SEO Writer files are bundled under dependencies/. The health check reports missing components. The dashboard offers safe repairs for supported faults. Review other findings manually.

The renderer caches frames by template, browser, plan, assets and output settings. Resume a stopped job by submitting the same brief. Changed timing or content invalidates the render cache. QA checks reported text fit, timing order, black frames, sampled motion and blank frames, audio peaks, resolution and decoding. A modest fit problem triggers a compact layout retry. Other unresolved problems block delivery. Visual review still matters for crowding, script quality and pronunciation.

~~~powershell
& $python scripts/system_health.py
& $python scripts/repair.py --dry-run
& $python -m pytest -q
& $python scripts/snapshot.py
& $python scripts/snapshot.py restore studio-EXAMPLE.zip
~~~

Use the exact name of a trusted local snapshot instead of studio-EXAMPLE.zip. Snapshots live under .codex/backups/ar-iso. Restore makes a safety snapshot first and overwrites the archived application files. It leaves additional files in place. These snapshots exclude projects, media exports, local preferences, .env and the virtual environment. Back up work separately. No automated public upload runs from the editor.


