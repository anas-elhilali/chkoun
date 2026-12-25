# Chkoun? · La Fac Replay

Chkoun is a Moroccan campus hide-and-seek game with offline play against AI and multiplayer. This repository contains the 0.14 Replay source.

[Download Chkoun for Windows](https://github.com/anas-elhilali/chkoun/releases/latest/download/Chkoun-Windows.zip). Extract the folder and open **Chkoun.exe**. Everyone in a multiplayer room should use the same build.

Choose **Free for All** in Play vs AI or the host lobby. Press **1** to draw or holster your pistol in third person. Right-click to aim and left-click to shoot. Hitting another player earns 10 points. Missing or hitting a bystander costs 5 points and a three-second penalty. The highest score wins.

Open [`art-remake/next/game/project.godot`](art-remake/next/game/project.godot) in Godot 4.8, let the assets import, and press F6 from the main scene or F5 to run the project. Choose **Play vs AI** to try either role offline.

- [Controls and multiplayer setup](PLAY.txt)
- [Development, asset rebuilds, and QA](art-remake/next/HANDOFF.md)
- [Third-party licenses](Licenses/)

For a Windows export from a fresh clone, install the Godot 4.8 export templates and clear the custom release template path in the Windows export preset. Internet hosting from the exported game requires `cloudflared.exe` beside `Chkoun.exe`.
