--[[
    PukeyBridge for PUKEY GODDESS SHOT TRICK
    Writes live battle state to a JSON file for the external overlay.
    F7 = deep dump (debug), F8 = card/drink database dump (debug)
]]

-- ---------------------------------------------------------------- utilities
local TMP = nil
if os and os.getenv then
    TMP = os.getenv("TEMP") or os.getenv("TMP")
end
if not TMP or TMP == "" then
    TMP = [[C:\Windows\Temp]]
end
local OUT_STATE = TMP .. [[\pukey_overlay_state.json]]
local OUT_DUMP = TMP .. [[\pukey_full_dump.txt]]
local OUT_DB = TMP .. [[\pukey_card_db.txt]]
local OUT_EVENT = TMP .. [[\pukey_events.log]]

local function safe(f, default)
    local ok, v = pcall(f)
    if ok then return v end
    return default
end

local function str_of(v)
    if v == nil then return nil end
    local ok, s = pcall(function() return v:ToString() end)
    if ok and type(s) == "string" then return s end
    if ok and s ~= nil then return tostring(s) end
    local ok2, s2 = pcall(function() return tostring(v) end)
    if ok2 then return s2 end
    return nil
end

local function jesc(s)
    if s == nil then return "null" end
    s = tostring(s)
    s = s:gsub("\\", "\\\\"):gsub('"', '\\"'):gsub("\r", " "):gsub("\n", "\\n"):gsub("\t", " ")
    return '"' .. s .. '"'
end

local function jstr_array(list)
    local out = {}
    for _, v in ipairs(list or {}) do
        table.insert(out, jesc(v))
    end
    return "[" .. table.concat(out, ",") .. "]"
end

local function jint_array(list)
    local out = {}
    for _, v in ipairs(list or {}) do
        table.insert(out, tostring(math.floor(v)))
    end
    return "[" .. table.concat(out, ",") .. "]"
end

local function jnum(v, digits)
    if v == nil then return "null" end
    local t = type(v)
    if t ~= "number" then return "null" end
    if digits then return string.format("%." .. digits .. "f", v) end
    if v == math.floor(v) and math.abs(v) < 1e15 then return string.format("%d", v) end
    return string.format("%.4f", v)
end

local function jbool(v)
    if v == true then return "true" end
    return "false"
end

local function get(o, name)
    if o == nil then return nil end
    return safe(function() return o[name] end)
end

local function arr_num(a)
    if a == nil then return 0 end
    return safe(function() return a:GetArrayNum() end, 0) or 0
end

local function valid(o)
    if o == nil then return false end
    return safe(function() return o:IsValid() end, false) == true
end

local function ftext(o, name)
    local v = get(o, name)
    if v == nil then return nil end
    return str_of(v)
end

local function fullname(o)
    if o == nil then return nil end
    return safe(function() return o:GetFullName() end)
end

local function className(o)
    if o == nil then return nil end
    local c = safe(function() return o:GetClass() end)
    if c == nil then return nil end
    local n = safe(function() return c:GetFName():ToString() end)
    return n
end

-- ---------------------------------------------------------------- collectors
local function collect_status(drinker)
    local r = {}
    local st = get(drinker, "DrinkerStatus")
    if st == nil then return r end
    r.alc = get(st, "AlcoholCurrent")
    r.prev = get(st, "AlcoholPrevious")
    r.max = get(st, "AlcoholMax")
    r.pct = get(st, "AlcoholCurrentPercent")
    r.tp = get(st, "TotalTP")
    r.lvl = get(st, "Level")
    r.thr = get(st, "LevelUpThreshold")
    r.cons = get(st, "TotalAlcoholConsumed")
    r.state = get(st, "AlcoholState")
    r.bust = get(st, "bBusted")
    r.last = get(st, "LastDrinkAlcoholPower")
    return r
end

local function collect_bottles(sub)
    local list = {}
    local arr = get(sub, "DrinkDeck")
    local n = arr_num(arr)
    for i = 1, n do
        local d = safe(function() return arr[i] end)
        if valid(d) then
            table.insert(list, {
                i = i - 1,
                id = get(d, "DrinkID"),
                a = get(d, "Alcohol"),
                fa = get(d, "FinalAlcohol"),
                ra = get(d, "ResultAlcohol"),
                tp = get(d, "TP"),
                sp = get(d, "bIsSpecial"),
                en = get(d, "bIsEnabled"),
                name = ftext(d, "DrinkName"),
                desc = ftext(d, "Description"),
                full = fullname(d),
            })
        end
    end
    return list
end

local function collect_glasses(sub)
    local list = {}
    local h = get(sub, "GlassPlacementHandler")
    if h == nil then return list end
    local arr = get(h, "GlassesOnBoard")
    local n = arr_num(arr)
    for i = 1, n do
        local g = safe(function() return arr[i] end)
        if valid(g) then
            local d = get(g, "DrinkData")
            local e = {}
            e.i = i - 1
            e.a = d and get(d, "Alcohol")
            e.a_base = e.a
            e.fa = d and get(d, "FinalAlcohol")
            e.ra = d and get(d, "ResultAlcohol")
            -- 恶魔的祝福等卡牌把 EffectToDrink.Multiplier 设为 2；当前有效度数 = Alcohol × 该倍数
            local eff = safe(function() return g.EffectToDrink end)
            if eff == nil then eff = get(g, "EffectToDrink") end
            local em = nil
            if eff ~= nil then
                em = safe(function() return eff.Multiplier end)
                if em == nil then em = get(eff, "Multiplier") end
            end
            e.em = em
            e.tp = d and get(d, "TP")
            e.sp = d and get(d, "bIsSpecial")
            e.name = d and ftext(d, "DrinkName")
            e.label = ftext(g, "GlassLabel")
            e.open = get(g, "bIsOpenedToPlayer")
            e.knowp = get(g, "bIsKnownToPlayer")
            e.knowb = get(g, "bIsKnownToBartender")
            e.sel = get(g, "bSelectableByScript")
            e.selby = fullname(get(g, "SelectedBy"))
            e.placedby = fullname(get(g, "PlacedBy"))
            e.focus = get(g, "IsFocused") or get(g, "bIsFocusing")
            local loc = safe(function() return g:K2_GetActorLocation() end)
            if loc ~= nil then
                e.x = safe(function() return loc.X end)
                e.y = safe(function() return loc.Y end)
                e.z = safe(function() return loc.Z end)
            end
            table.insert(list, e)
        end
    end
    return list
end

-- 游戏自己计算「有效出牌门槛」：处理卡牌等级、上限偏移、百分比和当前规则限制。
-- 直接读 RequiredAlcohol 会得到 Pukey Kiss 的基础值 0，而不是画面上的 22。
local TRICK_REQ_LIB_PATH = "/Script/Bacchus.Default__BCS_SkillDataFunctionLibrary"
local trick_req_lib = nil

local function get_trick_req_lib()
    if trick_req_lib ~= nil and valid(trick_req_lib) then
        return trick_req_lib
    end
    trick_req_lib = nil
    local lib = safe(function()
        if StaticFindObject ~= nil then
            return StaticFindObject(TRICK_REQ_LIB_PATH)
        end
        return nil
    end)
    if lib ~= nil and valid(lib) then
        trick_req_lib = lib
        return lib
    end
    return nil
end

local function effective_trick_req(sub, prog, it)
    local lib = get_trick_req_lib()
    if lib == nil then return nil end
    local v = safe(function() return lib:GetEffectiveTrickRequiredAlcohol(sub, it) end)
    if v ~= nil then return v end
    -- 世界上下文不可用时换玩家角色/进度子系统再试，最后回退原始 RequiredAlcohol
    local player = get(sub, "Player")
    if player ~= nil and valid(player) then
        v = safe(function() return lib:GetEffectiveTrickRequiredAlcohol(player, it) end)
        if v ~= nil then return v end
    end
    if prog ~= nil and valid(prog) then
        v = safe(function() return lib:GetEffectiveTrickRequiredAlcohol(prog, it) end)
        if v ~= nil then return v end
    end
    return nil
end

local function collect_cards(prog, sub)
    local list = {}
    if prog == nil then return list end
    local arr = get(prog, "CurrentSkillItems")
    local n = arr_num(arr)
    for i = 1, n do
        local it = safe(function() return arr[i] end)
        if valid(it) then
            local raw_req = get(it, "RequiredAlcohol")
            local raw_pct = get(it, "bRequiredAlcoholIsPercentage")
            local eff_req = effective_trick_req(sub, prog, it)
            local use_eff = eff_req ~= nil
            table.insert(list, {
                i = i - 1,
                id = get(it, "SkillItemID"),
                name = ftext(it, "ItemName"),
                req = use_eff and eff_req or raw_req,
                reqpct = use_eff and false or raw_pct,
                req_eff = eff_req,
                req_raw = raw_req,
                req_raw_pct = raw_pct,
                face = get(it, "bIsFaceDown"),
                sealed = get(it, "bIsSealed"),
                cansel = get(it, "bCanSelect"),
                auto = get(it, "bAutoRemove"),
                remain = get(it, "AutoRemoveRemainTurn"),
                special = get(it, "bIsSpecial"),
                unopened = get(it, "bRequiresUnopenedGlass"),
                full = fullname(it),
            })
        end
    end
    return list
end

local function collect_list(scalars, obj)
    local r = {}
    for _, f in ipairs(scalars) do
        r[f] = get(obj, f)
    end
    return r
end

local function collect_famskills(sub)
    local list = {}
    local arr = get(sub, "CurrentFamSkills")
    local n = arr_num(arr)
    for i = 1, n do
        local it = safe(function() return arr[i] end)
        if valid(it) then
            table.insert(list, {
                i = i - 1,
                name = ftext(it, "ItemName") or ftext(it, "SkillName"),
                id = get(it, "SkillItemID") or get(it, "FamSkillItemID"),
                full = fullname(it),
            })
        end
    end
    return list
end

local function collect_rule(rule)
    local r = {}
    local scalars = {
        "InitialCoins", "MaxCoins", "HandDiscardCoinPerCard", "OverkillAlcoholMargin",
        "OverkillCoinPerAlcohol", "InitialAlcoholMax", "MaxAlcoholMax",
        "InitialCurrentSkillItemCount", "SpecialDrinkRatePerKind", "FamRuleGaugeMax",
        "MaxPlayerLevelOverride", "TripDeathChance", "SelfDestructUseCount",
    }
    for _, f in ipairs(scalars) do
        r[f] = get(rule, f)
    end
    return r
end

local function collect_int_array(arr)
    local out = {}
    local n = arr_num(arr)
    for i = 1, n do
        local v = safe(function() return arr[i] end)
        if type(v) == "number" then table.insert(out, math.floor(v)) end
    end
    return out
end

local function collect_name_array(arr)
    local out = {}
    local n = arr_num(arr)
    for i = 1, n do
        local v = safe(function() return arr[i] end)
        if v ~= nil then
            local t = str_of(v)
            if t ~= nil then table.insert(out, t) end
        end
    end
    return out
end

-- ---------------------------------------------------------------- json state
-- 读取游戏当前语言（en-US / zh-Hans / ja-JP ...），浮窗据此选择本地化文件
local function game_language()
    local arr = safe(function() return FindAllOf("KismetInternationalizationLibrary") end)
    if arr then
        for _, o in ipairs(arr) do
            if valid(o) then
                local lang = safe(function() return o:GetCurrentLanguage() end)
                if type(lang) == "string" and lang ~= "" then
                    return lang
                end
            end
        end
    end
    return nil
end

local function build_state()
    local s = {}
    s.ok = false
    s.t = os.time()
    local subs = safe(function() return FindAllOf("BCS_MainGameSubsystem") end)
    if not (subs and subs[1]) then
        return s    end
    local sub = subs[1]
    if not valid(sub) then return s end
    s.ok = true
    s.game_lang = game_language()
    s.turn = get(sub, "CurrentTurn")
    s.phase = get(sub, "CurrentPhase")
    s.coinflip = get(sub, "bWonCoinFlip")
    s.gauge = get(sub, "FamRuleGauge")
    s.reverse = get(sub, "bIsReverseGlassSelect")
    s.event = get(sub, "bIsEventScene")
    s.cheer1 = get(sub, "bIsFinished1stCheer")
    -- 对局阶段（含发牌/动画过渡）；酒吧探索/剧情过场时为 false
    s.in_game = get(sub, "bIsGamePhase")

    local p = get(sub, "Player")
    local b = get(sub, "Bartender")
    s.p = collect_status(p)
    s.fam = collect_status(b)
    s.bottles = collect_bottles(sub)
    s.glasses = collect_glasses(sub)
    s.famskills = collect_famskills(sub)
    -- 弃牌阶段先探测：此时 LastSuggestedFamSkill 是游戏预掷的下一条规则，
    -- 真正进入「更改规则」界面时会重新随机，不能提前当作候选规则显示。
    local hws = safe(function() return FindAllOf("BCS_HandCardsWidget") end)
    local discarding = false
    if hws then
        for _, w in ipairs(hws) do
            if valid(w) and get(w, "bDiscardMode") then
                discarding = true
                s.discard_mode = true
                break
            end
        end
    end
    local pending = get(sub, "PendingNextFamSkill") or get(sub, "LastSuggestedFamSkill")
    if valid(pending) and not discarding then
        local pid = get(pending, "SkillItemID")
        local pname = ftext(pending, "ItemName")
        if pname ~= nil and pname ~= "" then
            s.pending_rule = {id = pid, name = pname}
        end
    end
    if s.pending_rule ~= nil then
        s.stage = "rule"
    elseif #s.glasses > 0 then
        s.stage = "glass"
    elseif #s.bottles > 0 then
        s.stage = "bottle"
    else
        s.stage = "other"
    end

    local progs = safe(function() return FindAllOf("BCS_PlayerProgressSubsystem") end)
    if progs and progs[1] then
        local prog = progs[1]
        s.coins = get(prog, "CurrentCoins")
        local raw_round = get(prog, "CurrentRound")
        local win_count = get(prog, "CurrentLevelWinCount")
        s.round = raw_round
        s.round_raw = raw_round
        s.cleared_round = get(prog, "ClearedRound")
        s.level_win_count = win_count
        s.round_number = safe(function() return sub:GetCurrentRoundNumber() end)
        -- 挑战模式「花 400/800 金币跳 5/10 轮」会推进层级胜场，但 CurrentRound 可能不跟着变；
        -- 游戏画面（ESC 右上角/HUD）的「轮」= 当前层级胜场 + 1，跳轮后仍与画面一致。
        s.display_round = (win_count ~= nil and win_count + 1) or s.round_number or raw_round
        s.level = get(prog, "CurrentGameLevel")
        s.lp = get(prog, "CurrentLP")
        s.maxlp = get(prog, "CurrentMaxLP")
        s.handlimit = get(prog, "BaseHandLimit")
        s.hand_limit = safe(function() return prog:GetHandLimit() end)
        if s.hand_limit == nil then s.hand_limit = s.handlimit end
        s.cards = collect_cards(prog, sub)
        local sd = get(prog, "NormalSaveData") or get(prog, "SaveData")
        if valid(sd) then
            s.achieved_endings = collect_int_array(get(sd, "AchievedEndingIDs"))
            s.owned_keys = collect_name_array(get(sd, "OwnedKeyItemIDs"))
            s.seen_paintings = collect_name_array(get(sd, "SeenPaintingIDs"))
            s.fam_in_room = get(sd, "bFamInRoom")
            s.one_night_count = get(sd, "OneNightCount")
        end
    end

    -- 弃牌（手牌超上限）状态
    local sels = safe(function() return FindAllOf("BCS_HandDiscardSelection") end)
    if sels then
        for _, sel in ipairs(sels) do
            if valid(sel) then
                local req = safe(function() return sel:GetRequiredCount() end)
                local got = safe(function() return sel:GetSelectedCount() end)
                local avail = arr_num(get(sel, "AvailableItems"))
                if req ~= nil and req > 0 then
                    s.discard = { required = req, selected = got or 0, available = avail }
                    break
                end
            end
        end
    end
    -- （discard_mode 已在函数开头探测，见上方 discarding）

    -- 梵诡（规则）选择界面（可能同时出现主规则 + 搭档规则）
    local gauge = get(sub, "FamRuleGauge") or 0
    local gauge_max = 3
    local rule_asset = get(sub, "MainGameRule")
    if valid(rule_asset) then
        gauge_max = get(rule_asset, "FamRuleGaugeMax") or 3
    end

    local function rule_from_obj(r)
        if not valid(r) then return nil end
        local cls = safe(function() return r:GetClass() end)
        if cls == nil then return nil end
        local cname = safe(function() return cls:GetFName():ToString() end) or ""
        if not cname:find("FamSkill") then return nil end
        local rname = ftext(r, "ItemName")
        if type(rname) ~= "string" or rname == "" then return nil end
        if rname:find("TrivialObject") or rname:find("000000") then return nil end
        return { name = rname, id = get(r, "SkillItemID") }
    end

    local function textblock_text(tb)
        if not valid(tb) then return nil end
        local t = safe(function() return tb:GetText() end)
        if t == nil then return nil end
        local s2 = str_of(t)
        if type(s2) ~= "string" or s2 == "" then return nil end
        if s2:find("TrivialObject") or s2:find("000000") then return nil end
        -- 空 TextBlock 的默认文本（「文本块」/「Text Block」）不是规则名
        local low = s2:lower():gsub("%s+", "")
        if s2 == "文本块" or s2 == "空" or s2 == "空文本"
            or low == "textblock" or low == "text" or low == "newtext"
            or low == "none" or low == "null" or low == "empty" then
            return nil
        end
        return s2
    end

    local sg = safe(function() return FindAllOf("WB_MainGame_SuggestFamRule_C") end)
    local cwlist = safe(function() return FindAllOf("WB_MainGame_CurrentFamRule_C") end)
    local dbg = {}
    local offers = {}

    -- 已经生效的规则（接受后 CurrentFamSkills 会包含它们，此时选择界面已结束）
    local applied = {}
    local cfs = get(sub, "CurrentFamSkills")
    if cfs then
        local n = arr_num(cfs)
        for i = 1, n do
            local nm = ftext(cfs[i], "ItemName")
            if type(nm) == "string" then applied[nm] = true end
        end
    end

    local function add_offer(o)
        local ro = rule_from_obj(o)
        if ro == nil then return end
        if applied[ro.name] then return end
        for _, x in ipairs(offers) do
            if x.name == ro.name then return end
        end
        table.insert(offers, ro)
    end

    -- 1) 子系统上的规则对象（主规则 + 搭档规则，两套）
    if gauge >= gauge_max and not discarding then
        local keys = {"LastSuggestedFamSkill", "LastSuggestedFamSkillPartner",
                      "PendingNextFamSkill", "PendingNextFamSkillPartner",
                      "CurrentFamSkill"}
        for _, key in ipairs(keys) do
            local o = get(sub, key)
            table.insert(dbg, key .. "=" .. tostring(fullname(o)))
            add_offer(o)
        end
    end

    -- 2) 建议规则控件：Skill 或 TextBlock_SkillName
    if gauge >= gauge_max and not discarding and #offers == 0 and sg then
        for i, w in ipairs(sg) do
            if valid(w) then
                local sk = get(w, "Skill")
                table.insert(dbg, string.format("sg[%d].skill=%s", i, tostring(fullname(sk))))
                add_offer(sk)
                if #offers == 0 then
                    local nm = textblock_text(get(w, "TextBlock_SkillName"))
                    if nm ~= nil then table.insert(offers, { name = nm, id = nil }) end
                end
            end
        end
    end

    -- 3) CurrentFamRule 控件：Current 对象或姓名 TextBlock
    if gauge >= gauge_max and not discarding and #offers == 0 and cwlist then
        for i, w in ipairs(cwlist) do
            if valid(w) then
                local cur = get(w, "Current")
                local nm1 = textblock_text(get(w, "TextBlock_SkillName"))
                local nm2 = textblock_text(get(w, "TextBlock_SkillName2"))
                table.insert(dbg, string.format("cw[%d].current=%s name=%s name2=%s", i,
                    tostring(fullname(cur)), tostring(nm1), tostring(nm2)))
                add_offer(cur)
                if #offers == 0 then
                    if nm1 ~= nil then table.insert(offers, { name = nm1, id = nil }) end
                    if nm2 ~= nil and nm2 ~= nm1 then table.insert(offers, { name = nm2, id = nil }) end
                end
            end
        end
    end

    local cost = safe(function() return sub:GetFamRuleChangeCost() end)
    if #offers > 0 and type(cost) == "number" and cost > 0 and gauge >= gauge_max then
        s.rule_offers = offers
        s.rule_offer = offers[1]
        s.rule_cost = cost
        s.stage = "rule"
    end

    -- 规则界面调试信息（排查用）
    if gauge >= gauge_max then
        table.insert(dbg, "gauge=" .. tostring(gauge) .. "/" .. tostring(gauge_max))
        table.insert(dbg, "cost=" .. tostring(cost))
        table.insert(dbg, "offers=" .. tostring(#offers))
        for i, o in ipairs(offers) do
            table.insert(dbg, string.format("offer[%d]=%s id=%s", i, tostring(o.name), tostring(o.id)))
        end
        table.insert(dbg, "suggest_widgets=" .. tostring(sg and #sg or 0)
            .. " current_widgets=" .. tostring(cwlist and #cwlist or 0))
        if hws then
            for i, w in ipairs(hws) do
                if valid(w) then
                    table.insert(dbg, string.format("hw[%d].cur=%s", i, tostring(fullname(get(w, "CurrentFamRule")))))
                end
            end
        end
        local df = io.open(TMP .. [[\pukey_rule_debug.txt]], "w")
        if df then df:write(table.concat(dbg, "\n")) df:close() end
    end

    s.rule = collect_rule(get(sub, "MainGameRule"))
    return s
end

local function state_json(s)
    local parts = {}
    table.insert(parts, '{"ok":' .. jbool(s.ok) .. ',"t":' .. jnum(s.t))
    if not s.ok then
        table.insert(parts, '}')
        return table.concat(parts)
    end
    table.insert(parts, ',"turn":' .. jnum(s.turn) .. ',"phase":' .. jnum(s.phase))
    table.insert(parts, ',"coinflip":' .. jbool(s.coinflip) .. ',"gauge":' .. jnum(s.gauge))
    table.insert(parts, ',"reverse":' .. jbool(s.reverse) .. ',"event":' .. jbool(s.event))
    table.insert(parts, ',"cheer1":' .. jbool(s.cheer1) .. ',"in_game":' .. jbool(s.in_game))
    if s.game_lang ~= nil then
        table.insert(parts, ',"game_lang":' .. jesc(s.game_lang))
    end
    table.insert(parts, ',"p":' .. status_json(s.p))
    table.insert(parts, ',"fam":' .. status_json(s.fam))
    table.insert(parts, ',"stage":' .. jesc(s.stage))
    if s.pending_rule ~= nil then
        table.insert(parts, ',"pending_rule":' .. '{"id":' .. jnum(s.pending_rule.id) .. ',"name":' .. jesc(s.pending_rule.name) .. '}')
    end
    table.insert(parts, ',"bottles":[' .. bottles_json(s.bottles) .. ']')
    table.insert(parts, ',"glasses":[' .. glasses_json(s.glasses) .. ']')
    table.insert(parts, ',"cards":[' .. cards_json(s.cards or {}) .. ']')
    table.insert(parts, ',"famskills":[' .. famskills_json(s.famskills) .. ']')
    table.insert(parts, ',"coins":' .. jnum(s.coins) .. ',"round":' .. jnum(s.round) ..
        ',"display_round":' .. jnum(s.display_round) .. ',"round_raw":' .. jnum(s.round_raw) ..
        ',"level_win_count":' .. jnum(s.level_win_count) .. ',"round_number":' .. jnum(s.round_number) ..
        ',"cleared_round":' .. jnum(s.cleared_round) .. ',"level":' .. jnum(s.level))
    table.insert(parts, ',"lp":' .. jnum(s.lp) .. ',"maxlp":' .. jnum(s.maxlp) .. ',"handlimit":' .. jnum(s.handlimit))
    table.insert(parts, ',"hand_limit":' .. jnum(s.hand_limit))
    if s.discard ~= nil then
        table.insert(parts, ',"discard":' .. '{"required":' .. jnum(s.discard.required) ..
            ',"selected":' .. jnum(s.discard.selected) .. ',"available":' .. jnum(s.discard.available) .. '}')
    end
    if s.discard_mode then
        table.insert(parts, ',"discard_mode":true')
    end
    if s.rule_offers ~= nil then
        local arr = {}
        for _, o in ipairs(s.rule_offers) do
            table.insert(arr, '{"name":' .. jesc(o.name) .. ',"id":' .. jnum(o.id) .. '}')
        end
        table.insert(parts, ',"rule_offers":[' .. table.concat(arr, ",") .. ']')
    end
    if s.rule_offer ~= nil then
        table.insert(parts, ',"rule_offer":{"name":' .. jesc(s.rule_offer.name) ..
            ',"id":' .. jnum(s.rule_offer.id) .. '}')
    end
    if s.rule_cost ~= nil then
        table.insert(parts, ',"rule_cost":' .. jnum(s.rule_cost))
    end
    if s.achieved_endings ~= nil then
        table.insert(parts, ',"achieved_endings":' .. jint_array(s.achieved_endings))
    end
    if s.owned_keys ~= nil then
        table.insert(parts, ',"owned_keys":' .. jstr_array(s.owned_keys))
    end
    if s.seen_paintings ~= nil then
        table.insert(parts, ',"seen_paintings":' .. jstr_array(s.seen_paintings))
    end
    if s.fam_in_room ~= nil then
        table.insert(parts, ',"fam_in_room":' .. jbool(s.fam_in_room))
    end
    if s.one_night_count ~= nil then
        table.insert(parts, ',"one_night_count":' .. jnum(s.one_night_count))
    end
    table.insert(parts, ',"rule":' .. rule_json(s.rule))
    table.insert(parts, "}")
    return table.concat(parts)
end

function status_json(st)
    if st == nil or st.alc == nil then return "null" end
    local p = {}
    table.insert(p, '"alc":' .. jnum(st.alc))
    table.insert(p, '"max":' .. jnum(st.max))
    table.insert(p, '"tp":' .. jnum(st.tp))
    table.insert(p, '"lvl":' .. jnum(st.lvl))
    table.insert(p, '"thr":' .. jnum(st.thr))
    table.insert(p, '"state":' .. jnum(st.state))
    table.insert(p, '"bust":' .. jbool(st.bust))
    table.insert(p, '"last":' .. jnum(st.last))
    table.insert(p, '"cons":' .. jnum(st.cons))
    table.insert(p, '"pct":' .. jnum(st.pct, 4))
    return "{" .. table.concat(p, ",") .. "}"
end

function bottles_json(list)
    local out = {}
    for _, b in ipairs(list) do
        local p = {}
        table.insert(p, '"i":' .. jnum(b.i) .. ',"id":' .. jnum(b.id))
        table.insert(p, ',"a":' .. jnum(b.a) .. ',"fa":' .. jnum(b.fa) .. ',"ra":' .. jnum(b.ra) .. ',"tp":' .. jnum(b.tp))
        table.insert(p, ',"sp":' .. jbool(b.sp) .. ',"en":' .. jbool(b.en))
        table.insert(p, ',"name":' .. jesc(b.name))
        table.insert(p, ',"desc":' .. jesc(b.desc))
        table.insert(out, "{" .. table.concat(p) .. "}")
    end
    return table.concat(out, ",")
end

function glasses_json(list)
    local out = {}
    for _, g in ipairs(list) do
        local p = {}
    table.insert(p, '"i":' .. jnum(g.i))
    table.insert(p, ',"a":' .. jnum(g.a) .. ',"a_base":' .. jnum(g.a_base) .. ',"em":' .. jnum(g.em) ..
        ',"fa":' .. jnum(g.fa) .. ',"ra":' .. jnum(g.ra) .. ',"tp":' .. jnum(g.tp))
        table.insert(p, ',"sp":' .. jbool(g.sp) .. ',"open":' .. jbool(g.open))
        table.insert(p, ',"knowp":' .. jbool(g.knowp) .. ',"knowb":' .. jbool(g.knowb) .. ',"sel":' .. jbool(g.sel))
        table.insert(p, ',"focus":' .. jbool(g.focus))
        table.insert(p, ',"x":' .. jnum(g.x, 2) .. ',"y":' .. jnum(g.y, 2) .. ',"z":' .. jnum(g.z, 2))
        table.insert(p, ',"name":' .. jesc(g.name) .. ',"label":' .. jesc(g.label))
        table.insert(out, "{" .. table.concat(p) .. "}")
    end
    return table.concat(out, ",")
end

function cards_json(list)
    local out = {}
    for _, c in ipairs(list) do
        local p = {}
        table.insert(p, '"i":' .. jnum(c.i) .. ',"id":' .. jnum(c.id))
        table.insert(p, ',"name":' .. jesc(c.name) .. ',"req":' .. jnum(c.req))
        table.insert(p, ',"req_eff":' .. jnum(c.req_eff) .. ',"req_raw":' .. jnum(c.req_raw) ..
            ',"req_raw_pct":' .. jbool(c.req_raw_pct))
        table.insert(p, ',"reqpct":' .. jbool(c.reqpct) .. ',"face":' .. jbool(c.face) .. ',"sealed":' .. jbool(c.sealed))
        table.insert(p, ',"cansel":' .. jbool(c.cansel) .. ',"auto":' .. jbool(c.auto) .. ',"remain":' .. jnum(c.remain))
        table.insert(p, ',"special":' .. jbool(c.special) .. ',"unopened":' .. jbool(c.unopened))
        table.insert(out, "{" .. table.concat(p) .. "}")
    end
    return table.concat(out, ",")
end

function famskills_json(list)
    local out = {}
    for _, f in ipairs(list) do
        local p = {}
        table.insert(p, '"i":' .. jnum(f.i) .. ',"id":' .. jnum(f.id) .. ',"name":' .. jesc(f.name))
        table.insert(out, "{" .. table.concat(p) .. "}")
    end
    return table.concat(out, ",")
end

function rule_json(r)
    if r == nil then return "null" end
    local out = {}
    for k, v in pairs(r) do
        local s
        if type(v) == "boolean" then s = jbool(v) elseif type(v) == "number" then s = jnum(v) else s = "null" end
        table.insert(out, jesc(k) .. ":" .. s)
    end
    return "{" .. table.concat(out, ",") .. "}"
end

-- ---------------------------------------------------------------- writers
local last_sig = nil

local function write_state()
    local s = build_state()
    local json = state_json(s)
    local f = io.open(OUT_STATE, "w")
    if f then
        f:write(json)
        f:close()
    end
    -- change log
    if s.ok then
        local sig = table.concat({
            tostring(s.turn), tostring(s.phase), tostring(s.p and s.p.alc), tostring(s.fam and s.fam.alc),
            tostring(#s.bottles), tostring(#s.glasses), tostring(s.coins),
            tostring(s.round), tostring(s.display_round), tostring(s.level_win_count),
        }, "|")
        if sig ~= last_sig then
            last_sig = sig
            local ev = io.open(OUT_EVENT, "a")
            if ev then
                ev:write(string.format("%s turn=%s phase=%s p=%s/%s tp=%s fam=%s/%s bottles=%d glasses=%d coins=%s round=%s win=%s display=%s\n",
                    os.date("%H:%M:%S"), tostring(s.turn), tostring(s.phase),
                    tostring(s.p and s.p.alc), tostring(s.p and s.p.max), tostring(s.p and s.p.tp),
                    tostring(s.fam and s.fam.alc), tostring(s.fam and s.fam.max),
                    #s.bottles, #s.glasses, tostring(s.coins),
                    tostring(s.round), tostring(s.level_win_count), tostring(s.display_round)))
                ev:close()
            end
        end
    end
end

-- ---------------------------------------------------------------- deep dump
local function prop_names(cls)
    local names, seen = {}, {}
    local c = cls
    local guard = 0
    while c ~= nil and guard < 64 do
        guard = guard + 1
        safe(function()
            c:ForEachProperty(function(p)
                local nm = safe(function() return p:GetFName():ToString() end)
                if nm and not seen[nm] then
                    seen[nm] = true
                    table.insert(names, nm)
                end
            end)
        end)
        c = safe(function() return c:GetSuperStruct() end)
        if c and safe(function() return c:IsValid() end) == false then c = nil end
    end
    return names
end

local function dump_prop(lines, o, nm, depth)
    local v = get(o, nm)
    if v == nil then return end
    local t = type(v)
    local vs
    if t == "number" or t == "boolean" then
        vs = tostring(v)
    elseif t == "string" then
        vs = v
    else
        local n = safe(function() return v:GetArrayNum() end)
        if n ~= nil then
            table.insert(lines, string.rep("  ", depth) .. nm .. " [array " .. tostring(n) .. "]")
            for i = 1, math.min(n, 40) do
                local e = safe(function() return v[i] end)
                table.insert(lines, string.rep("  ", depth + 1) .. "[" .. (i - 1) .. "] " .. tostring(fullname(e) or e))
            end
            return
        end
        local s = str_of(v)
        if s ~= nil and s ~= tostring(v) then
            vs = s
        else
            vs = tostring(v)
        end
    end
    table.insert(lines, string.rep("  ", depth) .. nm .. " = " .. vs)
end

local function dump_obj(lines, o, label, depth)
    depth = depth or 1
    if not valid(o) then
        table.insert(lines, label .. " = invalid")
        return
    end
    table.insert(lines, label .. " :: " .. tostring(fullname(o)))
    if depth <= 0 then return end
    local cls = safe(function() return o:GetClass() end)
    if cls == nil then return end
    for _, nm in ipairs(prop_names(cls)) do
        dump_prop(lines, o, nm, depth)
    end
end

local function deep_dump()
    local lines = {}
    table.insert(lines, "===== DEEP DUMP " .. os.date("%Y-%m-%d %H:%M:%S") .. " =====")
    local subs = safe(function() return FindAllOf("BCS_MainGameSubsystem") end)
    if not (subs and subs[1]) then
        table.insert(lines, "no subsystem (not in main game)")
    else
        local sub = subs[1]
        dump_obj(lines, sub, "sub", 1)
        dump_obj(lines, get(sub, "Player"), "player", 2)
        dump_obj(lines, get(sub, "Bartender"), "fam", 2)
        dump_obj(lines, get(sub, "DrinkPlacementHandler"), "drinkHandler", 1)
        dump_obj(lines, get(sub, "GlassPlacementHandler"), "glassHandler", 2)
        dump_obj(lines, get(sub, "MainGameRule"), "rule", 1)
        local bottles = collect_bottles(sub)
        table.insert(lines, "--- bottles: " .. tostring(#bottles))
        for _, b in ipairs(bottles) do
            table.insert(lines, string.format("  [%d] id=%s a=%s fa=%s ra=%s tp=%s sp=%s name=%s desc=%s",
                b.i, tostring(b.id), tostring(b.a), tostring(b.fa), tostring(b.ra), tostring(b.tp),
                tostring(b.sp), tostring(b.name), tostring(b.desc)))
        end
        local glasses = collect_glasses(sub)
        table.insert(lines, "--- glasses: " .. tostring(#glasses))
        for _, g in ipairs(glasses) do
            table.insert(lines, string.format("  [%d] a=%s em=%s fa=%s ra=%s tp=%s open=%s knowp=%s knowb=%s label=%s name=%s",
                g.i, tostring(g.a), tostring(g.em), tostring(g.fa), tostring(g.ra), tostring(g.tp), tostring(g.open),
                tostring(g.knowp), tostring(g.knowb), tostring(g.label), tostring(g.name)))
        end
        local progs = safe(function() return FindAllOf("BCS_PlayerProgressSubsystem") end)
        if progs and progs[1] then
            dump_obj(lines, progs[1], "progress", 1)
            local cards = collect_cards(progs[1], sub)
            table.insert(lines, "--- cards: " .. tostring(#cards))
            for _, c in ipairs(cards) do
                table.insert(lines, string.format("  [%d] id=%s name=%s req=%s raw=%s eff=%s rawpct=%s face=%s sealed=%s cansel=%s auto=%s",
                    c.i, tostring(c.id), tostring(c.name), tostring(c.req), tostring(c.req_raw),
                    tostring(c.req_eff), tostring(c.req_raw_pct), tostring(c.face),
                    tostring(c.sealed), tostring(c.cansel), tostring(c.auto)))
            end
        end
    end
    local f = io.open(OUT_DUMP, "w")
    if f then f:write(table.concat(lines, "\n")) f:close() end
    print("[PukeyBridge] deep dump -> " .. OUT_DUMP .. " (" .. tostring(#lines) .. " lines)")
end

local function db_dump()
    local lines = {}
    table.insert(lines, "===== CARD/DRINK DB " .. os.date("%Y-%m-%d %H:%M:%S") .. " =====")
    local items = safe(function() return FindAllOf("BCS_SkillItemDataAsset") end)
    table.insert(lines, "--- skill items: " .. tostring(items and #items or 0))
    if items then
        for _, it in ipairs(items) do
            if valid(it) then
                table.insert(lines, string.format("id=%s name=%s req=%s face=%s sealed=%s cansel=%s special=%s full=%s",
                    tostring(get(it, "SkillItemID")), tostring(ftext(it, "ItemName")),
                    tostring(get(it, "RequiredAlcohol")), tostring(get(it, "bIsFaceDown")),
                    tostring(get(it, "bIsSealed")), tostring(get(it, "bCanSelect")),
                    tostring(get(it, "bIsSpecial")), tostring(fullname(it))))
            end
        end
    end
    local drinks = safe(function() return FindAllOf("BCS_DrinkDataAsset") end)
    table.insert(lines, "--- drinks: " .. tostring(drinks and #drinks or 0))
    if drinks then
        for _, d in ipairs(drinks) do
            if valid(d) then
                table.insert(lines, string.format("id=%s name=%s a=%s fa=%s ra=%s tp=%s sp=%s desc=%s full=%s",
                    tostring(get(d, "DrinkID")), tostring(ftext(d, "DrinkName")),
                    tostring(get(d, "Alcohol")), tostring(get(d, "FinalAlcohol")),
                    tostring(get(d, "ResultAlcohol")), tostring(get(d, "TP")),
                    tostring(get(d, "bIsSpecial")), tostring(ftext(d, "Description")),
                    tostring(fullname(d))))
            end
        end
    end
    local fams = safe(function() return FindAllOf("BCS_FamSkillItemDataAsset") end)
    table.insert(lines, "--- fam skills: " .. tostring(fams and #fams or 0))
    if fams then
        for _, r in ipairs(fams) do
            if valid(r) then
                table.insert(lines, string.format("id=%s name=%s full=%s",
                    tostring(get(r, "SkillItemID")), tostring(ftext(r, "ItemName")),
                    tostring(fullname(r))))
            end
        end
    end
    local f = io.open(OUT_DB, "w")
    if f then f:write(table.concat(lines, "\n")) f:close() end
    print("[PukeyBridge] db dump -> " .. OUT_DB)
end

-- ---------------------------------------------------------------- loop + keys
local function tick()
    safe(write_state)
end

LoopAsync(400, function()
    ExecuteInGameThread(tick)
end)

RegisterKeyBindAsync(Key.F7, {}, function() ExecuteInGameThread(deep_dump) end)
RegisterKeyBindAsync(Key.F8, {}, function() ExecuteInGameThread(db_dump) end)

print("[PukeyBridge] loaded; state -> " .. OUT_STATE)
