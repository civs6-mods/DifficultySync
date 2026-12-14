-- Civ6Common includes ToolTipHelper in the standard advanced setup screen.
-- Use its additive loader only in this context. Leave every built-in file intact.
if ContextPtr:GetID() ~= "AdvancedSetup" or DSYNC_Loaded then return end
if not GameParameters_UI_AfterRefresh or not Controls.ParametersStack then return end
DSYNC_Loaded = true

local section = {}
local previousRefresh = GameParameters_UI_AfterRefresh
local function buildSection()
    local parent = Controls.ParametersStack
    local order, anchor = {}, nil
    for i,child in ipairs(parent:GetChildren()) do
        order[tostring(child)] = i
        if tostring(child) == tostring(Controls.PrimaryParametersStack) then anchor = i end
    end
    assert(anchor, "Missing primary section")
    section.context = ContextPtr:LoadNewContext("DSyncSection", Controls.AdvancedOptionsWindow, "DSyncSection", true)
    section.context:BuildInstanceForControl("DSyncTitle", section, parent)
    local name = Locale.Lookup("LOC_DSYNC_SECTION_NAME")
    if not name or name == "" or name == "LOC_DSYNC_SECTION_NAME" then
        local lang = Locale.GetCurrentLanguage()
        name = lang == "zh_Hans_CN" and "玩家同步AI难度加成"
            or lang == "zh_Hant_HK" and "玩家同步AI難度加成"
            or "DifficultySync"
    end
    section.SectionName:SetText(name)
    section.Title:ReprocessAnchoring()
    section.context:BuildInstanceForControl("DSyncOptions", section, parent)
    order[tostring(section.Title)] = anchor + 0.25
    order[tostring(section.Options)] = anchor + 0.5
    parent:SortChildren(function(a,b) return order[tostring(a)] < order[tostring(b)] end)
    print("DifficultySync: section ready")
end

local function updateSection(o)
    local active = o.Parameters.DSYNC_MODE ~= nil
    if active and not section.Options then buildSection() end
    if not section.Options then return end
    section.Title:SetHide(not active)
    section.Options:SetHide(not active)
    if not active then return end
    -- Reparent only our own stock drivers, including instances reused after a
    -- difficulty change. Native destruction, tooltips and selection stay intact.
    for _,child in ipairs(Controls.PrimaryParametersStack:GetChildren()) do
        local p = g_SortingMap[tostring(child)]
        if p and p.ParameterId:sub(1,6) == "DSYNC_" then
            child:ChangeParent(section.Options)
        end
    end
    section.Options:SortChildren(function(a,b)
        local p, q = g_SortingMap[tostring(a)], g_SortingMap[tostring(b)]
        if not p or not q then return not p and q ~= nil end
        return o.Utility_SortFunction(p,q)
    end)
    section.Options:CalculateSize()
    section.Options:ReprocessAnchoring()
end

function GameParameters_UI_AfterRefresh(o)
    if not section.failed then
        local ok, err = pcall(updateSection, o)
        if not ok then
            section.failed = true
            if section.Options then
                for _,child in ipairs(section.Options:GetChildren()) do
                    child:ChangeParent(Controls.PrimaryParametersStack)
                end
                section.Options:SetHide(true)
            end
            if section.Title then section.Title:SetHide(true) end
            print("DifficultySync: using default stack", tostring(err))
        end
    end
    return previousRefresh(o)
end
