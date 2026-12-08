-- Count foreground time in ChatGPT, and after each random 5 to 10 minutes of it capture the
-- display once the Dot chat has been in front for 10 seconds. Set `tab` to your Dot's name if you renamed it.
-- To count all time the ChatGPT app is open, even in the background, run once in the
-- Hammerspoon console:  hs.settings.set("dotShots.count", "open")
--
-- Shots land in ~/Pictures/Dot/<YYYY-MM-DD>/ by this computer's local date. It also counts
-- reply time: seconds while the Dot chat shows its Stop button, the closest match to the
-- interaction time the micro1 report logs. A menu-bar item shows reply time as braille dots,
-- and its menu has both totals and the folder.
--
-- Install:
--   1. brew install --cask hammerspoon, then open Hammerspoon.
--   2. Save this file as ~/.hammerspoon/dot-shots.lua.
--   3. Add this line to ~/.hammerspoon/init.lua:  dotShots = require("dot-shots")
--   4. Reload the Hammerspoon config, then turn on Hammerspoon under
--      System Settings > Privacy & Security > Screen Recording. If you run Dot in Chrome,
--      allow Hammerspoon to control Chrome when macOS asks.
local bundle = "com.openai.codex"
local tab = "Dot"
local tick = 5
local settle = 10
local gap = { 300, 600 }
local root = os.getenv("HOME") .. "/Pictures/Dot"

local M = { pending = false, count = hs.settings.get("dotShots.count") or "front" }
assert(M.count == "front" or M.count == "open", "dotShots.count must be front or open")

local function nextDue(seconds)
    return seconds + math.random(gap[1], gap[2])
end

local function readSeconds(dir, name)
    local file = io.open(dir .. "/" .. name)
    if not file then return 0 end
    local seconds = assert(tonumber(file:read("a")), dir .. "/" .. name .. " is not a number")
    file:close()
    return seconds
end

local function writeSeconds(dir, name, seconds)
    local file = assert(io.open(dir .. "/" .. name, "w"))
    file:write(seconds)
    file:close()
end

-- True while the Dot chat is mid-reply: the composer's Send button turns into Stop.
-- ChatGPT draws its content with web views, so ask it to expose them to accessibility.
local function replying()
    local app = hs.application.get(bundle)
    if not app then return false end
    local ax = hs.axuielement.applicationElement(app)
    ax:setAttributeValue("AXManualAccessibility", true)
    for _, window in ipairs(ax:attributeValue("AXWindows") or {}) do
        if (window:attributeValue("AXTitle") or ""):find(tab, 1, true) == 1 then
            local queue, seen = { window }, 0
            -- ceiling: 5000 elements per check, enough for a long chat. Search from the
            -- composer if chats outgrow it.
            while #queue > 0 and seen < 5000 do
                local e = table.remove(queue, 1)
                seen = seen + 1
                if e:attributeValue("AXRole") == "AXButton" and (e:attributeValue("AXDescription") or ""):find("^Stop") then
                    return true
                end
                for _, c in ipairs(e:attributeValue("AXChildren") or {}) do queue[#queue + 1] = c end
            end
        end
    end
    return false
end

local function show(dir, seconds, reply)
    local shots = 0
    for name in hs.fs.dir(dir) do
        if name:match("^%d%d%d%d%-%d%d%-%d%d_%d+%.png$") then shots = shots + 1 end
    end
    -- Shots include the menu bar, so the title stays cryptic: braille cells that fill one
    -- dot per quarter hour, bottom up, left column then right, so each cell holds 2 hours.
    -- The menu spells it out.
    local quarters, title = reply // 900, ""
    repeat
        local bits = 0
        for i = 1, math.min(quarters, 8) do bits = bits | ({ 0x40, 0x04, 0x02, 0x01, 0x80, 0x20, 0x10, 0x08 })[i] end
        title, quarters = title .. utf8.char(0x2800 + bits), quarters - 8
    until quarters < 0
    M.menu:setTitle(title)
    M.summary = string.format("%dh %02dm replying · %dh %02dm in ChatGPT · %d shots",
        reply // 3600, reply % 3600 // 60, seconds // 3600, seconds % 3600 // 60, shots)
end

-- Returns the focused ChatGPT window, or nil when ChatGPT is not in front.
local function unlocked()
    local session = hs.caffeinate.sessionProperties()
    return session and session.kCGSSessionOnConsoleKey and not session.CGSSessionScreenIsLocked
end

local function chatWindow()
    if not unlocked() then return end
    local window = hs.window.focusedWindow()
    if not window or not window:isVisible() then return end
    local id = window:application():bundleID()
    if id == "com.google.Chrome" then
        local ok, url = hs.osascript.applescript('tell application "Google Chrome" to get URL of active tab of front window')
        if not ok or not url:match("^https://chatgpt%.com/") or window ~= hs.window.focusedWindow() then return end
    elseif id ~= bundle then
        return
    end
    return window
end

local function step()
    local window = chatWindow()
    local day = os.date("%Y-%m-%d")
    local dir = root .. "/" .. day
    -- Reply time counts in either mode, even with ChatGPT behind other windows.
    if unlocked() and replying() then
        hs.fs.mkdir(root)
        hs.fs.mkdir(dir)
        writeSeconds(dir, "reply-seconds", readSeconds(dir, "reply-seconds") + tick)
    end
    local counting = window or (M.count == "open" and unlocked() and hs.application.get(bundle))
    if not counting then return end
    hs.fs.mkdir(root)
    hs.fs.mkdir(dir)
    local before = readSeconds(dir, "active-seconds")
    local after = before + tick
    writeSeconds(dir, "active-seconds", after)
    local reply = readSeconds(dir, "reply-seconds")
    -- The due time lives in memory, so a reload or a new day draws a fresh gap.
    if M.day ~= day then
        M.day = day
        M.due = nextDue(before)
    end
    if after >= M.due then
        M.pending = true
        M.due = nextDue(after)
    end
    -- The focused window title starts with the name of the open chat. Wait for the screen
    -- to settle after a switch to Dot.
    if window and window:title():find(tab, 1, true) == 1 then
        M.dotSince = M.dotSince or hs.timer.secondsSinceEpoch()
    else
        M.dotSince = nil
    end
    if M.pending and M.dotSince and hs.timer.secondsSinceEpoch() - M.dotSince >= settle then
        -- Without the permission macOS returns only the wallpaper.
        if not hs.screenRecordingState() then
            hs.alert.show("Dot screenshot skipped: grant Screen Recording to Hammerspoon", 10)
            return show(dir, after, reply)
        end
        -- screencapture keeps the display's native Retina size. hs.screen:snapshot() saves 4x.
        local frame = window:screen():fullFrame()
        local path = dir .. "/" .. day .. "_" .. os.date("%H%M%S") .. ".png"
        local output, ok = hs.execute(string.format("/usr/sbin/screencapture -x -R%d,%d,%d,%d '%s' 2>&1",
            frame.x, frame.y, frame.w, frame.h, path))
        assert(ok and hs.fs.attributes(path), "screencapture failed: " .. output)
        M.pending = false
    end
    show(dir, after, reply)
end

hs.fs.mkdir(root)
M.menu = hs.menubar.new()
M.menu:setTitle(utf8.char(0x2800))
M.summary = "No ChatGPT time yet"
M.menu:setMenu(function()
    return {
        { title = M.summary, disabled = true },
        { title = "Open today's screenshots", fn = function()
            local dir = root .. "/" .. os.date("%Y-%m-%d")
            hs.execute("/usr/bin/open " .. (hs.fs.attributes(dir) and dir or root))
        end },
    }
end)
if not hs.screenRecordingState(true) then
    hs.alert.show("Dot screenshots need Screen Recording for Hammerspoon", 10)
end
-- A Lua error stops an hs.timer for good, so show it and keep capturing.
M.timer = hs.timer.doEvery(tick, function()
    local ok, err = pcall(step)
    if not ok then
        M.menu:setTitle("⚠️")
        hs.alert.show("Dot screenshot failed: " .. tostring(err), 10)
    end
end)
return M
