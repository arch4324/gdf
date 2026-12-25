#!/usr/bin/env python3
"""Stage 34 — encounter-linked persistent field operations with rewards and HUD sync."""
from pathlib import Path
import sys

def replace_once(path: Path, old: str, new: str, label: str) -> None:
    text = path.read_text(encoding="utf-8")
    if text.count(old) != 1:
        raise RuntimeError(f"{label}: expected exactly one anchor, found {text.count(old)}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: apply_stage34_field_operations.py <project-root>", file=sys.stderr)
        return 2
    root = Path(sys.argv[1]).resolve()
    java = root / "src/main/java/ru/jujutsucraft"

    service = java / "events/FieldOperationService.java"
    service.write_text(r'''package ru.jujutsucraft.events;

import java.util.List;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import ru.jujutsucraft.data.ModAttachments;
import ru.jujutsucraft.data.SorcererData;
import ru.jujutsucraft.network.PlayerSync;
import ru.jujutsucraft.progression.ProgressionService;

/** Short field operations are assigned by spontaneous encounters and persisted on the player profile. */
public final class FieldOperationService {
    public record Operation(String id, String category, String title, String briefing,
                            String progressKey, int target, int rewardXp, int reputation, int seals) {}
    private static final List<Operation> OPERATIONS = List.of(
        op("curse_trace_1", "curse", "След проклятия", "Изгони три проклятых существа.", "curse_kills", 3, 100, 4, 1),
        op("curse_trace_2", "curse", "Зачистка заражённой улицы", "Изгони пять проклятых существ.", "curse_kills", 5, 160, 6, 1),
        op("curse_trace_3", "curse", "Гнездо бедствия", "Изгони восемь проклятых существ.", "curse_kills", 8, 240, 9, 2),
        op("sorcerer_duel_1", "sorcerer", "Проверка соперника", "Победи двух враждебных магов.", "sorcerer_kills", 2, 130, 6, 1),
        op("sorcerer_duel_2", "sorcerer", "Сорванная операция", "Победи четырёх враждебных магов.", "sorcerer_kills", 4, 210, 9, 2),
        op("city_contact_1", "city", "Контакты Сибуи", "Поговори с тремя NPC.", "npc_interactions", 3, 90, 5, 1),
        op("city_contact_2", "city", "Информация очевидцев", "Поговори с шестью NPC.", "npc_interactions", 6, 150, 8, 1),
        op("combat_drill_1", "general", "Контроль техники", "Примени восемь навыков.", "total_casts", 8, 110, 5, 1),
        op("combat_drill_2", "general", "Боевой ритм", "Примени пятнадцать навыков.", "total_casts", 15, 190, 8, 2),
        op("guard_drill_1", "general", "Окно защиты", "Успешно парируй три атаки.", "successful_parries", 3, 120, 6, 1),
        op("guard_drill_2", "general", "Непробиваемая линия", "Успешно парируй шесть атак.", "successful_parries", 6, 190, 9, 2),
        op("energy_drill", "general", "Резерв энергии", "Восстанови 150 единиц CE.", "ce_regenerated", 150, 130, 6, 1),
        op("mobility_drill", "general", "Манёвр на улицах", "Выполни десять рывков.", "dash_count", 10, 100, 5, 1),
        op("street_cleanup", "general", "Удержать район", "Победи пять противников.", "total_kills", 5, 140, 6, 1),
        op("street_veteran", "general", "Ветеран операции", "Победи двенадцать противников.", "total_kills", 12, 240, 10, 2)
    );
    private FieldOperationService() {}
    private static Operation op(String id, String category, String title, String briefing,
                                String key, int target, int xp, int reputation, int seals) {
        return new Operation(id, category, title, briefing, key, target, xp, reputation, seals);
    }
    private static Operation find(String id) {
        return OPERATIONS.stream().filter(o -> o.id().equals(id)).findFirst().orElse(null);
    }
    private static String activeId(SorcererData data) { return data.selection("field_operation_id"); }
    public static Operation current(SorcererData data) { return find(activeId(data)); }
    public static int progress(SorcererData data) { return data.stat("field_operation_progress"); }
    public static int target(SorcererData data) { Operation op = current(data); return op == null ? 0 : op.target(); }
    public static String title(SorcererData data) { Operation op = current(data); return op == null ? "Нет полевой операции" : op.title(); }
    public static String briefing(SorcererData data) { Operation op = current(data); return op == null ? "Ожидание следующего случайного события." : op.briefing(); }

    public static void startForEncounter(ServerPlayer player, String encounterId) {
        SorcererData data = player.getData(ModAttachments.SORCERER_DATA);
        if (current(data) != null) return;
        String category = encounterId.equals("mahito") || encounterId.equals("jogo")
                || encounterId.equals("hanami") || encounterId.equals("dagon")
                || encounterId.equals("finger_curse") ? "curse"
                : encounterId.startsWith("sorcerer_") || encounterId.equals("independent_sorcerer") ? "sorcerer"
                : encounterId.startsWith("civilian_") ? "city" : "general";
        List<Operation> candidates = OPERATIONS.stream().filter(o -> o.category().equals(category)).toList();
        if (candidates.isEmpty()) return;
        int rotation = Math.max(0, data.stat("field_operation_rotation"));
        Operation selected = candidates.get(rotation % candidates.size());
        SorcererData next = data.withSelection("field_operation_id", selected.id())
                .withStat("field_operation_progress", 0)
                .withStat("field_operation_rotation", rotation + 1);
        player.setData(ModAttachments.SORCERER_DATA, next);
        player.sendSystemMessage(Component.literal("§6ПОЛЕВАЯ ОПЕРАЦИЯ §7— " + selected.title()));
        player.sendSystemMessage(Component.literal("§f" + selected.briefing()));
        PlayerSync.sync(player);
    }

    /** Called from the shared achievement progress router; only the active objective receives progress. */
    public static void onProgress(ServerPlayer player, String progressKey, int amount) {
        if (amount <= 0) return;
        SorcererData data = player.getData(ModAttachments.SORCERER_DATA);
        Operation operation = current(data);
        if (operation == null || !operation.progressKey().equals(progressKey)) return;
        int nextProgress = (int) Math.min(operation.target(), (long) progress(data) + amount);
        if (nextProgress < operation.target()) {
            player.setData(ModAttachments.SORCERER_DATA, data.withStat("field_operation_progress", nextProgress));
            PlayerSync.sync(player);
            return;
        }
        SorcererData completed = data.withSelection("field_operation_id", "none")
                .withStat("field_operation_progress", 0)
                .addStat("field_operations_completed", 1)
                .addStat("reputation_tokyo", operation.reputation())
                .addStat("cursed_tool_tokens", operation.seals());
        player.setData(ModAttachments.SORCERER_DATA, completed);
        player.sendSystemMessage(Component.literal("§aПОЛЕВАЯ ОПЕРАЦИЯ ЗАВЕРШЕНА §7— " + operation.title()));
        player.sendSystemMessage(Component.literal("§eНаграда: +" + operation.rewardXp() + " XP, +"
                + operation.reputation() + " репутации Токио, +" + operation.seals() + " печатей."));
        ProgressionService.addGradeExperience(player, operation.rewardXp());
        PlayerSync.sync(player);
    }
}
''', encoding="utf-8")

    encounter = java / "events/RandomEncounterService.java"
    replace_once(encounter,
        '        player.setData(ModAttachments.SORCERER_DATA, updated);\n'
        '        player.sendSystemMessage(net.minecraft.network.chat.Component.literal(message(eventId)));',
        '        player.setData(ModAttachments.SORCERER_DATA, updated);\n'
        '        player.sendSystemMessage(net.minecraft.network.chat.Component.literal(message(eventId)));\n'
        '        FieldOperationService.startForEncounter(player, eventId);',
        "start field operation from world encounter")
    achievements = java / "achievements/AchievementService.java"
    replace_once(achievements,
        '        ru.jujutsucraft.quests.StoryCampaignService.onProgress(player, progressKey, amount);',
        '        ru.jujutsucraft.quests.StoryCampaignService.onProgress(player, progressKey, amount);\n'
        '        ru.jujutsucraft.events.FieldOperationService.onProgress(player, progressKey, amount);',
        "route tracked progress to field operations")
    sync = java / "network/PlayerSync.java"
    replace_once(sync,
        '        tag.putInt("ce", d.cursedEnergy());',
        '        tag.putInt("ce", d.cursedEnergy());\n'
        '        tag.putString("field_operation_title", ru.jujutsucraft.events.FieldOperationService.title(d));\n'
        '        tag.putString("field_operation_briefing", ru.jujutsucraft.events.FieldOperationService.briefing(d));\n'
        '        tag.putInt("field_operation_progress", ru.jujutsucraft.events.FieldOperationService.progress(d));\n'
        '        tag.putInt("field_operation_target", ru.jujutsucraft.events.FieldOperationService.target(d));',
        "sync field operation HUD")
    client = java / "client/ClientSorcererData.java"
    replace_once(client,
        '    public static int codexCount, codexTotal;',
        '    public static int codexCount, codexTotal;\n'
        '    public static int fieldOperationProgress, fieldOperationTarget;\n'
        '    public static String fieldOperationTitle = "Нет полевой операции", fieldOperationBriefing = "";',
        "client field operation fields")
    replace_once(client,
        '        codexSummary = tag.getString("codex_summary");',
        '        codexSummary = tag.getString("codex_summary");\n'
        '        fieldOperationTitle = tag.getString("field_operation_title");\n'
        '        fieldOperationBriefing = tag.getString("field_operation_briefing");\n'
        '        fieldOperationProgress = tag.getInt("field_operation_progress");\n'
        '        fieldOperationTarget = tag.getInt("field_operation_target");',
        "client field operation parser")
    hud = java / "client/ClientGameEvents.java"
    replace_once(hud,
        'g.fill(x - 5, y - 5, x + 270, y + 120, 0x990A0B13);',
        'g.fill(x - 5, y - 5, x + 270, y + 135, 0x990A0B13);',
        "extend HUD for operation status")
    replace_once(hud,
        '        if (ClientSorcererData.techniqueId.equals("ten_shadows")) {',
        '        if (!ClientSorcererData.fieldOperationTitle.equals("Нет полевой операции")) {\n'
        '            g.drawString(mc.font, "Операция: " + ClientSorcererData.fieldOperationProgress + "/" + ClientSorcererData.fieldOperationTarget,\n'
        '                    x, y + 120, 0xFFFFD98A, true);\n'
        '        }\n'
        '        if (ClientSorcererData.techniqueId.equals("ten_shadows")) {',
        "render field operation HUD line")
    doc = root / "docs/STAGE34_ENCOUNTER_FIELD_OPERATIONS_RU.md"
    doc.write_text("""# Stage 34 — полевые операции от случайных встреч

- Успешная случайная встреча может выдать одну из 15 полевых операций, подобранную под тип встречи.
- Активная операция и прогресс хранятся в профиле игрока; одновременно активна только одна.
- Прогресс берётся из уже существующих серверных счётчиков: убийства проклятий/магов, разговоры, навыки, парирования, CE и рывки.
- За завершение выдаются опыт грейда, репутация Токио и печати проклятых инструментов.
- HUD показывает прогресс текущей операции; после завершения следующая может появиться при следующей случайной встрече.
- Частота событий, награды и HUD проверяются на Этапе 2.
""", encoding="utf-8")
    status = root / "docs/IMPLEMENTATION_STATUS.md"
    text = status.read_text(encoding="utf-8")
    if "Stage 34" not in text:
        text += "\n\n## Stage 34 — полевые операции\n\n- Добавлены 15 операций, автоматически назначаемых при случайных встречах.\n- Прогресс использует существующие игровые счётчики; награды — XP, репутация и печати инструментов.\n- Активная операция сохраняется в профиле и отображается в HUD.\n- Баланс и игровые проверки оставлены Этапу 2.\n"
        status.write_text(text, encoding="utf-8")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
