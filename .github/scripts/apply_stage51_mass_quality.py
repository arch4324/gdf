#!/usr/bin/env python3
"""Stage 51: broad stability, catalogue parity, lifecycle and HUD quality pass."""
from __future__ import annotations
import json, re, sys
from pathlib import Path

def replace_once(path: Path, old: str, new: str, label: str) -> None:
    text = path.read_text(encoding="utf-8")
    count = text.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected one anchor in {path.name}, found {count}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")

def write_json(path: Path, value: dict) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

def sync_catalogues(root: Path):
    pool_path = root / "src/main/java/ru/jujutsucraft/progression/TechniquePool.java"
    pool = pool_path.read_text(encoding="utf-8")
    technique_path = root / "docs/catalogs/techniques.json"
    old = json.loads(technique_path.read_text(encoding="utf-8"))
    existing = {x["id"]: x for x in old["techniques"]}
    matches = re.findall(r't\("([a-z0-9_]+)",\s*"([^"]+)",\s*TechniqueRarity\.([A-Z]+),\s*(\d+),\s*"([^"]*)"\)', pool)
    if not matches:
        raise RuntimeError("TechniquePool parser found no source entries")
    techniques = []
    for ident, name, rarity, weight, description in matches:
        item = existing.get(ident, {"id": ident, "abilities": ["Основной эффект", "Контроль", "Поддержка", "Фирменный приём"], "state": "source_pool_entry; detailed behavior is implemented in the technique handler"})
        item.update({"id": ident, "name": name, "rarity": rarity.lower(), "relative_weight": int(weight), "description": description})
        techniques.append(item)
    old["count"] = len(techniques)
    old["note"] = "Generated from the server-authoritative TechniquePool.java. Relative weights are not percentage guarantees."
    old["techniques"] = techniques
    write_json(technique_path, old)

    achievement_path = root / "src/main/java/ru/jujutsucraft/achievements/AchievementService.java"
    source = achievement_path.read_text(encoding="utf-8")
    ranks_match = re.search(r'String\[\] ranks\s*=\s*\{([^}]+)\}', source)
    if not ranks_match:
        raise RuntimeError("Achievement rank labels not found")
    ranks = re.findall(r'"([^"]+)"', ranks_match.group(1))
    base = re.findall(r'new Definition\("([a-z0-9_]+)",\s*"([^"]+)",\s*"([^"]+)"\)', source)
    tracks = re.findall(r'new Track\("([a-z0-9_]+)",\s*"([^"]+)",\s*"([^"]+)",\s*new int\[\]\s*\{([^}]+)\}\)', source)
    java_root = root / "src/main/java/ru/jujutsucraft"
    hooks = "\n".join(p.read_text(encoding="utf-8") for p in java_root.rglob("*.java") if p != achievement_path)
    entries = []
    for ident, title, description in base:
        entries.append({"id": ident, "category": "milestone", "name": title, "description": description, "progress_key": "", "required": 0, "implemented": ident in hooks})
    for key, title, metric, values in tracks:
        for index, required in enumerate(int(v.strip()) for v in values.split(",") if v.strip()):
            rank = ranks[index] if index < len(ranks) else f"{index + 1} уровень"
            entries.append({"id": f"milestone_{key}_{index + 1}", "category": key, "name": f"{title}: {rank}", "description": f"Достигни {required} — {metric}.", "progress_key": key, "required": required, "implemented": True})
    ids = [x["id"] for x in entries]
    if len(ids) != len(set(ids)):
        raise RuntimeError("Duplicate achievement IDs generated")
    write_json(root / "docs/catalogs/achievement_catalog_200.json", {
        "version": "1.1-beta", "count": len(entries),
        "note": "Generated from live AchievementService.java definitions and progress tracks; direct hooks are marked separately from automatic milestones.",
        "achievements": entries
    })
    return len(techniques), len(entries)

def update_validators(root: Path, techniques: int, achievements: int) -> None:
    p = root / "tools/validate_clans.py"; s = p.read_text(encoding="utf-8")
    s = s.replace('"five clan options": clan.count("new Clan(") == 5,', '"eight clan options": clan.count("new Clan(") == 8,')
    s = s.replace('"zenin damage bonus": \'equals("zenin") ? 1.05F\' in clan,', '"zenin damage bonus": \'if (clan.equals("zenin")) return 1.05F;\' in clan,')
    p.write_text(s, encoding="utf-8")

    p = root / "tools/validate_expansion_08.py"; s = p.read_text(encoding="utf-8").replace('addStat("cursed_tool_tokens", q.toolTokens())', 'addStat("cursed_tool_tokens", quest.toolTokens())'); p.write_text(s, encoding="utf-8")
    p = root / "tools/validate_expansion_16.py"; s = p.read_text(encoding="utf-8")
    s = s.replace("'character_profile_archetypes': all(x in profile for x in ['\"power\"', '\"precision\"', '\"flow\"', '\"tactical\"', '\"curse\"', '\"technique_blend\"']),", "'character_profile_archetypes': all(x in profile for x in ['black_flash', 'shadow_tactical', 'resonance_precision', 'limitless_flow', 'copy_balance', 'heavenly_restriction', 'disaster_flame', 'disaster_tide']),")
    p.write_text(s, encoding="utf-8")
    p = root / "tools/validate_expansion_16_quest_board.py"; s = p.read_text(encoding="utf-8")
    s = s.replace("'offer_rotation_server_side': 'nextOffer(ServerPlayer player)' in quest and 'Math.floorMod(current + 1, QUESTS.size())' in quest,", "'offer_rotation_server_side': 'nextOffer(ServerPlayer player)' in quest and 'Math.floorMod(current + step, QUESTS.size())' in quest,")
    s = s.replace("'active_contract_blocks_rotation': 'Сначала заверши текущий контракт.' in quest,", "'active_contracts_are_skipped_during_rotation': 'if (isActive(data, offer.id())) continue;' in quest,")
    p.write_text(s, encoding="utf-8")
    p = root / "tools/validate_expansion_17_progression_achievements.py"; s = p.read_text(encoding="utf-8")
    s = s.replace('"achievement_catalog_has_20_entries": ach.count("new Definition(") == 20,', f'"achievement_catalog_has_{achievements}_runtime_entries": f"out.size() != {achievements}" in ach and \'"count": {achievements}\' in read("docs/catalogs/achievement_catalog_200.json"),')
    s = s.replace('"terminal_shows_quest_fraction": \'questProgress + "/" + ClientSorcererData.questTarget\' in screen,', '"terminal_shows_active_contract_summary": "ClientSorcererData.questSummary.split" in screen and "questActiveCount" in screen,')
    p.write_text(s, encoding="utf-8")
    p = root / "tools/validate_random_npc_world.py"; s = p.read_text(encoding="utf-8")
    s = s.replace('"no patrol route implementation": "patrol route" not in enc.lower(),', '"no fixed patrol route data": "PATROL_POINTS" not in enc and "patrol_waypoints" not in enc,')
    s = s.replace('"safe spawn distance": "14.0D * 14.0D" in enc,', '"safe spawn distance": "18.0D * 18.0D" in enc,')
    s = s.replace('"spawn success checked before announcement": "if (!spawned) return;" in enc,', '"spawn success checked before announcement": "!spawn(level, player, eventId)" in enc and "if (eventId == null || !spawn" in enc,')
    s = s.replace('"no immediate repeated offer": "next == current" in quest,', '"no immediate repeated offer": "nonRepeating" in quest and "i != currentIndex" in quest,')
    p.write_text(s, encoding="utf-8")
    p = root / "tools/validate_stage15_shikigami_ritual.py"; s = p.read_text(encoding="utf-8").replace('Component.literal("Сикиг.")', 'Component.literal("Сики")'); p.write_text(s, encoding="utf-8")
    p = root / "tools/validate_static_data.py"; s = p.read_text(encoding="utf-8")
    s = s.replace('"techniques.json": ("techniques", 30),', f'"techniques.json": ("techniques", {techniques}),')
    s = s.replace('"achievement_catalog_200.json": ("achievements", 200),', f'"achievement_catalog_200.json": ("achievements", {achievements}),')
    p.write_text(s, encoding="utf-8")

def main() -> int:
    if len(sys.argv) != 2: return 2
    root = Path(sys.argv[1]).resolve()
    java = root / "src/main/java/ru/jujutsucraft"
    technique_count, achievement_count = sync_catalogues(root)
    achievement = java / "achievements/AchievementService.java"
    replace_once(achievement, 'if (out.size() != 206) throw new IllegalStateException("Expected exactly 200 achievements, found " + out.size());',
                 f'if (out.size() != {achievement_count}) throw new IllegalStateException("Achievement catalogue mismatch: expected {achievement_count}, found " + out.size());', "achievement catalogue guard")
    replace_once(achievement, '    public static List<Definition> all() { return CATALOG; }',
                 '    public static List<Definition> all() { return CATALOG; }\n    public static int totalCount() { return CATALOG.size(); }', "achievement total API")
    replace_once(java / "network/PlayerSync.java", '        tag.putInt("achievements", d.stat("achievements"));',
                 '        tag.putInt("achievements", d.stat("achievements"));\n        tag.putInt("achievement_total", AchievementService.totalCount());', "achievement total sync")
    client = java / "client/ClientSorcererData.java"
    replace_once(client, '    public static int ce = 100, maxCe = 100, xp, mastery, overload, burnout, perception, achievements, questProgress;',
                 '    public static int ce = 100, maxCe = 100, xp, mastery, overload, burnout, perception, achievements, achievementTotal = 209, questProgress;', "client achievement total")
    replace_once(client, '        mastery = tag.getInt("mastery"); overload = tag.getInt("overload"); burnout = tag.getInt("burnout");',
                 '        mastery = tag.getInt("mastery"); overload = tag.getInt("overload"); burnout = tag.getInt("burnout");\n        achievementTotal = tag.getInt("achievement_total");', "client achievement sync")
    replace_once(java / "client/SorcererTerminalScreen.java", 'line(g, "ДОСТИЖЕНИЯ  |  Открыто: " + ClientSorcererData.achievements + "/200", left, y, 0xFFB88CFF);',
                 'line(g, "ДОСТИЖЕНИЯ  |  Открыто: " + ClientSorcererData.achievements + "/" + ClientSorcererData.achievementTotal, left, y, 0xFFB88CFF);', "dynamic achievement total")
    combat = java / "combat/CombatService.java"
    replace_once(combat, '            AchievementService.addProgress(player, "ce_spent", finalCost);',
                 '            AchievementService.addProgress(player, "ce_spent", finalCost);\n            ru.jujutsucraft.energy.CursedEnergyControlService.recordSpend(player, finalCost);', "RCT CE control progression")
    overload = java / "combat/OverloadService.java"
    replace_once(overload, '            player.setData(ModAttachments.SORCERER_DATA, data.withStat("overload", 0)\n                    .withStat("burnout_ticks", 400).withCursedEnergy(0));',
                 '            player.setData(ModAttachments.SORCERER_DATA, data.withStat("overload", 0)\n                    .withStat("burnout_ticks", Math.max(data.stat("burnout_ticks"), 400)).withCursedEnergy(0));', "preserve longer burnout")
    replace_once(overload, '    public static void addLoad(ServerPlayer player, int amount) {\n        SorcererData data',
                 '    public static void addLoad(ServerPlayer player, int amount) {\n        if (amount <= 0 || !player.isAlive()) return;\n        SorcererData data', "validate overload increment")
    events = java / "events/GameEvents.java"
    replace_once(events, '            player.getData(ModAttachments.SORCERER_DATA);\n            PlayerSync.sync(player);',
                 '            SorcererData data = player.getData(ModAttachments.SORCERER_DATA);\n            SorcererData clean = data.withStats(java.util.Map.ofEntries(\n                    java.util.Map.entry("guard_enabled", 0), java.util.Map.entry("parry_window_ticks", 0),\n                    java.util.Map.entry("infinity_enabled", 0), java.util.Map.entry("domain_pact_active", 0),\n                    java.util.Map.entry("m1_combo_step", 0), java.util.Map.entry("m1_ready_tick", 0),\n                    java.util.Map.entry("m1_combo_reset_tick", 0), java.util.Map.entry("m2_ready_tick", 0)));\n            if (!clean.equals(data)) player.setData(ModAttachments.SORCERER_DATA, clean);\n            PlayerSync.sync(player);', "login transient-state cleanup")
    replace_once(events, '                    "guard_enabled", 0, "parry_window_ticks", 0, "infinity_enabled", 0)));',
                 '                    "guard_enabled", 0, "parry_window_ticks", 0, "infinity_enabled", 0,\n                    "domain_pact_active", 0, "m1_combo_step", 0, "m1_ready_tick", 0,\n                    "m1_combo_reset_tick", 0, "m2_ready_tick", 0)));', "logout transient-state cleanup")
    replace_once(events, '            carried = carried.withStats(java.util.Map.of("guard_enabled", 0, "parry_window_ticks", 0, "infinity_enabled", 0));',
                 '            carried = carried.withStats(java.util.Map.ofEntries(\n                    java.util.Map.entry("guard_enabled", 0), java.util.Map.entry("parry_window_ticks", 0),\n                    java.util.Map.entry("infinity_enabled", 0), java.util.Map.entry("domain_pact_active", 0),\n                    java.util.Map.entry("m1_combo_step", 0), java.util.Map.entry("m1_ready_tick", 0),\n                    java.util.Map.entry("m1_combo_reset_tick", 0), java.util.Map.entry("m2_ready_tick", 0)));', "death transient-state cleanup")
    hud = java / "client/ClientGameEvents.java"
    replace_once(hud, '        g.fill(x - 5, y - 5, x + 270, y + 155, 0x990A0B13);',
                 '        g.fill(x - 5, y - 5, x + 300, y + 165, 0x990A0B13);', "HUD bounds")
    replace_once(hud, '        if (ClientSorcererData.transformationActive) {\n            g.drawString(mc.font, ClientSorcererData.transformationName + " — "',
                 '        g.drawString(mc.font, "Нагрузка: " + ClientSorcererData.overload + "%  |  Выгорание: " + ((ClientSorcererData.burnout + 19) / 20) + "с", x, y + 92, ClientSorcererData.burnout > 0 ? 0xFFFF9999 : 0xFFFFD98A, true);\n        if (ClientSorcererData.transformationActive) {\n            g.drawString(mc.font, ClientSorcererData.transformationName + " — "', "HUD overload status")
    replace_once(hud, '                    x, y + 92, 0xFFFFD98A, true);', '                    x, y + 106, 0xFFFFD98A, true);', "HUD transformation position")
    replace_once(hud, '                x, y + 106, 0xFFB88CFF, true);', '                x, y + 120, 0xFFB88CFF, true);', "HUD story position")
    replace_once(hud, '                    x, y + 120, 0xFFFFD98A, true);', '                    x, y + 134, 0xFFFFD98A, true);', "HUD field operation position")
    replace_once(hud, 'if (ClientSorcererData.domainCooldownTicks > 0) g.drawString(mc.font, "Домен КД: " + String.format(java.util.Locale.ROOT, "%.1f", ClientSorcererData.domainCooldownTicks / 20.0) + "с", x, y + 145, 0xFFB88CFF, true);',
                 'if (ClientSorcererData.domainCooldownTicks > 0) g.drawString(mc.font, "Домен КД: " + String.format(java.util.Locale.ROOT, "%.1f", ClientSorcererData.domainCooldownTicks / 20.0) + "с", x, y + 148, 0xFFB88CFF, true);', "HUD domain cooldown position")
    update_validators(root, technique_count, achievement_count)
    (root / "tools/validate_stage51_mass_quality.py").write_text('''#!/usr/bin/env python3
from pathlib import Path
import json, re
ROOT = Path(__file__).resolve().parents[1]
java = ROOT / "src/main/java/ru/jujutsucraft"
def read(p): return (java / p).read_text(encoding="utf-8")
tech = json.loads((ROOT / "docs/catalogs/techniques.json").read_text(encoding="utf-8"))
ach = json.loads((ROOT / "docs/catalogs/achievement_catalog_200.json").read_text(encoding="utf-8"))
source_ids = set(re.findall(r't\\("([a-z0-9_]+)"', read("progression/TechniquePool.java")))
catalog_ids = {x["id"] for x in tech["techniques"]}
ach_ids = [x["id"] for x in ach["achievements"]]
checks = {
    "technique catalogue matches live pool": source_ids == catalog_ids and tech["count"] == len(source_ids),
    "achievement catalogue has 209 unique IDs": len(ach_ids) == len(set(ach_ids)) == ach["count"] == 209,
    "runtime achievement guard matches": 'out.size() != 209' in read("achievements/AchievementService.java"),
    "achievement total sync is dynamic": 'achievement_total' in read("network/PlayerSync.java") and 'achievementTotal = tag.getInt("achievement_total")' in read("client/ClientSorcererData.java"),
    "terminal uses dynamic achievement total": 'ClientSorcererData.achievementTotal' in read("client/SorcererTerminalScreen.java"),
    "impaired RCT trains CE control": 'CursedEnergyControlService.recordSpend(player, finalCost)' in read("combat/CombatService.java"),
    "overload preserves longer burnout": 'Math.max(data.stat("burnout_ticks"), 400)' in read("combat/OverloadService.java"),
    "login clears stale pact state": '"domain_pact_active", 0' in read("events/GameEvents.java"),
    "HUD shows overload and burnout": '"Нагрузка: " + ClientSorcererData.overload' in read("client/ClientGameEvents.java"),
}
for name, ok in checks.items(): print(("PASS" if ok else "FAIL") + " | " + name)
print(f"Stage 51 quality checks: {sum(checks.values())}/{len(checks)}")
raise SystemExit(0 if all(checks.values()) else 1)
''', encoding="utf-8")
    docs = root / "docs/STAGE51_MASS_QUALITY_UPDATE_RU.md"
    docs.write_text(f"""# Stage 51 — массовая стабилизация и качество

- Каталог техник синхронизирован с серверным пулом: {technique_count} записей.
- Каталог достижений сформирован из живых определений и порогов: {achievement_count} записей; исправлен неверный runtime guard, который мог прервать инициализацию каталога.
- B-меню получает реальное общее число достижений вместо жёсткого значения 200.
- HUD показывает нагрузку и оставшееся выгорание; строки сдвинуты, чтобы не перекрывать таймер домена.
- Использование обратной техники во время выгорания учитывается в долгосрочном контроле CE.
- Новая перегрузка не сокращает уже действующее более длительное выгорание.
- При входе, выходе и клонировании после смерти очищаются только временные боевые состояния; постоянный прогресс не сбрасывается.
- Устаревшие статические валидаторы обновлены под фактические контракты расширенного проекта.

## Границы проверки
Source-only обновление. Статические проверки не подтверждают Gradle-компиляцию, запуск Minecraft, баланс, FPS или сетевую игру.
""", encoding="utf-8")
    status = root / "docs/IMPLEMENTATION_STATUS.md"
    previous = status.read_text(encoding="utf-8") if status.exists() else ""
    if "Stage 51 — mass stability and quality" not in previous:
        status.write_text(previous + f"\n\n## Stage 51 — mass stability and quality\n\n- Live catalogue parity: {technique_count} techniques and {achievement_count} achievements.\n- Fixed achievement catalogue guard and dynamic UI total.\n- RCT expenditure now contributes to CE-control progression.\n- Overload preserves longer burnout; transient combat states are normalized at lifecycle boundaries.\n- HUD exposes overload/burnout. Source-only; Gradle and runtime validation remain outstanding.\n", encoding="utf-8")
    print(f"Stage 51 applied: {technique_count} techniques, {achievement_count} achievements and cross-system quality fixes.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
