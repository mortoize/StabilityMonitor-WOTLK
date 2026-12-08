local function __m(value)local L=_G.MortoizeStabilityMonitor_DocumentationLocale;return L and L:Source(value)or value end
-- Opt-in bounded local diagnostics. No comm, native input or GC control.
local VERSION="0.3.0-RC18"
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
function M:Mark(name,ms,detail,point)
    if not self.running then return end
    local event={name=tostring(name):sub(1,64),ms=ms or 0,
        at=point and point.at or GetTime(),profile=point and point.profile or profileClock(),
        frame=self.samples and self.samples.frames or 0}
    if detail then event.detail=tostring(detail):sub(1,64) end
    local ring=self.trace.events;local n=self.trace.next
    ring[n]=event;self.trace.next=n%128+1;self.trace.count=math.min(128,self.trace.count+1)
    return event
end
function M:Begin(name,detail)
    if not self.running then return end
    return {name=tostring(name):sub(1,64),start=profileClock(),at=GetTime(),
        frame=self.samples and self.samples.frames or 0,generation=self.generation,
        detail=detail and tostring(detail):sub(1,64)}
end
function M:Finish(token)
    if not self.running or not token or token.generation~=self.generation then return end
    local finish=profileClock();local ms=finish-token.start
    local phases=self.trace.phases;local name=token.name;local s=phases[name]
    if not s then
        if self.trace.phaseCount>=95 then name="other";s=phases[name] end
        if not s then s={count=0,total=0,max=0};phases[name]=s;self.trace.phaseCount=self.trace.phaseCount+1 end
    end
    s.count=s.count+1
    if token.frame~=(self.samples and self.samples.frames or 0) then s.crossFrame=(s.crossFrame or 0)+1 end
    if ms<0 then
        s.invalidClock=(s.invalidClock or 0)+1
        self.trace.profileClockBacksteps=(self.trace.profileClockBacksteps or 0)+1
        local event=self:Mark("profile-clock-backstep",0,name)
        if name=="other" then event.sourceName=token.name end
        return
    end
    s.total=s.total+ms
    if ms>s.max then
        s.max=ms;if name=="other" then s.maxSourceName=token.name end;s.maxDetail=token.detail;s.maxStart=token.start;s.maxFinish=finish
        s.maxAt=token.at;s.maxFrame=token.frame;s.maxEndFrame=self.samples and self.samples.frames or 0
    end
    if ms>=2 then
        local event=self:Mark(name,ms,token.detail)
        event.startProfile=token.start;event.startAt=token.at;event.startFrame=token.frame
        if name=="other" then event.sourceName=token.name end
    end
end
function M:Wrap(target,key,name,labelIndex,constantDetail)
    if type(target)~="table" or type(target[key])~="function" then return false end
    self.wrappers=self.wrappers or {}
    for _,v in ipairs(self.wrappers) do if v.target==target and v.key==key then return target[key]==v.wrapper end end
    local original=target[key]
    local generation=self.generation
    local wrapper=function(...)
        if not M.running or M.generation~=generation then return original(...) end
        local detail=constantDetail or labelIndex and select(labelIndex,...)
        if type(detail)=="table" then detail=detail[1] end
        local token=M:Begin(name,detail);local values=pack(pcall(original,...));M:Finish(token)
        if not values[1] then error(values[2],0) end
        return unpack(values,2,values.n)
    end
    self.wrappers[#self.wrappers+1]={target=target,key=key,original=original,wrapper=wrapper}
    target[key]=wrapper
    return true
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
    self:Wrap(c and c.Indoor,"EnsureData","Carbonite.indoor-data-load")
    self:Wrap(c and c.Database,"Prepare","Carbonite.database-prepare")
    self:Wrap(c and c.Database,"StartRefresh","Carbonite.refresh-context")
    self:Wrap(c and c.Database,"StepRefresh","Carbonite.refresh-slice")
    local core=RoleUISync and RoleUISync.Core
    self:Wrap(core,"read","RUIS.capture-all")
    self:Wrap(core,"transaction","RUIS.transaction")
    self:Wrap(core,"bootstrap","RUIS.bootstrap")
    local wa=WeakAuras and WeakAuras.MortoizePerformance
    if wa and wa.InstallPhases then wa.InstallPhases(self) end
    if self.trace.targets then
        for _,name in ipairs({'WA.pre-add','WA.add','WA.set-region','WA.ensure-region','WA.login-resume'})do
            self.trace.targets[name]=wa and wa.inlinePhases and wa.inlinePhases[name]==true or false
        end
    end
    if self.InstallStartupPhases then self:InstallStartupPhases() end
end
-- Aggregate transport evidence only; never retain payloads, names or targets.
function M:CountTraffic(prefix,message)
    if not self.running or type(message)~="string" then return end
    local traffic=self.trace.traffic
    local bytes=#tostring(prefix or "")+#message
    prefix=tostring(prefix or ""):sub(1,32)
    local row=traffic.prefixes[prefix]
    if not row then
        if traffic.count>=31 then prefix="other";row=traffic.prefixes[prefix] end
        if not row then row={packets=0,bytes=0};traffic.prefixes[prefix]=row;traffic.count=traffic.count+1 end
    end
    row.packets=row.packets+1;row.bytes=row.bytes+bytes
    traffic.packets=traffic.packets+1;traffic.bytes=traffic.bytes+bytes
    local window=math.floor(GetTime()*4)
    if traffic.window~=window then traffic.window=window;traffic.windowPackets=0;traffic.windowBytes=0 end
    traffic.windowPackets=traffic.windowPackets+1;traffic.windowBytes=traffic.windowBytes+bytes
    traffic.maxWindowPackets=math.max(traffic.maxWindowPackets,traffic.windowPackets)
    traffic.maxWindowBytes=math.max(traffic.maxWindowBytes,traffic.windowBytes)
end
function M:InstallTrafficHooks()
    if self.trafficHooked or not hooksecurefunc then return end
    self.trafficHooked=true
    if SendAddonMessage then hooksecurefunc("SendAddonMessage",function(prefix,message)
        if M.running then M:CountTraffic(prefix,message) end
    end) end
    if NotifyInspect then hooksecurefunc("NotifyInspect",function(unit)
        if not M.running then return end
        local e=ElvUI and ElvUI[1];local i=e and e.InspectData
        local source=i and i.sending and "shared" or InspectFrame and InspectFrame.IsShown and InspectFrame:IsShown() and "manual" or "external"
        M:Mark("inspect:"..source..":"..tostring(UnitGUID and UnitGUID(unit)or"?") )
    end) end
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
    local traffic=trace.traffic
    if traffic then say(string.format("comm packets=%d bytes=%d peak/250ms=%d packets/%d bytes",traffic.packets,traffic.bytes,traffic.maxWindowPackets,traffic.maxWindowBytes))end
    for i=1,math.min(3,#(trace.worstGaps or {}))do local gap=trace.worstGaps[i]
        say(string.format("gap frame=%d elapsed=%.2fms profile=%sms",gap.frame,gap.ms,tostring(gap.profileDeltaMs)))
    end
    local state=trace.states and trace.states.stop
    if state then say("WA loginFinished="..tostring(state.wa.loginFinished).." RUIS pending="..tostring(state.ruis.pending))end
end
-- Retain one unfinished opt-in trace across a fresh Lua session. This is
-- diagnostic history, not evidence that a disconnect necessarily happened.
local function boundedKeys(value, limit)
    if type(value)~="table" then return false end
    local count=0
    for _ in pairs(value)do count=count+1;if count>limit then return false end end
    return true
end
local function retainInterruptedRun(db)
    local previous=db.lastRun
    if db.enabled~=true or type(previous)~="table" or previous.schema~=2
        or type(previous.states)~="table" or type(previous.states.start)~="table"
        or previous.states.stop~=nil or not boundedKeys(previous.events,128)
        or not boundedKeys(previous.phases,96) then return end
    db.interruptedRun=previous
end
function M:Start()
    if not self.running then retainInterruptedRun(database()) end
    if self.running then self:Stop() end
    self.generation=(self.generation or 0)+1
    self.samples={frames=0,total=0,max=0,over33=0,over50=0,over100=0,over250=0,over1000=0}
    self.started=GetTime();self.running=true
    self.trace={events={},next=1,count=0,phases={},phaseCount=0}
    self.trace.schema=2;self.trace.generation=self.generation;self.trace.samples=self.samples
    self.trace.traffic={prefixes={},count=0,packets=0,bytes=0,windowPackets=0,windowBytes=0,maxWindowPackets=0,maxWindowBytes=0}
    database().enabled=true;database().lastRun=self.trace
    if self.StartStartupTrace then self:StartStartupTrace() end
    self:InstallPhases();self:InstallTrafficHooks();self:Mark("measurement-start")
    if self.CaptureState then self:CaptureState("start") end
    if f.RegisterEvent then
        for _,event in ipairs({"PLAYER_ENTERING_WORLD","PLAYER_ALIVE","PLAYER_REGEN_DISABLED","PLAYER_REGEN_ENABLED","PLAYER_EQUIPMENT_CHANGED","UNIT_INVENTORY_CHANGED","ADDON_LOADED"})do f:RegisterEvent(event)end
    end
    f:SetScript("OnUpdate",function(_,dt)
        local s=M.samples;s.frames=s.frames+1;s.total=s.total+dt;s.max=math.max(s.max,dt)
        local ms=dt*1000
        if ms>=33 then s.over33=s.over33+1 end
        if ms>=50 then s.over50=s.over50+1 end
        if ms>=100 then s.over100=s.over100+1 end
        if ms>=250 then s.over250=s.over250+1 end
        if ms>=1000 then s.over1000=s.over1000+1 end
        if M.ObserveFrame then M:ObserveFrame(dt) elseif ms>=100 then M:Mark("frame-gap",ms) end
    end)
    f:Show();say("Measurement started. /mst stop prints the counters.")
end
function M:Stop()
    if self.running and self.CaptureState then self:CaptureState("stop") end
    if self.running then self:Mark("measurement-stop") end
    self.running=false;f:SetScript("OnUpdate",nil);f:Hide();self:Status()
    database().enabled=false
    if f.UnregisterAllEvents then f:UnregisterAllEvents() end
    for _,v in ipairs(self.wrappers or {})do if v.target[v.key]==v.wrapper then v.target[v.key]=v.original end end
    self.wrappers={}
    if self.RestoreStartupScripts then self:RestoreStartupScripts() end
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
    if event=="PLAYER_ALIVE" and M.CaptureState then
        if not M.trace.states.alive then M:CaptureState("alive") end
        M.trace.aliveCount=(M.trace.aliveCount or 0)+1
    end
    if event=="PLAYER_ENTERING_WORLD" and M.CaptureState then
        if not M.trace.states.pew then M:CaptureState("pew") end
        M.trace.pewCount=(M.trace.pewCount or 0)+1
        M:InstallPhases()
    end
end)
if f.RegisterEvent then f:RegisterEvent("ADDON_LOADED") end
