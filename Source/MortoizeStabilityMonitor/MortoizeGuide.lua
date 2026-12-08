-- Generated help index. Body strings are in the optional documentation addon.
local L=_G["MortoizeStabilityMonitor_DocumentationLocale"]
L.guide={order={"installation","start","frames","trace","libraries","data","localization"},locales={}}
L.guideDataAddon="MortoizeStabilityMonitor_Documentation"
L.guideState="not-ready"
function L:EnsureGuide()
 if self.guideDataReady then self.guideState="ready";return true end
 if self.guideState=="loading"or self.guideState=="error"then return false end
 if InCombatLockdown and InCombatLockdown()then return false end
 self.guideState="loading"
 local ok,reason
 if LoadAddOn then
  local success,value,err=pcall(LoadAddOn,self.guideDataAddon)
  ok=success and value;reason=success and err or value
 end
 if ok and self.guideDataReady then self.guideState="ready";self.guideError=nil;return true end
 self.guideState="error";self.guideError=tostring(reason or"MISSING");return false
end
local function page(code,id,title)
 return setmetatable({title=title},{__index=function(t,key)
  if key~="text"then return end
  if not L:EnsureGuide()then
   return (L.TextID and L:TextID("HELP")or"Help")..": "..L.guideDataAddon.." ("..tostring(L.guideError or"combat")..")"
  end
  local selected=L.guideBodies[code]or{}
  local value=selected[id]or(L.guideBodies.enUS or{})[id]or""
  rawset(t,"text",value);return value
 end})
end
L.guide.locales["enUS"]={
 ["installation"]=page("enUS","installation","Installation and updates"),
 ["start"]=page("enUS","start","Starting and stopping"),
 ["frames"]=page("enUS","frames","Frame counters"),
 ["trace"]=page("enUS","trace","Phase trace"),
 ["libraries"]=page("enUS","libraries","Library diagnostics"),
 ["data"]=page("enUS","data","Stored data and privacy"),
 ["localization"]=page("enUS","localization","Languages and the EC guide"),
}
L.guide.locales["huHU"]={
 ["installation"]=page("huHU","installation","Telepítés és frissítés"),
 ["start"]=page("huHU","start","Indítás és leállítás"),
 ["frames"]=page("huHU","frames","Frame-számlálók"),
 ["trace"]=page("huHU","trace","Fázisnapló"),
 ["libraries"]=page("huHU","libraries","Library diagnosztika"),
 ["data"]=page("huHU","data","Mentett adatok és adatvédelem"),
 ["localization"]=page("huHU","localization","Nyelvek és az EC súgó"),
}
L.guide.locales["deDE"]={
 ["installation"]=page("deDE","installation","Installation und Aktualisierungen"),
 ["start"]=page("deDE","start","Anfahren und Stoppen"),
 ["frames"]=page("deDE","frames","Rahmenzähler"),
 ["trace"]=page("deDE","trace","Phasenspur"),
 ["libraries"]=page("deDE","libraries","Bibliothek Diagnose"),
 ["data"]=page("deDE","data","Gespeicherte Daten und Privatsphäre"),
 ["localization"]=page("deDE","localization","Sprachen und der EG-Leitfaden"),
}
L.guide.locales["frFR"]={
 ["installation"]=page("frFR","installation","Installation et mises à jour"),
 ["start"]=page("frFR","start","Démarrage et arrêt"),
 ["frames"]=page("frFR","frames","Compteurs de cadres"),
 ["trace"]=page("frFR","trace","Trace de phase"),
 ["libraries"]=page("frFR","libraries","Diagnostics Bibliothèque"),
 ["data"]=page("frFR","data","Données stockées et confidentialité"),
 ["localization"]=page("frFR","localization","Les langues et le guide de la CE"),
}
L.guide.locales["esES"]={
 ["installation"]=page("esES","installation","Instalación y actualizaciones"),
 ["start"]=page("esES","start","Comenzando y parando"),
 ["frames"]=page("esES","frames","Contrapesos de marco"),
 ["trace"]=page("esES","trace","Rastreo de fase"),
 ["libraries"]=page("esES","libraries","Diagnóstico Biblioteca"),
 ["data"]=page("esES","data","Datos almacenados y privacidad"),
 ["localization"]=page("esES","localization","Idiomas y guía de la CE"),
}
L.guide.locales["esMX"]={
 ["installation"]=page("esMX","installation","Instalación y actualizaciones"),
 ["start"]=page("esMX","start","Comenzando y parando"),
 ["frames"]=page("esMX","frames","Contrapesos de marco"),
 ["trace"]=page("esMX","trace","Rastreo de fase"),
 ["libraries"]=page("esMX","libraries","Diagnóstico Biblioteca"),
 ["data"]=page("esMX","data","Datos almacenados y privacidad"),
 ["localization"]=page("esMX","localization","Idiomas y guía de la CE"),
}
L.guide.locales["ruRU"]={
 ["installation"]=page("ruRU","installation","Установка и обновления"),
 ["start"]=page("ruRU","start","Начинать и останавливаться"),
 ["frames"]=page("ruRU","frames","Каркасные счетчики"),
 ["trace"]=page("ruRU","trace","Отслеживание фазы"),
 ["libraries"]=page("ruRU","libraries","Диагностика Библиотека"),
 ["data"]=page("ruRU","data","Хранимые данные и конфиденциальность"),
 ["localization"]=page("ruRU","localization","Языки и руководство ЕС"),
}
L.guide.locales["koKR"]={
 ["installation"]=page("koKR","installation","설치 및 업데이트"),
 ["start"]=page("koKR","start","시작 및 중지"),
 ["frames"]=page("koKR","frames","프레임 카운터"),
 ["trace"]=page("koKR","trace","단계 추적"),
 ["libraries"]=page("koKR","libraries","도서관 진단"),
 ["data"]=page("koKR","data","저장된 자료 및 개인 정보 보호"),
 ["localization"]=page("koKR","localization","언어 및 EC 가이드"),
}
L.guide.locales["zhCN"]={
 ["installation"]=page("zhCN","installation","安装和更新"),
 ["start"]=page("zhCN","start","开始和停止"),
 ["frames"]=page("zhCN","frames","框架计数器"),
 ["trace"]=page("zhCN","trace","相位跟踪"),
 ["libraries"]=page("zhCN","libraries","图书馆 诊断"),
 ["data"]=page("zhCN","data","存储的数据和隐私"),
 ["localization"]=page("zhCN","localization","语文和欧共体指南"),
}
L.guide.locales["zhTW"]={
 ["installation"]=page("zhTW","installation","安裝和更新"),
 ["start"]=page("zhTW","start","開始和停止"),
 ["frames"]=page("zhTW","frames","框架計數器"),
 ["trace"]=page("zhTW","trace","相位跟蹤"),
 ["libraries"]=page("zhTW","libraries","圖書館 診斷"),
 ["data"]=page("zhTW","data","儲存的資料和隱私"),
 ["localization"]=page("zhTW","localization","語文和歐共體指南"),
}
