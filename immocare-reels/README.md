# ImmoCare4U reels

Hooks, scripts, pacing and 3D craft: `.claude/skills/viral-video/SKILL.md`. 3D insert template: `blender/house_pop.py`.

Toolchain + house style for turning a raw phone clip into a finished ImmoCare4U reel.
The full workflow and the approved style are in `.claude/skills/immocare-reel/SKILL.md`.

Quick start:

```bash
bash pipeline/setup.sh                                   # once per machine
python3 -W ignore pipeline/prepare.py "<drive link>" /tmp/work
# write plans/<date>_<topic>.py from the printed word index (copy the example plan)
cd pipeline && ./build.sh /tmp/work ../plans/<plan>.py ImmoCare4U_<topic>
```

Assets: Poppins (SIL OFL, `assets/fonts/OFL.txt`), ImmoCare4U logo and platform logos from immocare4u.com,
music and sound effects generated with ElevenLabs for ImmoCare4U.
