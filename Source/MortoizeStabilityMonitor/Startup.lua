-- Original WoW 3.3.5a startup observations. Never change GC, CVar or UI policy.
local M=MortoizeStabilityMonitor
local function profile()return debugprofilestop and debugprofilestop() or 0 end
local function pack(...)return {n=select('#',...),...}end
local function point(self)return {at=GetTime(),profile=profile(),frame=self.samples.frames}end
local function safeRead(fn,...)
    if type(fn)~="function" then return nil end
    local ok,a,b,c,d=pcall(fn,...)
    if ok then return a,b,c,d end
end
local datastoreNames={"DataStore_Achievements","DataStore_Auctions","DataStore_Characters",
    "DataStore_Containers","DataStore_Crafts","DataStore_Currencies","DataStore_Inventory",
    "DataStore_Mails","DataStore_Pets","DataStore_Quests","DataStore_Reputations",
    "DataStore_Skills","DataStore_Spells","DataStore_Stats","DataStore_Talents"}
local function library(major)
    if LibStub and type(LibStub.GetLibrary)=="function" then return safeRead(LibStub.GetLibrary,LibStub,major,true)end
end
local readinessPhases={waiting=true,loading=true,resuming=true,callbacks=true,ready=true}
local function waReadiness()
    local perf=WeakAuras and WeakAuras.MortoizePerformance
    if type(perf)~="table" or type(perf.StartupStatus)~="function" then return nil,"api-unavailable" end
    local raw=safeRead(perf.StartupStatus)
    if type(raw)~="table" then return nil,"read-failed" end
    local row={}
    for _,key in ipairs({"loginFinished","paused","squelch","dbmAvailable","dbmTimerReady","dbmStageReady","pendingEncounter"})do
        local value=rawget(raw,key);if type(value)=="boolean" then row[key]=value end
    end
    local phase=rawget(raw,"phase");if readinessPhases[phase] then row.phase=phase end
    for _,key in ipairs({"bridgeErrors","earlyEncounterEvents"})do
        local value=rawget(raw,key)
        if type(value)=="number" and value>=0 and value<math.huge then row[key]=value end
    end
    return row,"ok"
end
function M:CaptureWAReadiness()
    if not self.running then return end
    local r=self.trace.waReadiness
    if not r or r.complete or r.reads>=2048 then return end
    r.reads=r.reads+1
    local row,reason=waReadiness();r.reason=reason
    if not row then return end
    local p=point(self);r.last=row
    local signature=tostring(row.phase)..":"..tostring(row.loginFinished)..":"..tostring(row.paused)..":"..tostring(row.squelch)..":"..tostring(row.dbmTimerReady)..":"..tostring(row.dbmStageReady)
    if signature~=self.waReadySignature then
        self.waReadySignature=signature
        if #r.transitions<16 then r.transitions[#r.transitions+1]={at=p.at,profile=p.profile,frame=p.frame,state=row} end
    end
    if row.dbmAvailable and row.dbmTimerReady and row.dbmStageReady and not r.dbmReady then r.dbmReady=p end
    if row.loginFinished==true and row.paused==false then
        if not r.triggersReady then r.triggersReady=p end
        if row.squelch==false then r.soundReady=r.soundReady or p;r.complete=true end
    end
end
function M:StartStartupTrace()
    self.trace.firstGaps={};self.trace.worstGaps={};self.trace.states={};self.trace.targets={};self.trace.attachments={}
    self.trace.profileClockBacksteps=0
    self.trace.waReadiness={schema=1,reads=0,transitions={}}
    self.nextWAReadiness=0;self.waReadySignature=nil
    self:StartGuildConsumerTrace()
    local cpu={scriptProfile=safeRead(GetCVar,"scriptProfile"),maxFrames=8,maxAddOns=256,snapshots={}}
    cpu.enabled=tonumber(cpu.scriptProfile)==1
    cpu.reason=cpu.enabled and "ready" or "script-profiler-off"
    if cpu.enabled then
        for _,name in ipairs({"UpdateAddOnCPUUsage","GetAddOnCPUUsage","GetNumAddOns","GetAddOnInfo","IsAddOnLoaded"})do
            if type(_G[name])~="function" then cpu.enabled=false;cpu.reason="native-api-unavailable";break end
        end
    end
    self.trace.cpu=cpu
    self.framePoint=point(self);self.nextAttach=0
end
function M:CaptureFrameCPU(heartbeat)
    local cpu=self.trace.cpu
    if not cpu.enabled or #cpu.snapshots>=cpu.maxFrames then return end
    local before=point(self)
    local row={frame=before.frame,at=before.at,profileBefore=before.profile,
        heartbeatAt=heartbeat.at,heartbeatProfile=heartbeat.profile,counters={},loaded=0,omitted=0}
    cpu.snapshots[#cpu.snapshots+1]=row
    -- Read only. The user must enable the original client's profiler manually.
    if tonumber(safeRead(GetCVar,"scriptProfile"))~=1 then
        cpu.enabled=false;cpu.reason="script-profiler-disabled";row.status=cpu.reason
    else
        local ok=pcall(UpdateAddOnCPUUsage)
        local total=ok and safeRead(GetNumAddOns)
        if not ok then
            cpu.enabled=false;cpu.reason="counter-update-failed";row.status=cpu.reason
        elseif type(total)~="number" or total<0 or total~=math.floor(total) or total==math.huge then
            row.status="addon-count-unavailable"
        else
            row.totalAddOns=total;row.scanned=math.min(total,cpu.maxAddOns);row.truncated=total>cpu.maxAddOns
            row.status="ok"
            for index=1,row.scanned do
                if safeRead(IsAddOnLoaded,index) then
                    row.loaded=row.loaded+1
                    local name=safeRead(GetAddOnInfo,index)
                    local ms=safeRead(GetAddOnCPUUsage,index)
                    if type(name)=="string" and #name>0 and #name<=128 and row.counters[name]==nil
                        and type(ms)=="number" and ms>=0 and ms<math.huge then
                        row.counters[name]=ms
                    else row.omitted=row.omitted+1 end
                end
            end
        end
    end
    local after=point(self)
    row.atAfter=after.at;row.profileAfter=after.profile
    row.clockReset=after.profile<before.profile
    if not row.clockReset then row.readOverheadMS=after.profile-before.profile end
    cpu.snapshotCapReached=#cpu.snapshots==cpu.maxFrames
end
function M:CaptureState(key)
    if not self.running then return end
    local p=point(self)
    local version,build,buildDate,interface=safeRead(GetBuildInfo)
    local state={at=p.at,profile=p.profile,frame=p.frame,version=version,build=build,
        buildDate=buildDate,interface=interface,monitorVersion=self.version,
        profileClockAvailable=type(debugprofilestop)=="function",scriptProfile=safeRead(GetCVar,"scriptProfile")}
    local wa=WeakAuras;local perf=wa and wa.MortoizePerformance
    state.wa={available=type(wa)=="table",loginFinished=safeRead(wa and wa.IsLoginFinished)}
    state.wa.startup=waReadiness()
    if perf and perf.QueueStatus then
        local u,n,b=safeRead(perf.QueueStatus)
        state.wa.urgent=u;state.wa.normal=n;state.wa.background=b
    end
    local c=RoleUISync and RoleUISync.Core
    state.ruis={available=type(c)=="table"}
    if c then
        state.ruis.pending=c.pending and tostring(c.pending):sub(1,64)
        state.ruis.wait=tonumber(c.wait);state.ruis.busy=c.busy==true;state.ruis.initialized=c.initialized==true
    end
    local a=DataStore_Achievements and DataStore_Achievements.MortoizePerformance
    state.achievements={available=type(a)=="table"}
    if a then
        state.achievements.batches=tonumber(a.batches);state.achievements.maxMS=tonumber(a.maxMS)
        state.achievements.running=a.running==true
    end
    local event,eventMinor=library("AceEvent-3.0")
    local timer,timerMinor=library("AceTimer-3.0")
    state.dispatch={eventMinor=eventMinor,timerMinor=timerMinor,aliveRegisteredOwners={}}
    local events=event and event.events and event.events.events
    local alive=type(events)=="table" and rawget(events,"PLAYER_ALIVE")
    if type(alive)=="table" then
        for _,name in ipairs(datastoreNames)do
            local owner=_G[name]
            if owner and rawget(alive,owner)~=nil then state.dispatch.aliveRegisteredOwners[name]=true end
        end
    end
    if timer and type(timer.activeTimers)=="table" then
        local count=0
        for _ in pairs(timer.activeTimers)do count=count+1;if count>=512 then break end end
        state.dispatch.timerCount=count;state.dispatch.timerCountCapped=count==512
    end
    self.trace.states[key]=state
    return state
end
function M:ObserveFrame(dt)
    local now=point(self);local previous=self.framePoint;self.framePoint=now
    local delta=previous and now.profile-previous.profile or 0
    local reset=delta<0
    if reset then
        self.trace.profileClockBacksteps=self.trace.profileClockBacksteps+1
        self:Mark("profile-clock-backstep",0,"frame",now)
    else
        local s=self.samples
        s.profileTotal=(s.profileTotal or 0)+delta;s.profileMax=math.max(s.profileMax or 0,delta)
    end
    if dt*1000>=100 or not reset and delta>=100 then
        local event=self:Mark("frame-gap",dt*1000,nil,now)
        event.profileDeltaMs=not reset and delta or nil;event.profileReset=reset
        event.previousAt=previous and previous.at;event.previousProfile=previous and previous.profile
        event.timeDeltaMs=previous and (now.at-previous.at)*1000
        event.score=math.max(dt*1000,not reset and delta or 0)
        local first=self.trace.firstGaps
        if #first<8 then first[#first+1]=event end
        local worst=self.trace.worstGaps;local slot=#worst+1
        for i,row in ipairs(worst)do if event.score>row.score then slot=i;break end end
        if slot<=8 then table.insert(worst,slot,event);if #worst>8 then table.remove(worst)end end
    end
    -- Late-loaded addon frames may not exist at ADDON_LOADED dispatch time.
    -- One bounded lookup pass per second; never traverse WorldFrame children.
    if now.at>=self.nextAttach then self.nextAttach=now.at+1;self:InstallStartupPhases() end
    if now.at>=self.nextWAReadiness then
        self.nextWAReadiness=now.at+.05;self:CaptureWAReadiness()
        local readiness=self.trace.waReadiness
        if readiness.reads>=2048 and not readiness.complete then readiness.capped=true end
    end
    self:CaptureFrameCPU(now)
end
function M:WrapScript(frame,script,name,labelIndex)
    if not frame or type(frame.GetScript)~="function" or type(frame.SetScript)~="function" then return false end
    if frame.IsProtected and frame:IsProtected() then return false end
    self.scriptWrappers=self.scriptWrappers or {}
    for _,row in ipairs(self.scriptWrappers)do
        if row.frame==frame and row.script==script then return frame:GetScript(script)==row.wrapper end
    end
    if #self.scriptWrappers>=8 then return false end
    local original=frame:GetScript(script)
    if type(original)~="function" then return false end
    local generation=self.generation
    local wrapper=function(...)
        if not M.running or M.generation~=generation then return original(...) end
        local detail=labelIndex and select(labelIndex,...)
        local token=M:Begin(name,detail);local values=pack(pcall(original,...));M:Finish(token)
        if not values[1] then error(values[2],0)end
        return unpack(values,2,values.n)
    end
    self.scriptWrappers[#self.scriptWrappers+1]={frame=frame,script=script,original=original,wrapper=wrapper}
    frame:SetScript(script,wrapper)
    return true
end
function M:RestoreStartupScripts()
    for _,row in ipairs(self.scriptWrappers or {})do
        if row.frame:GetScript(row.script)==row.wrapper then row.frame:SetScript(row.script,row.original)end
    end
    self.scriptWrappers={};self.framePoint=nil
    self:RestoreGuildConsumerScripts()
end
function M:InstallStartupPhases()
    if not self.running then return end
    self:InstallGuildConsumerScripts()
    local targets=self.trace.targets
    local function attached(name,ok)
        targets[name]=ok
        if ok and not self.trace.attachments[name] then self.trace.attachments[name]=point(self) end
    end
    local function wrap(target,key,name,label)
        attached(name,self:Wrap(target,key,name,label))
    end
    local e=ElvUI and ElvUI[1]
    local event=library("AceEvent-3.0")
    local timer=library("AceTimer-3.0")
    attached("AceEvent.dispatch",self:WrapScript(event and event.frame,"OnEvent","AceEvent.dispatch",2))
    attached("AceTimer.dispatch",self:WrapScript(timer and timer.frame,"OnUpdate","AceTimer.dispatch"))
    local raidhelper=MortoizesRaidHelper
    attached("MRH.event",self:WrapScript(raidhelper and raidhelper.driver,"OnEvent","MRH.event",2))
    wrap(raidhelper,"RefreshRoster","MRH.roster")
    wrap(raidhelper,"SHA256","MRH.hash")
    wrap(raidhelper,"TransportTick","MRH.transport")
    for _,name in ipairs(datastoreNames)do
        attached("DataStore.alive."..name,self:Wrap(_G[name],"PLAYER_ALIVE","DataStore.player-alive",nil,name))
    end
    wrap(e,"Initialize","ElvUI.initialize")
    wrap(e,"CallLoadedModule","ElvUI.module",2)
    wrap(e,"UpdateAll","ElvUI.update-all")
    local grm=GRM335
    wrap(grm and grm.Roster,"Scan","GRM.guild-scan")
    -- Optional measured calls only; never retain note/event arguments.
    -- Inclusive child spans overlap with Scan and with one another.
    wrap(grm and grm.Util,"Adler32","GRM.hash")
    wrap(grm and grm.Permissions,"Refresh","GRM.permissions")
    wrap(grm and grm.Store,"EndBatch","GRM.store-batch")
    wrap(grm,"Emit","GRM.emit")
    wrap(grm and grm.Personal,"Refresh","GRM.personal-refresh")
    -- These workers resume yielding jobs. Measure only the outer callback;
    -- wrapping Build/RebuildReferences would prevent Lua 5.1 coroutine yields.
    attached("GRM.personal-index",self:WrapScript(grm and grm.PersonalIndex and grm.PersonalIndex.frame,"OnUpdate","GRM.personal-index"))
    attached("GRM.personal-references",self:WrapScript(grm and grm.PersonalIntegrations and grm.PersonalIntegrations.frame,"OnUpdate","GRM.personal-references"))
    local nx=MortoizeCarboniteRevisited and MortoizeCarboniteRevisited.Nx
    -- The maintained engine exposes Nx globally; the addon owns its activation.
    if not nx and MortoizeCarboniteRevisited and not MortoizeCarboniteRevisited.blocked then nx=_G.Nx end
    -- XML resolves Nx:NXOnEvent dynamically; its Eve table owns cached handlers.
    -- Wrap these registry slots, not the already-cached Nx.Com.OF_ method.
    wrap(nx and nx.Eve,"GUILD_ROSTER_UPDATE","Carbonite.guild-roster")
    wrap(nx and nx.Eve,"FRIENDLIST_UPDATE","Carbonite.friend-list")
    wrap(nx,"NXOnUpdate","Carbonite.engine-update")
    wrap(nx and nx.Tim,"OnU","Carbonite.timers")
    wrap(nx and nx.Map,"MOU","Carbonite.map-overlay")
    wrap(nx and nx.Que,"OnU","Carbonite.quest-update")
    local maps=nx and nx.Map and nx.Map.Map1
    for i=1,8 do
        local map=maps and maps[i]
        local name="Carbonite.map-frame."..i
        attached(name,self:WrapScript(map and map.Frm,"OnUpdate",name))
    end
    local core=RoleUISync and RoleUISync.Core
    wrap(core,"transition","RUIS.transition")
    wrap(core,"resolve","RUIS.resolve")
end

-- Source metadata only: original WoW has string.dump but no debug.getinfo.
-- Never execute dumped bytecode or retain it, unit tokens or event payloads.
local consumerOwners={ElvUI=true,WeakAuras=true,Cell=true,Skada=true,ElvUI_ProjectZidras=true,
    RoleUISync=true,DeathRollMate=true,ElvUI_GRM=true,ElvUI_GuildDKP=true,
    ElvUI_GearLens=true,ElvUI_InspectData=true,ElvUI_PlayerAlias=true,ElvUI_CarboniteRevisited=true}
local function consumerSource(fn)
    if type(string.dump)~="function" then return end
    local ok,bytes=pcall(string.dump,fn)
    if not ok or type(bytes)~="string" or #bytes<17 or #bytes>524288
        or bytes:sub(1,6)~="\27Lua\81\0" then return end
    local endian,size=bytes:byte(7),bytes:byte(9)
    if (endian~=0 and endian~=1)or(size~=4 and size~=8)then return end
    local length=0
    for i=1,size do
        local b=bytes:byte(endian==1 and 13+size-i or 12+i)
        if not b then return end
        length=length*256+b;if length>256 then return end
    end
    local start=13+size
    if length<2 or start+length-1>#bytes or bytes:byte(start+length-1)~=0 then return end
    local source=bytes:sub(start,start+length-2):gsub("\\","/")
    local owner,path=source:match("^@?Interface/AddOns/([^/]+)/(.+)$")
    if not owner or owner=="MortoizeStabilityMonitor" then return end
    if not consumerOwners[owner]and not owner:match("^Mortoizes?_")
        and not owner:match("^DataStore")and not owner:match("^DBM%-")and not owner:match("^RSA")then return end
    return (owner.."/"..path):sub(1,192),owner
end
function M:StartGuildConsumerTrace()
    self.consumerWrappers={};self.consumerSeen={};self.consumerNextAttach=0
    self.trace.guildConsumers={schema=1,revision="2026.12.08.1",maxFrames=8,maxConsumers=32,
        maxCandidatesPerEvent=64,maxDiscoveryPasses=8,maxPreWorldPasses=4,discoveryPasses=0,count=0,consumers={},
        reason="not-attached",profileClockAvailable=type(debugprofilestop)=="function"}
end
function M:RestoreGuildConsumerScripts()
    for _,row in ipairs(self.consumerWrappers or {})do
        local safe,protected=true,false
        if type(row.frame.IsProtected)=="function"then safe,protected=pcall(row.frame.IsProtected,row.frame)end
        if safe and not protected then
            local ok,current=pcall(row.frame.GetScript,row.frame,"OnEvent")
            if ok and current==row.wrapper then pcall(row.frame.SetScript,row.frame,"OnEvent",row.original)end
        end
    end
    self.consumerWrappers={};self.consumerSeen={}
end
function M:InstallGuildConsumerScripts()
    local capture=self.trace;local g=capture and capture.guildConsumers
    if not self.running or not g or self.samples.frames>=g.maxFrames or g.discoveryPasses>=g.maxDiscoveryPasses then return end
    -- Reserve discovery for handlers created by PLAYER_LOGIN/ElvUI initialization.
    if not capture.states.pew and g.discoveryPasses>=g.maxPreWorldPasses then return end
    if type(GetFramesRegisteredForEvent)~="function" then g.reason="native-api-unavailable";return end
    local now=GetTime();if now<self.consumerNextAttach then return end
    self.consumerNextAttach=now+.1;g.discoveryPasses=g.discoveryPasses+1;g.reason="ready"
    local generation=self.generation
    for _,event in ipairs({"GUILD_ROSTER_UPDATE","PLAYER_GUILD_UPDATE"})do
        local found=pack(pcall(GetFramesRegisteredForEvent,event))
        if not found[1]then g.discoveryErrors=(g.discoveryErrors or 0)+1
        else
            if found.n-1>g.maxCandidatesPerEvent then g.discoveryTruncated=true end
            for index=2,math.min(found.n,g.maxCandidatesPerEvent+1)do
                local frame=found[index]
                if frame and not self.consumerSeen[frame]and g.count<g.maxConsumers
                    and type(frame.GetScript)=="function"and type(frame.SetScript)=="function"then
                    local safe,protected=true,false
                    if type(frame.IsProtected)=="function"then safe,protected=pcall(frame.IsProtected,frame)end
                    if safe and not protected then
                        local read,original=pcall(frame.GetScript,frame,"OnEvent")
                        local source,owner
                        if read and type(original)=="function"then source,owner=consumerSource(original)end
                        if source then
                            local row={id=g.count+1,source=source,sourceOwner=owner,
                                libraryCallback=source:find("/AceEvent%-3.0/")~=nil,events={},attachedFrame=self.samples.frames}
                            local wrapper=function(...)
                                local event=select(2,...);local startFrame=M.samples and M.samples.frames or 8
                                if not M.running or M.generation~=generation or M.trace~=capture or startFrame>=g.maxFrames
                                    or(event~="GUILD_ROSTER_UPDATE"and event~="PLAYER_GUILD_UPDATE")then return original(...)end
                                local unit=select(3,...);local kind=unit==nil and "missing"or unit=="player"and "player"or "other"
                                local start=profile();local values=pack(pcall(original,...));local finish=profile()
                                if M.running and M.generation==generation and M.trace==capture then
                                    local p=row.events[event]
                                    if not p then p={calls=0,total=0,max=0,errors=0,invalidClock=0,
                                        units={player=0,other=0,missing=0},frames={}};row.events[event]=p end
                                    p.calls=p.calls+1;p.units[kind]=p.units[kind]+1
                                    if not values[1]then p.errors=p.errors+1 end
                                    local b=p.frames[startFrame+1]
                                    if not b then b={frame=startFrame,calls=0,total=0};p.frames[startFrame+1]=b end
                                    b.calls=b.calls+1
                                    local elapsed=finish-start
                                    if elapsed<0 then p.invalidClock=p.invalidClock+1
                                    else p.total=p.total+elapsed;p.max=math.max(p.max,elapsed);b.total=b.total+elapsed end
                                end
                                if not values[1]then error(values[2],0)end
                                return unpack(values,2,values.n)
                            end
                            local ok=pcall(frame.SetScript,frame,"OnEvent",wrapper)
                            if ok then
                                g.count=g.count+1;g.consumers[g.count]=row;self.consumerSeen[frame]=true
                                self.consumerWrappers[#self.consumerWrappers+1]={frame=frame,original=original,wrapper=wrapper}
                            else g.attachErrors=(g.attachErrors or 0)+1 end
                        end
                    end
                end
            end
        end
    end
end
