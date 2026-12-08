# Dot screenshots

The micro1 Daily Activity Log asks for 3–4 screenshots of your Dot work per hour. Taking them by hand breaks your focus, and forgetting them costs you the report. This folder takes the screenshots while you work and gets them ready for upload.

## What it does

- `dot-shots.lua` runs in Hammerspoon and counts the time ChatGPT is in front (the app or a chatgpt.com tab in Chrome), including time spent waiting for a response. To count all time the ChatGPT app is open, even behind other apps, run `hs.settings.set("dotShots.count", "open")` once in the Hammerspoon console and reload. After each random 5 to 10 minutes of that time it captures the display that holds ChatGPT, once your Dot chat has been open for 10 seconds. If you renamed your Dot, set `tab` at the top of the file to its name. Shots stay on your Mac in `~/Pictures/Dot/<date>/`.
- The `dot-screenshots` skill removes the shots the report would reject anyway: no Dot work on screen, workspace or settings screens, the wrong day, and duplicates. It then trims to the count Dot asks for, spread evenly across the day.

## What it does not do

- It does not edit, crop or blur any image.
- It does not drop shots that look off-role. It shows you the likely role fit, so the report holds no surprises.
- It does not add time. The report measures Dot time from its own records, and these shots do not change that.
- It sends nothing anywhere. You choose what to upload.

## Requirements

- A Mac
- [Hammerspoon](https://www.hammerspoon.org), free
- For the cleanup skill only: an AI agent CLI that can read files and view images, such as Claude Code, Codex or Antigravity. The screenshots work without one.

## Install

1. Get the files:

   ```bash
   git clone https://github.com/fbserg/skill-issue ~/skill-issue
   ```

2. Install Hammerspoon and open it once:

   ```bash
   brew install --cask hammerspoon
   open -a Hammerspoon
   ```

3. Load the screenshot module:

   ```bash
   mkdir -p ~/.hammerspoon
   ln -sfn ~/skill-issue/skills/shared/dot-screenshots/dot-shots.lua ~/.hammerspoon/dot-shots.lua
   echo 'dotShots = require("dot-shots")' >> ~/.hammerspoon/init.lua
   ```

   Then choose **Reload Config** from the Hammerspoon menu-bar icon.

4. Allow screen capture. Turn on Hammerspoon under System Settings > Privacy & Security > Screen Recording, then reload the config again. If you use Dot in Chrome, allow Hammerspoon to control Chrome when macOS asks.

5. Install the cleanup skill by linking the folder into your CLI's skills folder:

   | CLI | Command |
   |---|---|
   | Claude Code | `mkdir -p ~/.claude/skills && ln -sfn ~/skill-issue/skills/shared/dot-screenshots ~/.claude/skills/dot-screenshots` |
   | Codex | `mkdir -p ~/.codex/skills && ln -sfn ~/skill-issue/skills/shared/dot-screenshots ~/.codex/skills/dot-screenshots` |
   | Antigravity | `mkdir -p ~/.gemini/config/skills && ln -sfn ~/skill-issue/skills/shared/dot-screenshots ~/.gemini/config/skills/dot-screenshots` |

   Another agent CLI needs no install. Tell it to follow `~/skill-issue/skills/shared/dot-screenshots/SKILL.md`.

6. Save your copy of the micro1 reporting skill (its `SKILL.md`) as `~/Pictures/Dot/reporting-skill.md`. The cleanup skill checks screenshots against its rules.

### Check it works

The menu bar shows tiny braille dots that stack bottom up, one per quarter hour of reply time today: time while the Dot chat shows its Stop button. That is the closest match to the interaction time the micro1 report logs, which leaves out the gaps between messages. Each cell holds 2 hours, so `⣿⡆` is 2h 45m to 3h. The shots include the menu bar, so it stays cryptic. Click it for reply time, total ChatGPT time, the shot count and today's folder. The first shot lands after 5 to 10 minutes of work in Dot. If you get an alert about Screen Recording, step 4 is not done yet.

## Daily use

1. Work in Dot as usual. Leave Hammerspoon running.
2. Take one screenshot with the Dot chat and the workspace name visible, and save it in `~/Pictures/Dot/`.
3. At the end of the day, ask your agent to clean up the screenshots:
   - Claude Code: `/dot-screenshots`
   - Codex: `$dot-screenshots`
   - Any other agent: "Clean up my Dot screenshots."

   The first run asks for your M1 email, work account, company and role, and saves them in `~/Pictures/Dot/report-details.md`. It keeps 4 shots per started hour. Add Dot's number to keep a different count, such as `/dot-screenshots 12`.
4. The agent copies a ready message to your clipboard and opens the day's folder with the workspace screenshot and every kept shot selected. Paste the message in your Dot chat, then drag the selection in. Dot skips the questions you already answered.

Nothing is deleted. Valid shots cut for the count go to `archive/` in the day folder. Pull from there if Dot asks for more. Shots the report would reject go to `archive/rejected/`.

## Settings

The top of `dot-shots.lua` holds the interval (`every`, in seconds) and the save folder. Edit them and reload the Hammerspoon config.

## Update and uninstall

- Update: `git -C ~/skill-issue pull`, then reload the Hammerspoon config.
- Uninstall: delete the `require("dot-shots")` line from `~/.hammerspoon/init.lua`, then remove `~/.hammerspoon/dot-shots.lua` and the skill link from step 5. Your screenshots stay in `~/Pictures/Dot`.
