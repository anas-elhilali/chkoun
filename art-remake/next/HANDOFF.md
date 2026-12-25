# Chkoun 0.14 · La Fac Replay

This release includes the campus, Prop Hunt, campus events and round replays.

## Start here

- Run `../../Chkoun.exe` or extract the latest Windows release from GitHub. Keep the helper and Licenses beside the game. See PLAY.txt for controls and hosting.
- For development open `game/project.godot` in Godot 4.8. This directory is the active 0.14 Replay source.
- Play vs AI starts either role offline. Hold M for the campus plan. Thieves hold E facing an available item. The chase duration, hold duration and personal whistle timing are in game/settings.gd. Jailbreak rescues happen at the olive tree.
- Use the same 0.14 Replay build on every PC in a room. The campus uses FAC1 invites.

## Assets and map

- game/people.glb matches ../../cast-rig/out/people.glb. To repack the seven meshes and nine clips from ../../cast-rig use Blender 5.1 in background mode with --factory-startup --python pack.py -- out/people.glb. The runtime poses, guard grip, wrists and transitions are in game/actor_anim.gd and game/art.gd.
- The source is ../../blender-map/campus_map.glb. Rebuild with python pack_campus.py and python bake_campus.py from here using NumPy and OpenCV. The import drops posed extras and their loose props so only the animated crowd plays. It preserves the original textures and exports interactive props separately. Run pack_campus.py first to generate loot_parts.json and game/loot.json, then bake_campus.py. Use qa/props.gd to verify that all items are reachable.
- The map uses Blender X and negative Y for Godot X and Z. game/campus.gd handles the walk grid, building entrances, camera and visibility. The elevation test uses sampled 3D cover over lecture hall seats. Door labels and map pins share game/stops.gd.
- After changing map geometry, import into Godot, run the rendered --path game --script ../plan.gd and import again. This rebuilds game/campus_plan.png. The map uses a 96 by 80 metre projection around the campus. win_icon.gd packages Fez.svg as a Windows .ico.

## Free for All checks

Run qa/ffa.gd for scoring and respawns, qa/ffa_ui.gd for the third-person pistol and qa/ffa_net.gd for local multiplayer.

## Theft build checks

Run qa/theft.gd for independent timers, simultaneous claims and scripted Play vs AI matches. The updated rules, fixes, debug, full, network and guest scripts cover host rules, rendering and local multiplayer. All players must use the same build.

## Original release checks (before the theft update)

Use a private APPDATA such as appdata/root under this directory. The Godot 4.8 console binary is ../../../../work/engine/Godot_v4.8-stable_win64_console.exe relative to this file.

- Headless tests use --headless --path game --script ../qa/TEST.gd for campus, streets, rules, fixes, network, full, cast and debug. Results include 22 of 22 walkthrough points, all 30 stop routes, 16,525 connected navigation cells, zero invalid positions in a 50 second maximum crowd trial, 51 rule checks and 23 regression checks.
- Use --path game --audio-driver Dummy --script ../qa/TEST.gd for guest, pages, look and sounds. Append -- images for cast to save rendered poses in shots. The cast passed 243 headless checks and 256 checks with rendered images. The offline mix used qa/mix.gd and qa/mix.py.
- Local two- and eight-player tests covered deliveries, disguise, handoff, role changes, recruitment, guard pings and synthetic proximity voice. The full test used 46 bystanders.
- perf.gd uses a fixed in-play view, 46 bystanders, two players and uncapped rendering. Three full-quality 1280 by 720 runs on the RTX 3050 Laptop GPU gave medians of 7.81 ms per frame on campus and 6.81 ms in the harbour. Live performance varies with the camera and crowd.
- From this directory, import with `--headless --path game --import`, then export with `--headless --path game --export-release Windows`. The preset writes to the workspace's top-level `Chkoun.exe`. The portable editor needs write access to its `editor_data/temp` folder. Keep PLAY.txt, cloudflared.exe and the license files with the release.
- To test exported data, run the console engine with --main-pack pointing to the absolute Chkoun.exe path and --script pointing to the absolute qa/debug.gd path. Both roles passed all 77 checks against the embedded data. The actual EXE also launched on Vulkan and exited cleanly from a normal window close. Avoid --quit-after for shutdown checks because it bypasses the game's audio cleanup.

