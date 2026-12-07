# Dot screenshots

The micro1 Daily Activity Log asks for 3–4 screenshots of your Dot work per hour. Taking them by hand breaks your focus, and forgetting them costs you the report. These two pieces take the screenshots while you work and get them ready for upload.

## What it does

- `dot-shots.lua` (Hammerspoon) takes one full-screen screenshot per 10 minutes of Dot use. A minute counts only while ChatGPT is in front and you have typed or moved the mouse in the last two minutes. Shots stay on your Mac in `~/Pictures/Dot/<date>/`.
- The `dot-screenshots` skill removes the shots the report would reject anyway: no Dot work on screen, workspace or settings screens, the wrong day, and duplicates. It then trims to the count Dot asks for, spread evenly across the day.

## What it does not do

- It does not edit, crop or blur any image.
- It does not drop shots that look off-role. It shows you the likely role fit, so the report holds no surprises.
- It does not add time. The report measures Dot time from its own records, and these shots do not change that.
- It sends nothing anywhere. You choose what to upload.

## Install

1. `brew install --cask hammerspoon`, then open Hammerspoon.
2. Link or copy `dot-shots.lua` to `~/.hammerspoon/dot-shots.lua`.
3. Add `dotShots = require("dot-shots")` to `~/.hammerspoon/init.lua` and reload the config.
4. Turn on Hammerspoon under System Settings > Privacy & Security > Screen Recording. If you use Dot in Chrome, allow Hammerspoon to control Chrome when macOS asks.
5. Save your copy of the micro1 reporting skill as `~/Pictures/Dot/reporting-skill.md`. The skill checks screenshots against its rules.

At the end of the day, run `/dot-screenshots <your job title> <count Dot asked for>`, then upload the shots left in that day's folder.
