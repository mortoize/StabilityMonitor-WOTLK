local function __m(value)local L=_G.MortoizeStabilityMonitor_DocumentationLocale;return L and L:Source(value)or value end
-- Opt-in bounded local diagnostics. No comm, native input or GC control.
local VERSION="0.3.0-RC5"
local M={version=VERSION}
MortoizeStabilityMonitor=M
local f=CreateFrame("Frame");f:Hide()
local function say(text)local L=_G.MortoizeStabilityMonitor_DocumentationLocale;text=L and L:Source(text)or text;print("|cffd7b56dMST|r: "..text)end
local function profileClock()return debugprofilestop and debugprofilestop() or 0 end
local function pack(...)return {n=select('#',...),...}end
local function database()
    if type(MortoizeStabilityMonitorDB)~="table" then MortoizeStabilityMonitorDB={} end
    return MortoizeStabilityMonitorDB
end
function M:Mark(name,ms)
    if not self.running then return end
    local event={name=tostring(name):sub(1,64),ms=ms or 0,at=GetTime()}
    local ring=self.trace.events;local n=self.trace.next
    ring[n]=event;self.trace.next=n%128+1;self.trace.count=math.min(128,self.trace.count+1)
end
function M:Begin(name)
    if not self.running then return end
    return {name=tostring(name):sub(1,64),start=profileClock()}
end
function M:Finish(token)
    if not self.running or not token then return end
    local ms=math.max(0,profileClock()-token.start)
    local phases=self.trace.phases;local name=token.name;local s=phases[name]
    if not s then
        if self.trace.phaseCount>=95 then name="other";s=phases[name] end
        if not s then s={count=0,total=0,max=0};phases[name]=s;self.trace.phaseCount=self.trace.phaseCount+1 end
    end
    s.count=s.count+1;s.total=s.total+ms;s.max=math.max(s.max,ms)
    if ms>=2 then self:Mark(name,ms) end
end
function M:Wrap(target,key,name)
    if type(target)~="table" or type(target[key])~="function" then return end
    self.wrappers=self.wrappers or {}
    for _,v in ipairs(self.wrappers) do if v.target==target and v.key==key then return end end
    local original=target[key]
    local wrapper=function(...)
        if not M.running then return original(...) end
        local token=M:Begin(name);local values=pack(pcall(original,...));M:Finish(token)
        if not values[1] then error(values[2],0) end
        return unpack(values,2,values.n)
    end
    self.wrappers[#self.wrappers+1]={target=target,key=key,original=original,wrapper=wrapper}
    target[key]=wrapper
end
function M:InstallPhases()
    self:Wrap(DBM,"StartCombat","DBM.StartCombat")
    self:Wrap(Skada,"ScanGroupBuffs","Skada.ScanGroupBuffs")
    local e=ElvUI and ElvUI[1]
    self:Wrap(e and e.InspectData,"Read","InspectData.Read")
    self:Wrap(e and e.InspectData,"Emit","InspectData.metrics-and-consumers")
    local c=MortoizeCarboniteRevisited
    self:Wrap(c and c.Indoor,"Decode","Carbonite.indoor-decode")
    self:Wrap(c and c.Indoor,"Locate","Carbonite.indoor-locate")
    local wa=WeakAuras and WeakAuras.MortoizePerformance
    if wa and wa.InstallPhases then wa.InstallPhases(self) end
end
function M:Trace()
    local trace=self.trace or database().lastRun;if not trace then say("No phase trace yet.");return end
    local names={};for name in pairs(trace.phases)do names[#names+1]=name end
    table.sort(names,function(a,b)return trace.phases[a].max>trace.phases[b].max end)
    for n=1,math.min(12,#names)do local name=names[n];local s=trace.phases[name]
        say(string.format(__m("%s count=%d total=%.2fms max=%.2fms"),name,s.count,s.total,s.max))
    end
    for n=1,math.min(16,trace.count)do
        local index=(trace.next-1-n)%128+1;local event=trace.events[index]
        if event then say(string.format(__m("%.3f %s %.2fms"),event.at,event.name,event.ms)) end
    end
    local wa=WeakAuras and WeakAuras.MortoizePerformance
    if wa and wa.QueueStatus then local u,n,b=wa.QueueStatus();say(string.format(__m("WA pending urgent/normal/background=%d/%d/%d"),u,n,b))end
end
function M:Start()
    if self.running then self:Stop() end
    self.samples={frames=0,total=0,max=0,over33=0,over50=0,over100=0,over250=0,over1000=0}
    self.started=GetTime();self.running=true
    self.trace={events={},next=1,count=0,phases={},phaseCount=0}
    database().enabled=true;database().lastRun=self.trace
    self:InstallPhases();self:Mark("measurement-start")
    if f.RegisterEvent then
        for _,event in ipairs({"PLAYER_ENTERING_WORLD","PLAYER_REGEN_DISABLED","PLAYER_REGEN_ENABLED","PLAYER_EQUIPMENT_CHANGED","UNIT_INVENTORY_CHANGED","ADDON_LOADED"})do f:RegisterEvent(event)end
    end
    f:SetScript("OnUpdate",function(_,dt)
        local s=M.samples;s.frames=s.frames+1;s.total=s.total+dt;s.max=math.max(s.max,dt)
        local ms=dt*1000
        if ms>=33 then s.over33=s.over33+1 end
        if ms>=50 then s.over50=s.over50+1 end
        if ms>=100 then s.over100=s.over100+1 end
        if ms>=250 then s.over250=s.over250+1 end
        if ms>=1000 then s.over1000=s.over1000+1 end
        if ms>=100 then M:Mark("frame-gap",ms) end
    end)
    f:Show();say("Measurement started. /mst stop prints the counters.")
end
function M:Stop()
    if self.running then self:Mark("measurement-stop") end
    self.running=false;f:SetScript("OnUpdate",nil);f:Hide();self:Status()
    database().enabled=false
    if f.UnregisterAllEvents then f:UnregisterAllEvents() end
    for _,v in ipairs(self.wrappers or {})do if v.target[v.key]==v.wrapper then v.target[v.key]=v.original end end
    self.wrappers={}
end
function M:Status()
    local s=self.samples
    if s then say(string.format(__m("frames=%d avg=%.2fms max=%.2fms >=33/50/100/250/1000ms=%d/%d/%d/%d/%d"),
        s.frames,s.frames>0 and s.total*1000/s.frames or 0,s.max*1000,s.over33,s.over50,s.over100,s.over250,s.over1000))end
    local loaded=0;for i=1,GetNumAddOns()do if IsAddOnLoaded(i)then loaded=loaded+1 end end
    say(string.format(__m("v%s build=%s loaded=%d heap=%.1fMiB; frame gaps do not identify their cause."),VERSION,select(2,GetBuildInfo()),loaded,collectgarbage("count")/1024))
end
function M:Libraries()
    for _,major in ipairs({"LibGetFrame-1.0","SpecializedAbsorbs-1.0","AceComm-3.0","CallbackHandler-1.0"})do
        local lib,minor
        if LibStub then lib,minor=LibStub:GetLibrary(major,true)end
        say(major.." minor="..tostring(minor))
        if lib and lib.MortoizeUnitDispatchFix then
            local stamp=lib.MortoizeUnitDispatchFix
            say("absorb guard="..tostring(stamp.revision).." current="..tostring(stamp.IsCurrent()))
        end
        if lib and lib.MortoizeScanFix then
            local stamp=lib.MortoizeScanFix
            say("scan engine="..tostring(stamp.revision).." current="..tostring(stamp.IsCurrent and stamp.IsCurrent()))
        end
    end
    local sched=DBMScheduler and DBMScheduler.MortoizeStability
    if sched then say(string.format(__m("DBM scheduler=%s callbacks=%d budget deferrals=%d max batch=%d max lateness=%.3fs"),sched.revision,sched.callbacks,sched.budgetYields,sched.maxBatch,sched.maxLateness))end
    local gp=GarbageProtectorDB
    say("GarbageProtector saved enabled="..tostring(gp and gp.Enabled).." memory refresh interception="..tostring(gp and gp.HandleUpdateAddOnMemoryUsage))
    say("Memory counters may be stale. This monitor does not alter hooks or force collection.")
end
SLASH_MORTOIZESTABILITY1="/mst"
SlashCmdList.MORTOIZESTABILITY=function(msg)
    local command=(msg or ""):lower():match("^%s*(.-)%s*$")
    if command=="start"then M:Start()elseif command=="stop"then M:Stop()
    elseif command=="help"then local L=_G.MortoizeStabilityMonitor_DocumentationLocale;if L then L:OpenHelp()end
    elseif command=="libs"then M:Libraries()elseif command=="trace"then M:Trace()
    else M:Status();say("/mst start | stop | status | libs | trace")end
end
f:SetScript("OnEvent",function(_,event,arg)
    if event=="ADDON_LOADED" and arg=="MortoizeStabilityMonitor" and not M.running then
        if f.UnregisterEvent then f:UnregisterEvent("ADDON_LOADED") end
        if database().enabled then M:Start() end
        return
    end
    if not M.running then return end
    if event=="UNIT_INVENTORY_CHANGED" and arg~="player" then return end
    if event=="ADDON_LOADED" then M:InstallPhases();return end
    M:Mark(event)
end)
if f.RegisterEvent then f:RegisterEvent("ADDON_LOADED") end
