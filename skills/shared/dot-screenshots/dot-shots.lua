-- Dot screenshots: one full-screen shot per 10 minutes of active Dot use, for the micro1
-- Daily Activity Log. Dot runs in ChatGPT. Time counts only while the ChatGPT app, or a Chrome
-- tab on chatgpt.com, is in front and the keyboard or mouse moved in the last two minutes.
--
-- Shots land in ~/Pictures/Dot/<YYYY-MM-DD>/ by this computer's local date. A menu-bar item
-- shows the day's Dot minutes and shot count, and opens the folder.
--
-- Install:
--   1. brew install --cask hammerspoon, then open Hammerspoon.
--   2. Save this file as ~/.hammerspoon/dot-shots.lua.
--   3. Add this line to ~/.hammerspoon/init.lua:  dotShots = require("dot-shots")
--   4. Reload the Hammerspoon config, then turn on Hammerspoon under
--      System Settings > Privacy & Security > Screen Recording. If you run Dot in Chrome,
--      allow Hammerspoon to control Chrome when macOS asks.
local bundle = "com.openai.chat"
local tick = 15
local every = 600
local idleLimit = 120
local root = os.getenv("HOME") .. "/Pictures/Dot"

local M = {}

local function activeSeconds(dir)
    local file = io.open(dir .. "/active-seconds")
    if not file then return 0 end
    local seconds = assert(tonumber(file:read("a")), dir .. "/active-seconds is not a number")
    file:close()
    return seconds
end

local function show(dir, seconds)
    local shots = 0
    for name in hs.fs.dir(dir) do
        if name:match("%.png$") then shots = shots + 1 end
    end
    M.menu:setTitle(string.format("Dot %dm · %d📸", seconds // 60, shots))
end

local function onDot()
    local app = hs.application.frontmostApplication()
    if not app then return false end
    if app:bundleID() == bundle then return true end
    if app:bundleID() ~= "com.google.Chrome" then return false end
    -- Fails with no Chrome window, or until Hammerspoon may control Chrome (asked once).
    local ok, url = hs.osascript.applescript('tell application "Google Chrome" to get URL of active tab of front window')
    return ok and url:match("^https://chatgpt%.com/") ~= nil
end

local function step()
    if hs.host.idleTime() > idleLimit or not onDot() then return end
    local day = os.date("%Y-%m-%d")
    local dir = root .. "/" .. day
    hs.fs.mkdir(root)
    hs.fs.mkdir(dir)
    local before = activeSeconds(dir)
    local after = before + tick
    local file = assert(io.open(dir .. "/active-seconds", "w"))
    file:write(after)
    file:close()
    if after // every > before // every then
        -- Without the permission macOS returns only the wallpaper.
        if not hs.screenRecordingState() then
            hs.alert.show("Dot screenshot skipped: grant Screen Recording to Hammerspoon", 10)
            return show(dir, after)
        end
        -- screencapture keeps the display's native Retina size. hs.screen:snapshot() saves 4x.
        local window = hs.window.focusedWindow()
        local frame = (window and window:screen() or hs.screen.mainScreen()):fullFrame()
        local path = dir .. "/" .. day .. "_" .. os.date("%H%M%S") .. ".png"
        local output, ok = hs.execute(string.format("/usr/sbin/screencapture -x -R%d,%d,%d,%d '%s' 2>&1",
            frame.x, frame.y, frame.w, frame.h, path))
        assert(ok and hs.fs.attributes(path), "screencapture failed: " .. output)
    end
    show(dir, after)
end

hs.fs.mkdir(root)
M.menu = hs.menubar.new()
M.menu:setTitle("Dot")
M.menu:setMenu(function()
    return {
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
        M.menu:setTitle("Dot ⚠️")
        hs.alert.show("Dot screenshot failed: " .. tostring(err), 10)
    end
end)
return M
