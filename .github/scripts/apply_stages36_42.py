#!/usr/bin/env python3
"""JUJUTSU CRAFT Stage 36–42: domain growth, shikigami bonds, faction ranks,
story expansion, character mastery, CE control, and domain clash records.
Source-only: intentionally does not compile or launch Minecraft."""
from pathlib import Path
import sys

def replace_once(path, old, new, label):
    text = path.read_text(encoding="utf-8")
    count = text.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected exactly one anchor, found {count}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")

def write_doc(root, name, body):
    path = root / "docs" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")

def main():
    if len(sys.argv) != 2:
        print("Usage: apply_stages36_42.py <project-root>", file=sys.stderr)
        return 2
    root = Path(sys.argv[1]).resolve()
    java = root / "src/main/java/ru/jujutsucraft"

    # Stage 36 — persistent Domain Mastery.
    domain_mastery = java / "domains/DomainMasteryService.java"
    domain_mastery.write_text(r'''package ru.jujutsucraft.domains;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import ru.jujutsucraft.data.ModAttachments;
import ru.jujutsucraft.data.SorcererData;
import ru.jujutsucraft.network.PlayerSync;
/** Persistent progression for successful domain expansions. */
public final class DomainMasteryService {
    private static final int[] THRESHOLDS = {0, 3, 8, 15, 25};
    private DomainMasteryService() {}
    public static int xp(SorcererData d) { return d.stat("domain_mastery_xp"); }
    public static int level(SorcererData d) {
        int xp = xp(d), level = 0;
        for (int i = 1; i < THRESHOLDS.length; i++) if (xp >= THRESHOLDS[i]) level = i;
        return level;
    }
    public static int nextThreshold(SorcererData d) {
        int level = level(d);
        return level >= 4 ? 25 : THRESHOLDS[level + 1];
    }
    public static int costDiscount(SorcererData d) { return level(d) * 2; }
    public static int radiusBonus(SorcererData d) { return level(d); }
    public static int durationBonus(SorcererData d) { return level(d) * 20; }
    public static int cooldownTicks(SorcererData d, int base) { return Math.max(600, base - level(d) * 40); }
    public static void recordActivation(ServerPlayer player) {
        SorcererData before = player.getData(ModAttachments.SORCERER_DATA);
        int oldLevel = level(before);
        SorcererData after = before.addStat("domain_mastery_xp", 1);
        player.setData(ModAttachments.SORCERER_DATA, after);
        int nextLevel = level(after);
        if (nextLevel > oldLevel)
            player.sendSystemMessage(Component.literal("§5Мастерство домена повышено: §d" + nextLevel + "/4"));
        PlayerSync.sync(player);
    }
}
''', encoding="utf-8")
    domain = java / "domains/DomainService.java"
    replace_once(domain,
        "return Math.max(1, def.energyCost() - clanDiscount - masteryDiscount);",
        "return Math.max(1, def.energyCost() - clanDiscount - masteryDiscount - DomainMasteryService.costDiscount(data));",
        "Stage 36 domain cost")
    replace_once(domain,
        'player.setData(ModAttachments.SORCERER_DATA, afterSpend.withStat("domain_cooldown_ticks", COOLDOWN_TICKS));',
        'player.setData(ModAttachments.SORCERER_DATA, afterSpend.withStat("domain_cooldown_ticks", DomainMasteryService.cooldownTicks(data, COOLDOWN_TICKS)));',
        "Stage 36 domain cooldown")
    replace_once(domain,
        "java.util.List<ActiveDomain> overlapping = findOverlapping(player, def.radius());",
        "int domainRadius = def.radius() + DomainMasteryService.radiusBonus(data);\n        int domainDuration = def.durationTicks() + DomainMasteryService.durationBonus(data);\n        java.util.List<ActiveDomain> overlapping = findOverlapping(player, domainRadius);",
        "Stage 36 domain geometry")
    replace_once(domain,
        'ACTIVE.put(player.getUUID(), new ActiveDomain(player.serverLevel(), player.getUUID(), faction,\n                player.getX(), player.getY(), player.getZ(), def.name(), def.radius(), def.durationTicks(), power));',
        'ACTIVE.put(player.getUUID(), new ActiveDomain(player.serverLevel(), player.getUUID(), faction,\n                player.getX(), player.getY(), player.getZ(), def.name(), domainRadius, domainDuration, power + DomainMasteryService.level(data) * 5));\n        DomainMasteryService.recordActivation(player);',
        "Stage 36 domain mastery integration")

    # Stage 37 — per-summon bond progression.
    bond = java / "entities/ShikigamiBondService.java"
    bond.write_text(r'''package ru.jujutsucraft.entities;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import ru.jujutsucraft.data.ModAttachments;
import ru.jujutsucraft.data.SorcererData;
import ru.jujutsucraft.network.PlayerSync;
/** Per-player bond progression for each Ten Shadows summon. */
public final class ShikigamiBondService {
    private static final int[] THRESHOLDS = {0, 2, 5, 10, 20};
    private ShikigamiBondService() {}
    private static String key(String id) { return "shikigami_bond_" + id; }
    public static int xp(SorcererData d, String id) { return d.stat(key(id)); }
    public static int level(SorcererData d, String id) {
        int xp = xp(d, id), level = 0;
        for (int i = 1; i < THRESHOLDS.length; i++) if (xp >= THRESHOLDS[i]) level = i;
        return level;
    }
    public static int nextThreshold(SorcererData d, String id) {
        int level = level(d, id);
        return level >= 4 ? 20 : THRESHOLDS[level + 1];
    }
    public static int costDiscount(SorcererData d, String id) { return Math.min(4, level(d, id)); }
    public static void recordSummon(ServerPlayer player, String id) {
        SorcererData before = player.getData(ModAttachments.SORCERER_DATA);
        int oldLevel = level(before, id);
        SorcererData after = before.addStat(key(id), 1);
        player.setData(ModAttachments.SORCERER_DATA, after);
        int nextLevel = level(after, id);
        if (nextLevel > oldLevel)
            player.sendSystemMessage(Component.literal("§5Связь с сикигами укрепилась: §d" + ShikigamiService.displayName(id) + " · уровень " + nextLevel + "/4"));
        PlayerSync.sync(player);
    }
}
''', encoding="utf-8")
    shikigami = java / "entities/ShikigamiService.java"
    replace_once(shikigami,
        "int cost = Math.max(1, cost(id) - ru.jujutsucraft.progression.ClanService.shikigamiCostDiscount(data));",
        "int cost = Math.max(1, cost(id) - ru.jujutsucraft.progression.ClanService.shikigamiCostDiscount(data)\n                - ShikigamiBondService.costDiscount(data, id));",
        "Stage 37 summon cost")
    replace_once(shikigami,
        "        ru.jujutsucraft.progression.TechniqueMasteryService.add(player, 1);",
        "        ru.jujutsucraft.progression.TechniqueMasteryService.add(player, 1);\n        ShikigamiBondService.recordSummon(player, id);",
        "Stage 37 bond award")

    # Stage 38 — informational faction reputation ranks.
    reputation = java / "reputation/ReputationService.java"
    replace_once(reputation, "    public static String label(String key) {", r'''    public static int rank(int reputation) {
        if (reputation >= 300) return 4;
        if (reputation >= 150) return 3;
        if (reputation >= 75) return 2;
        if (reputation >= 25) return 1;
        return 0;
    }
    public static String rankName(int reputation) {
        return switch (rank(reputation)) {
            case 4 -> "Легенда";
            case 3 -> "Уважаемый";
            case 2 -> "Надёжный";
            case 1 -> "Известный";
            default -> "Незнакомец";
        };
    }
    public static String label(String key) {''', "Stage 38 reputation rank methods")
    # Stage 39 — extend the persistent story campaign without resetting completed progress.
    story = java / "quests/StoryCampaignService.java"
    replace_once(story,
        '''        new Mission("shibuya_veteran", "Глава 12 — Защитник Сибуи",
            "Примени ещё девяносто навыков. Ты стал опорой операции; дальнейшие главы будут добавлены отдельным контентным пакетом.",
            "total_casts", 90, 500, 18)
''',
        '''        new Mission("shibuya_veteran", "Глава 12 — Защитник Сибуи",
            "Примени ещё девяносто навыков. Ты стал опорой операции и получил доступ к следующему этапу расследования.",
            "total_casts", 90, 500, 18),
        new Mission("shikigami_contract", "Глава 13 — Союз теней",
            "Успешно призови сикигами пять раз. Научись работать с призывами, не тратя энергию впустую.",
            "shikigami_summons", 5, 260, 10),
        new Mission("character_roster", "Глава 14 — Лица Сибуи",
            "Смени персонажа дважды. Изучи особенности разных магов перед следующей операцией.",
            "character_changes", 2, 240, 10),
        new Mission("domain_practice", "Глава 15 — Граница домена",
            "Активируй домен ещё три раза. Отработай момент активации и управление проклятой энергией.",
            "domains_used", 3, 360, 12),
        new Mission("ritual_record", "Глава 16 — Ритуал десяти теней",
            "Прими участие в ритуале Махораги. Это испытание требует второго участника.",
            "mahoraga_rituals", 1, 420, 14),
        new Mission("parry_master", "Глава 17 — Чтение боя",
            "Успешно парируй ещё двенадцать атак. Сохраняй контроль в затяжной схватке.",
            "successful_parries", 12, 300, 11),
        new Mission("city_network", "Глава 18 — Сеть контактов",
            "Поговори с NPC ещё двадцать раз. Собери сведения о событиях в разных районах.",
            "npc_interactions", 20, 280, 12),
        new Mission("curse_cleanup", "Глава 19 — Очистка района",
            "Изгони ещё двадцать пять проклятий. Уменьши давление на городские кварталы.",
            "curse_kills", 25, 420, 15),
        new Mission("sorcerer_conflict", "Глава 20 — Конфликт школ",
            "Победи ещё десять враждебных магов. Не атакуй союзников своей фракции.",
            "sorcerer_kills", 10, 420, 16),
        new Mission("reputation_network", "Глава 21 — Доверие фракций",
            "Получи ещё двадцать пять очков репутации за игровые события.",
            "reputation_earned", 25, 320, 18),
        new Mission("mobility_specialist", "Глава 22 — Манёвр в Сибуе",
            "Выполни ещё двадцать рывков, чтобы научиться быстро менять позицию в городских боях.",
            "dash_count", 20, 480, 18),
        new Mission("long_shift", "Глава 23 — Долгая смена",
            "Проведи в мире ещё 120 минут. Подготовься к заключительной операции.",
            "playtime_minutes", 120, 400, 15),
        new Mission("shibuya_champion", "Глава 24 — Последний рубеж",
            "Победи ещё пятьдесят противников. Пролог кампании завершится, а дальнейшие сюжетные арки будут отдельным расширением.",
            "total_kills", 50, 700, 25)
''',
        "Stage 39 story chapters 13–24")

    # Stage 40 — character mastery ranks over the existing per-character ledger.
    character_mastery = java / "characters/CharacterMasteryService.java"
    character_mastery.write_text(r'''package ru.jujutsucraft.characters;
import ru.jujutsucraft.data.SorcererData;
/** Read-only rank progression over the existing per-character mastery counter. */
public final class CharacterMasteryService {
    private static final int[] THRESHOLDS = {0, 20, 60, 120, 200};
    private CharacterMasteryService() {}
    public static int xp(SorcererData data) { return data.stat("character_mastery"); }
    public static int level(SorcererData data) {
        int xp = xp(data), level = 0;
        for (int i = 1; i < THRESHOLDS.length; i++) if (xp >= THRESHOLDS[i]) level = i;
        return level;
    }
    public static int nextThreshold(SorcererData data) {
        int level = level(data);
        return level >= 4 ? 200 : THRESHOLDS[level + 1];
    }
    public static String rankName(int level) {
        return switch (Math.max(0, Math.min(4, level))) {
            case 4 -> "Мастер";
            case 3 -> "Ветеран";
            case 2 -> "Опытный";
            case 1 -> "Ученик";
            default -> "Новичок";
        };
    }
}
''', encoding="utf-8")
    # Stage 41 — CE control progression, trained by actual energy expenditure.
    ce_control = java / "energy/CursedEnergyControlService.java"
    ce_control.write_text(r'''package ru.jujutsucraft.energy;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import ru.jujutsucraft.data.ModAttachments;
import ru.jujutsucraft.data.SorcererData;
import ru.jujutsucraft.network.PlayerSync;
/** Long-term CE control training earned from actual energy expenditure. */
public final class CursedEnergyControlService {
    private static final int[] THRESHOLDS = {0, 250, 750, 1500, 3000};
    private CursedEnergyControlService() {}
    public static int xp(SorcererData d) { return d.stat("ce_control_xp"); }
    public static int level(SorcererData d) {
        int xp = xp(d), level = 0;
        for (int i = 1; i < THRESHOLDS.length; i++) if (xp >= THRESHOLDS[i]) level = i;
        return level;
    }
    public static int nextThreshold(SorcererData d) {
        int level = level(d);
        return level >= 4 ? 3000 : THRESHOLDS[level + 1];
    }
    public static int regenerationBonus(SorcererData d) { return level(d); }
    public static void recordSpend(ServerPlayer player, int amount) {
        if (amount <= 0) return;
        SorcererData before = player.getData(ModAttachments.SORCERER_DATA);
        int oldLevel = level(before);
        SorcererData after = before.addStat("ce_control_xp", amount);
        player.setData(ModAttachments.SORCERER_DATA, after);
        int nextLevel = level(after);
        if (nextLevel > oldLevel) {
            player.sendSystemMessage(Component.literal("§bКонтроль проклятой энергии повышен: §f" + nextLevel + "/4"));
            PlayerSync.sync(player);
        }
    }
}
''', encoding="utf-8")
    energy = java / "energy/CursedEnergyService.java"
    events = java / "events/GameEvents.java"
    replace_once(energy,
        '        ru.jujutsucraft.achievements.AchievementService.addProgress(player, "ce_spent", amount);',
        '        ru.jujutsucraft.achievements.AchievementService.addProgress(player, "ce_spent", amount);\n        CursedEnergyControlService.recordSpend(player, amount);',
        "Stage 41 record CE expenditure")
    replace_once(events,
        "            CursedEnergyService.regenerate(player, 2);",
        "            int ceRegeneration = 2 + ru.jujutsucraft.energy.CursedEnergyControlService.regenerationBonus(before);\n            CursedEnergyService.regenerate(player, ceRegeneration);",
        "Stage 41 CE regeneration bonus")

    # Shared player/client sync for Stages 36–42.
    sync = java / "network/PlayerSync.java"
    replace_once(sync,
        '        tag.putInt("ce", d.cursedEnergy());',
        '        tag.putInt("ce", d.cursedEnergy());\n'
        '        tag.putInt("domain_mastery_xp", ru.jujutsucraft.domains.DomainMasteryService.xp(d));\n'
        '        tag.putInt("domain_mastery_level", ru.jujutsucraft.domains.DomainMasteryService.level(d));\n'
        '        tag.putInt("domain_mastery_next", ru.jujutsucraft.domains.DomainMasteryService.nextThreshold(d));\n'
        '        String bondId = ru.jujutsucraft.entities.ShikigamiService.selected(d);\n'
        '        tag.putInt("shikigami_bond_xp", ru.jujutsucraft.entities.ShikigamiBondService.xp(d, bondId));\n'
        '        tag.putInt("shikigami_bond_level", ru.jujutsucraft.entities.ShikigamiBondService.level(d, bondId));\n'
        '        tag.putInt("shikigami_bond_next", ru.jujutsucraft.entities.ShikigamiBondService.nextThreshold(d, bondId));\n'
        '        tag.putInt("reputation_tokyo", d.stat("reputation_tokyo"));\n'
        '        tag.putInt("reputation_kyoto", d.stat("reputation_kyoto"));\n'
        '        tag.putInt("reputation_curses", d.stat("reputation_curses"));\n'
        '        tag.putInt("character_mastery_xp", ru.jujutsucraft.characters.CharacterMasteryService.xp(d));\n'
        '        tag.putInt("character_mastery_level", ru.jujutsucraft.characters.CharacterMasteryService.level(d));\n'
        '        tag.putInt("character_mastery_next", ru.jujutsucraft.characters.CharacterMasteryService.nextThreshold(d));\n'
        '        tag.putInt("ce_control_xp", ru.jujutsucraft.energy.CursedEnergyControlService.xp(d));\n'
        '        tag.putInt("ce_control_level", ru.jujutsucraft.energy.CursedEnergyControlService.level(d));\n'
        '        tag.putInt("ce_control_next", ru.jujutsucraft.energy.CursedEnergyControlService.nextThreshold(d));\n'
        '        tag.putInt("domain_clash_wins", d.stat("domain_clash_wins"));\n'
        '        tag.putInt("domain_clash_losses", d.stat("domain_clash_losses"));\n'
        '        tag.putInt("domain_clash_draws", d.stat("domain_clash_draws"));',
        "Stages 36–42 player sync")
    client = java / "client/ClientSorcererData.java"
    replace_once(client,
        '    public static int fieldOperationProgress, fieldOperationTarget;',
        '    public static int fieldOperationProgress, fieldOperationTarget;\n'
        '    public static int domainMasteryXp, domainMasteryLevel, domainMasteryNext;\n'
        '    public static int shikigamiBondXp, shikigamiBondLevel, shikigamiBondNext;\n'
        '    public static int reputationTokyo, reputationKyoto, reputationCurses;\n'
        '    public static int characterMasteryXp, characterMasteryLevel, characterMasteryNext;\n'
        '    public static int ceControlXp, ceControlLevel, ceControlNext;\n'
        '    public static int domainClashWins, domainClashLosses, domainClashDraws;',
        "Stages 36–42 client fields")
    replace_once(client,
        '        fieldOperationTarget = tag.getInt("field_operation_target");',
        '        fieldOperationTarget = tag.getInt("field_operation_target");\n'
        '        domainMasteryXp = tag.getInt("domain_mastery_xp");\n'
        '        domainMasteryLevel = tag.getInt("domain_mastery_level");\n'
        '        domainMasteryNext = tag.getInt("domain_mastery_next");\n'
        '        shikigamiBondXp = tag.getInt("shikigami_bond_xp");\n'
        '        shikigamiBondLevel = tag.getInt("shikigami_bond_level");\n'
        '        shikigamiBondNext = tag.getInt("shikigami_bond_next");\n'
        '        reputationTokyo = tag.getInt("reputation_tokyo");\n'
        '        reputationKyoto = tag.getInt("reputation_kyoto");\n'
        '        reputationCurses = tag.getInt("reputation_curses");\n'
        '        characterMasteryXp = tag.getInt("character_mastery_xp");\n'
        '        characterMasteryLevel = tag.getInt("character_mastery_level");\n'
        '        characterMasteryNext = tag.getInt("character_mastery_next");\n'
        '        ceControlXp = tag.getInt("ce_control_xp");\n'
        '        ceControlLevel = tag.getInt("ce_control_level");\n'
        '        ceControlNext = tag.getInt("ce_control_next");\n'
        '        domainClashWins = tag.getInt("domain_clash_wins");\n'
        '        domainClashLosses = tag.getInt("domain_clash_losses");\n'
        '        domainClashDraws = tag.getInt("domain_clash_draws");',
        "Stages 36–42 client parser")

    # Stage 42 — persistent clash records. Clash calculations remain unchanged.
    replace_once(domain,
        '                    if (opponent != null) {\n                        opponent.sendSystemMessage(Component.literal("§cТвой барьер проиграл в многостороннем столкновении доменов."));',
        '                    if (opponent != null) {\n                        opponent.setData(ModAttachments.SORCERER_DATA, opponent.getData(ModAttachments.SORCERER_DATA).addStat("domain_clash_losses", 1));\n                        opponent.sendSystemMessage(Component.literal("§cТвой барьер проиграл в многостороннем столкновении доменов."));',
        "Stage 42 defeated domain record")
    replace_once(domain,
        '                player.sendSystemMessage(Component.literal("§aТвоя сторона подавила вражеские барьеры: "',
        '                player.setData(ModAttachments.SORCERER_DATA, player.getData(ModAttachments.SORCERER_DATA).addStat("domain_clash_wins", 1));\n                player.sendSystemMessage(Component.literal("§aТвоя сторона подавила вражеские барьеры: "',
        "Stage 42 domain win record")
    replace_once(domain,
        '            } else if (alliedPower < enemyPower) {\n                player.sendSystemMessage(Component.literal("§cТвоя сторона проиграла столкновение доменов: "',
        '            } else if (alliedPower < enemyPower) {\n                player.setData(ModAttachments.SORCERER_DATA, player.getData(ModAttachments.SORCERER_DATA).addStat("domain_clash_losses", 1));\n                player.sendSystemMessage(Component.literal("§cТвоя сторона проиграла столкновение доменов: "',
        "Stage 42 domain loss record")
    replace_once(domain,
        '                    if (participant != null) {\n                        participant.sendSystemMessage(Component.literal("§eВсе участвующие барьеры разрушены столкновением."));',
        '                    if (participant != null) {\n                        participant.setData(ModAttachments.SORCERER_DATA, participant.getData(ModAttachments.SORCERER_DATA).addStat("domain_clash_draws", 1));\n                        participant.sendSystemMessage(Component.literal("§eВсе участвующие барьеры разрушены столкновением."));',
        "Stage 42 participant draw record")
    replace_once(domain,
        '                player.sendSystemMessage(Component.literal("§eВсе участвующие барьеры разрушены столкновением."));',
        '                player.setData(ModAttachments.SORCERER_DATA, player.getData(ModAttachments.SORCERER_DATA).addStat("domain_clash_draws", 1));\n                player.sendSystemMessage(Component.literal("§eВсе участвующие барьеры разрушены столкновением."));',
        "Stage 42 initiator draw record")

    # B-menu readouts for the new persistent progression systems.
    screen = java / "client/SorcererTerminalScreen.java"
    replace_once(screen,
        '                line(g, clan.description(), left, y, 0xFFB7B7C7); y += 18;',
        '                line(g, clan.description(), left, y, 0xFFB7B7C7); y += 16;\n'
        '                line(g, "Мастерство: " + ru.jujutsucraft.characters.CharacterMasteryService.rankName(ClientSorcererData.characterMasteryLevel) + " · " + ClientSorcererData.characterMasteryXp + "/" + ClientSorcererData.characterMasteryNext, left, y, 0xFFFFD98A); y += 16;\n'
        '                line(g, "Токио: " + ru.jujutsucraft.reputation.ReputationService.rankName(ClientSorcererData.reputationTokyo) + " (" + ClientSorcererData.reputationTokyo + ")", left, y, 0xFFFFD98A); y += 15;\n'
        '                line(g, "Киото: " + ru.jujutsucraft.reputation.ReputationService.rankName(ClientSorcererData.reputationKyoto) + " (" + ClientSorcererData.reputationKyoto + ")", left, y, 0xFF80D9FF); y += 15;\n'
        '                line(g, "Проклятые группы: " + ru.jujutsucraft.reputation.ReputationService.rankName(ClientSorcererData.reputationCurses) + " (" + ClientSorcererData.reputationCurses + ")", left, y, 0xFFB88CFF); y += 15;\n'
        '                line(g, "Ранг отражает известность персонажа среди выбранной фракции.", left, y, 0xFFB7B7C7);',
        "Stage 38 reputation UI")
    replace_once(screen,
        '                    line(g, "Стоимость: " + domain.energyCost() + " CE", left, y, 0xFFFFD98A); y += 24;',
        '                    line(g, "Стоимость: " + domain.energyCost() + " CE", left, y, 0xFFFFD98A); y += 18;\n'
        '                    line(g, "Мастерство домена: " + ClientSorcererData.domainMasteryLevel + "/4 · опыт " + ClientSorcererData.domainMasteryXp + "/" + ClientSorcererData.domainMasteryNext, left, y, 0xFFB88CFF); y += 18;\n'
        '                    line(g, "Бонусы: -" + (ClientSorcererData.domainMasteryLevel * 2) + " CE · радиус +" + ClientSorcererData.domainMasteryLevel + " · длительность +" + ClientSorcererData.domainMasteryLevel + " сек.", left, y, 0xFF80D9FF); y += 18;\n'
        '                    line(g, "Столкновения: победы " + ClientSorcererData.domainClashWins + " · поражения " + ClientSorcererData.domainClashLosses + " · ничьи " + ClientSorcererData.domainClashDraws, left, y, 0xFFFFD98A); y += 20;',
        "Stage 36 and 42 domain UI")
    replace_once(screen,
        '                line(g, "Выбран: " + ru.jujutsucraft.entities.ShikigamiService.displayName(ClientSorcererData.selectedShikigami), left, y, 0xFFFFFFFF); y += 18;',
        '                line(g, "Выбран: " + ru.jujutsucraft.entities.ShikigamiService.displayName(ClientSorcererData.selectedShikigami), left, y, 0xFFFFFFFF); y += 18;\n'
        '                line(g, "Связь: уровень " + ClientSorcererData.shikigamiBondLevel + "/4 · призывы " + ClientSorcererData.shikigamiBondXp + "/" + ClientSorcererData.shikigamiBondNext, left, y, 0xFFFFD98A); y += 18;\n'
        '                line(g, "Скидка призыва: -" + ClientSorcererData.shikigamiBondLevel + " CE", left, y, 0xFF80D9FF); y += 18;',
        "Stage 37 shikigami bond UI")

    docs = {
      "STAGE36_DOMAIN_MASTERY_RU.md": "# Stage 36 — мастерство домена\n\nУспешная активация домена даёт 1 очко мастерства. Пороги пяти ступеней: 0, 3, 8, 15 и 25 активаций. Каждая ступень снижает цену на 2 CE, добавляет 1 блок радиуса и 1 секунду длительности, усиливает барьер и сокращает перезарядку (минимум 30 секунд). Прогресс и бонусы показаны во вкладке домена. Баланс и игровые проверки — Этап 2.\n",
      "STAGE37_SHIKIGAMI_BONDS_RU.md": "# Stage 37 — связь с сикигами\n\nКаждый из семи сикигами получает отдельный сохраняемый опыт связи. Опыт начисляется только за успешное создание нового призыва; повторное перемещение уже существующего существа не даёт опыт. Ступени открываются после 2, 5, 10 и 20 призывов и уменьшают стоимость призыва на 1 CE за уровень (максимум 4). Прогресс отображается во вкладке «Сикиг.». Баланс — Этап 2.\n",
      "STAGE38_FACTION_REPUTATION_RANKS_RU.md": "# Stage 38 — ранги репутации фракций\n\nТри независимых трека (Токио, Киото, проклятые группы) получили пять рангов: Незнакомец, Известный, Надёжный, Уважаемый, Легенда. Пороги: 0, 25, 75, 150 и 300. Ранги показывают уровень известности в каждой фракции и не меняют доступ к предметам. Ранги отображаются во вкладке персонажа. Проверка экономики — Этап 2.\n",
      "STAGE39_STORY_CAMPAIGN_CHAPTERS_13_24_RU.md": "# Stage 39 — сюжетная кампания: главы 13–24\n\nКампания расширена с 12 до 24 последовательных глав. Игроки, завершившие первые 12 глав, продолжат с главы 13 без сброса профиля. Новые главы охватывают сикигами, выбор персонажей, домены, ритуал Махораги, парирования, контакты, проклятия, враждебных магов, репутацию, рывки, время в мире и заключительный рубеж. Все цели используют существующие игровые счётчики; новые искусственные спавны не создаются. Проверка прохождения — Этап 2.\n",
      "STAGE40_CHARACTER_MASTERY_RANKS_RU.md": "# Stage 40 — ранги мастерства персонажа\n\nИспользуется существующий отдельный счётчик character_mastery для каждого персонажа. Пять рангов: Новичок, Ученик, Опытный, Ветеран и Мастер; пороги — 0, 20, 60, 120 и 200. Ранг и прогресс отображаются во вкладке персонажа. Новые боевые бонусы не добавляются до проверки баланса на Этапе 2.\n",
      "STAGE41_CE_CONTROL_TRAINING_RU.md": "# Stage 41 — тренировка контроля проклятой энергии\n\nОпыт контроля CE начисляется за фактический расход энергии. Пороги: 0, 250, 750, 1500 и 3000 CE. Каждая ступень повышает естественное восстановление на 1 CE/сек.; базовое восстановление — 2 CE/сек. Уровень и бонус отображаются в профиле. Проверка экономики и выгорания — Этап 2.\n",
      "STAGE42_DOMAIN_CLASH_RECORDS_RU.md": "# Stage 42 — статистика столкновений доменов\n\nПрофиль сохраняет победы, поражения и ничьи при столкновениях доменов. Победа засчитывается инициатору выигравшей стороны; поражение — владельцам подавленных барьеров; ничья — всем участникам разрушенных барьеров. Правила столкновения не менялись. Статистика отображается во вкладке «Дом.». Проверка многостороннего режима — Этап 2.\n"
    }
    for name, body in docs.items(): write_doc(root, name, body)
    status = root / "docs/IMPLEMENTATION_STATUS.md"
    current = status.read_text(encoding="utf-8")
    if "Stage 36–42" not in current:
        current += "\n\n## Stage 36–42 — progression expansion\n\n- Domain Mastery: five persistent ranks, CE/radius/duration/cooldown/power bonuses, B-menu readout.\n- Shikigami bonds: per-summon progression and summon-cost discounts; repeated repositioning does not farm XP.\n- Faction reputation: five informational ranks on three tracks; no item or purchase privileges.\n- Story campaign extended from 12 to 24 sequential chapters without resetting existing completion.\n- Character mastery: five ranks use the existing per-character mastery ledger and appear in the B-menu; no new damage bonuses are introduced.\n- CE control: actual CE expenditure trains up to +4 CE/second natural regeneration.\n- Domain clash wins/losses/draws persist and appear in the domain page.\n- Source integration only; compilation, tests, balance, and Minecraft runtime remain Stage 2.\n"
        status.write_text(current, encoding="utf-8")
    print("Stages 36–42 applied: domain mastery, shikigami bonds, faction ranks, story 24, character mastery, CE control, clash records.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
