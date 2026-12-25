#!/usr/bin/env python3
"""Stage 30 — persistent, data-driven story campaign in the B terminal."""
from pathlib import Path
import sys

def once(source: str, old: str, new: str, label: str) -> str:
    n = source.count(old)
    if n != 1:
        raise RuntimeError(f"{label}: expected one anchor, found {n}")
    return source.replace(old, new, 1)

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: apply_stage30_story_campaign.py <project-root>", file=sys.stderr)
        return 2
    root = Path(sys.argv[1]).resolve()
    java = root / "src/main/java/ru/jujutsucraft"

    service_path = java / "quests/StoryCampaignService.java"
    service_path.parent.mkdir(parents=True, exist_ok=True)
    service_path.write_text(r'''package ru.jujutsucraft.quests;

import java.util.List;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import ru.jujutsucraft.data.ModAttachments;
import ru.jujutsucraft.data.SorcererData;
import ru.jujutsucraft.network.PlayerSync;
import ru.jujutsucraft.progression.ProgressionService;

/** Persistent, sequential story campaign. It uses existing gameplay events and never spawns fake objectives. */
public final class StoryCampaignService {
    public record Mission(String id, String title, String briefing, String event, int target,
                          int rewardXp, int rewardReputation) {}

    private static final List<Mission> MISSIONS = List.of(
        new Mission("first_contact", "Глава 1 — Сигнал из Токио",
            "Свяжись с магом или другим NPC. Поступило сообщение о росте проклятой активности.",
            "npc_interactions", 1, 80, 3),
        new Mission("first_exorcism", "Глава 2 — След проклятия",
            "Изгони три проклятия. Зафиксируй источник угрозы и не подпускай его к гражданским.",
            "curse_kills", 3, 110, 4),
        new Mission("technique_control", "Глава 3 — Контроль энергии",
            "Примени десять навыков техники. Отработай расход и восстановление проклятой энергии.",
            "total_casts", 10, 130, 5),
        new Mission("street_operation", "Глава 4 — Уличная операция",
            "Победи десять противников. Очисти маршрут для эвакуации.",
            "total_kills", 10, 160, 6),
        new Mission("city_contacts", "Глава 5 — Связи города",
            "Поговори с NPC ещё девять раз. Найди надёжные контакты в городе.",
            "npc_interactions", 9, 150, 6),
        new Mission("read_the_enemy", "Глава 6 — Чтение противника",
            "Успешно парируй пять атак. Научись распознавать момент удара.",
            "successful_parries", 5, 180, 7),
        new Mission("curse_surge", "Глава 7 — Всплеск проклятий",
            "Изгони пятнадцать проклятий. Угроза распространяется за пределы первого района.",
            "curse_kills", 15, 220, 8),
        new Mission("energy_reserve", "Глава 8 — Резерв мага",
            "Восстанови 500 единиц проклятой энергии за всё время. Подготовься к сильному противнику.",
            "ce_regenerated", 500, 220, 8),
        new Mission("barrier_breakthrough", "Глава 9 — Барьер",
            "Активируй домен один раз. Освой собственное пространство и его цену.",
            "domains_used", 1, 300, 10),
        new Mission("hostile_sorcerers", "Глава 10 — Вражеская группа",
            "Победи пять враждебных магов-NPC. Не путай союзников и противников.",
            "sorcerer_kills", 5, 320, 12),
        new Mission("night_incident", "Глава 11 — Ночной инцидент",
            "Победи ещё сорок противников. Удержи район до завершения операции.",
            "total_kills", 40, 350, 12),
        new Mission("shibuya_veteran", "Глава 12 — Защитник Сибуи",
            "Примени ещё девяносто навыков. Ты стал опорой операции; дальнейшие главы будут добавлены отдельным контентным пакетом.",
            "total_casts", 90, 500, 18)
    );

    private StoryCampaignService() {}
    public static int totalMissions() { return MISSIONS.size(); }
    private static int index(SorcererData data) { return Math.max(0, Math.min(MISSIONS.size(), data.stat("story_mission_index"))); }
    public static boolean complete(SorcererData data) { return index(data) >= MISSIONS.size(); }
    public static Mission current(SorcererData data) {
        int i = index(data);
        return i >= MISSIONS.size() ? null : MISSIONS.get(i);
    }
    public static int progress(SorcererData data) { return data.stat("story_mission_progress"); }
    public static int completedCount(SorcererData data) { return index(data); }

    /** Called beside achievement and contract counters; progress is sequential and excess never skips chapters. */
    public static void onProgress(ServerPlayer player, String event, int amount) {
        if (amount <= 0) return;
        SorcererData data = player.getData(ModAttachments.SORCERER_DATA);
        Mission mission = current(data);
        if (mission == null || !mission.event().equals(event)) return;
        int nextProgress = (int) Math.min(mission.target(), (long) progress(data) + amount);
        if (nextProgress < mission.target()) {
            player.setData(ModAttachments.SORCERER_DATA, data.withStat("story_mission_progress", nextProgress));
            PlayerSync.sync(player);
            return;
        }

        SorcererData next = data.withStat("story_mission_progress", 0)
                .withStat("story_mission_index", index(data) + 1)
                .addStat("reputation_tokyo", mission.rewardReputation())
                .addStat("story_chapters_completed", 1);
        player.setData(ModAttachments.SORCERER_DATA, next);
        player.sendSystemMessage(Component.literal("§d✦ Сюжетная глава завершена: §f" + mission.title()));
        player.sendSystemMessage(Component.literal("§7" + mission.briefing()));
        player.sendSystemMessage(Component.literal("§aНаграда: +" + mission.rewardXp() + " XP, +"
                + mission.rewardReputation() + " репутации Токио."));
        ProgressionService.addGradeExperience(player, mission.rewardXp());
        PlayerSync.sync(player);
    }

    public static String title(SorcererData data) {
        Mission mission = current(data);
        return mission == null ? "Пролог завершён" : mission.title();
    }
    public static String briefing(SorcererData data) {
        Mission mission = current(data);
        return mission == null ? "Основная сюжетная цепочка пролога завершена." : mission.briefing();
    }
    public static String event(SorcererData data) {
        Mission mission = current(data);
        if (mission == null) return "Все главы пройдены";
        return switch (mission.event()) {
            case "npc_interactions" -> "Взаимодействия с NPC";
            case "curse_kills" -> "Изгнание проклятий";
            case "total_casts" -> "Применение навыков";
            case "total_kills" -> "Победы над противниками";
            case "successful_parries" -> "Успешные парирования";
            case "ce_regenerated" -> "Восстановление CE";
            case "domains_used" -> "Активации домена";
            case "sorcerer_kills" -> "Победы над враждебными магами";
            default -> mission.event();
        };
    }
    public static int target(SorcererData data) {
        Mission mission = current(data);
        return mission == null ? 0 : mission.target();
    }
    public static int requiredProgress(SorcererData data) {
        Mission mission = current(data);
        return mission == null ? 0 : Math.min(mission.target(), progress(data));
    }
}
''', encoding="utf-8")

    achievement_path = java / "achievements/AchievementService.java"
    achievement = achievement_path.read_text(encoding="utf-8")
    achievement = once(
        achievement,
        "        QuestService.onTrackedProgress(player, progressKey, amount);",
        "        QuestService.onTrackedProgress(player, progressKey, amount);\n"
        "        ru.jujutsucraft.quests.StoryCampaignService.onProgress(player, progressKey, amount);",
        "story campaign progress hook"
    )
    achievement_path.write_text(achievement, encoding="utf-8")

    sync_path = java / "network/PlayerSync.java"
    sync = sync_path.read_text(encoding="utf-8")
    sync = once(
        sync,
        '        tag.putInt("ce", d.cursedEnergy());',
        '        tag.putInt("ce", d.cursedEnergy());\n'
        '        tag.putInt("story_chapter", ru.jujutsucraft.quests.StoryCampaignService.completedCount(d) + (ru.jujutsucraft.quests.StoryCampaignService.complete(d) ? 0 : 1));\n'
        '        tag.putInt("story_total", ru.jujutsucraft.quests.StoryCampaignService.totalMissions());\n'
        '        tag.putInt("story_progress", ru.jujutsucraft.quests.StoryCampaignService.requiredProgress(d));\n'
        '        tag.putInt("story_target", ru.jujutsucraft.quests.StoryCampaignService.target(d));\n'
        '        tag.putBoolean("story_complete", ru.jujutsucraft.quests.StoryCampaignService.complete(d));\n'
        '        tag.putString("story_title", ru.jujutsucraft.quests.StoryCampaignService.title(d));\n'
        '        tag.putString("story_briefing", ru.jujutsucraft.quests.StoryCampaignService.briefing(d));\n'
        '        tag.putString("story_event", ru.jujutsucraft.quests.StoryCampaignService.event(d));',
        "story campaign player sync"
    )
    sync_path.write_text(sync, encoding="utf-8")

    client_path = java / "client/ClientSorcererData.java"
    client = client_path.read_text(encoding="utf-8")
    client = once(
        client,
        "    public static int materialResidue, materialDisasterCore, materialSoulFragment, materialFingerRelic;",
        "    public static int materialResidue, materialDisasterCore, materialSoulFragment, materialFingerRelic;\n"
        "    public static int storyChapter, storyTotal, storyProgress, storyTarget;\n"
        '    public static boolean storyComplete;\n'
        '    public static String storyTitle = "Глава 1 — Сигнал из Токио", storyBriefing = "", storyEvent = "";',
        "client story fields"
    )
    client = once(
        client,
        '        materialFingerRelic = tag.getInt("material_finger_relic");',
        '        materialFingerRelic = tag.getInt("material_finger_relic");\n'
        '        storyChapter = tag.getInt("story_chapter"); storyTotal = tag.getInt("story_total");\n'
        '        storyProgress = tag.getInt("story_progress"); storyTarget = tag.getInt("story_target");\n'
        '        storyComplete = tag.getBoolean("story_complete"); storyTitle = tag.getString("story_title");\n'
        '        storyBriefing = tag.getString("story_briefing"); storyEvent = tag.getString("story_event");',
        "client story sync parser"
    )
    client_path.write_text(client, encoding="utf-8")

    screen_path = java / "client/SorcererTerminalScreen.java"
    screen = screen_path.read_text(encoding="utf-8")
    screen = once(
        screen,
        '        standardButtons.forEach(w -> w.visible = !page.equals("shikigami") && !page.equals("achievements") && !page.equals("transformations") && !page.equals("materials"));',
        '        standardButtons.forEach(w -> w.visible = !page.equals("shikigami") && !page.equals("achievements") && !page.equals("transformations") && !page.equals("materials") && !page.equals("story"));',
        "hide standard buttons on story page"
    )
    old_tabs = '''        int tabX = left;
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Проф."), b -> setPage("profile")).bounds(tabX, top, 42, 20).build()); tabX += 44;
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Нав."), b -> setPage("technique")).bounds(tabX, top, 42, 20).build()); tabX += 44;
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Перс."), b -> setPage("character")).bounds(tabX, top, 42, 20).build()); tabX += 44;
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Зад."), b -> setPage("quests")).bounds(tabX, top, 42, 20).build()); tabX += 44;
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Дост."), b -> setPage("achievements")).bounds(tabX, top, 46, 20).build()); tabX += 48;
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Дом."), b -> setPage("domains")).bounds(tabX, top, 42, 20).build()); tabX += 44;
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Сикиг."), b -> setPage("shikigami")).bounds(tabX, top, 50, 20).build()); tabX += 52;
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Формы"), b -> setPage("transformations")).bounds(tabX, top, 50, 20).build()); tabX += 52;
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Мат."), b -> setPage("materials")).bounds(tabX, top, 42, 20).build());
'''
    new_tabs = '''        int tabX = left;
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Проф"), b -> setPage("profile")).bounds(tabX, top, 38, 20).build()); tabX += 39;
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Нав"), b -> setPage("technique")).bounds(tabX, top, 34, 20).build()); tabX += 35;
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Перс"), b -> setPage("character")).bounds(tabX, top, 38, 20).build()); tabX += 39;
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Зад"), b -> setPage("quests")).bounds(tabX, top, 34, 20).build()); tabX += 35;
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Дост"), b -> setPage("achievements")).bounds(tabX, top, 38, 20).build()); tabX += 39;
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Дом"), b -> setPage("domains")).bounds(tabX, top, 34, 20).build()); tabX += 35;
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Сики"), b -> setPage("shikigami")).bounds(tabX, top, 36, 20).build()); tabX += 37;
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Форм"), b -> setPage("transformations")).bounds(tabX, top, 38, 20).build()); tabX += 39;
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Мат"), b -> setPage("materials")).bounds(tabX, top, 34, 20).build()); tabX += 35;
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Сюж"), b -> setPage("story")).bounds(tabX, top, 38, 20).build());
'''
    screen = once(screen, old_tabs, new_tabs, "compact B-menu tabs with story")
    story_case = '''            case "story" -> {
                line(g, "СЮЖЕТНАЯ КАМПАНИЯ · ПРОЛОГ", left, y, 0xFFB88CFF); y += 22;
                line(g, "Глава " + ClientSorcererData.storyChapter + "/" + ClientSorcererData.storyTotal, left, y, 0xFFFFD98A); y += 22;
                line(g, ClientSorcererData.storyTitle, left, y, 0xFFFFFFFF); y += 24;
                var briefingLines = font.split(Component.literal(ClientSorcererData.storyBriefing), 410);
                for (int i = 0; i < Math.min(briefingLines.size(), 4); i++) {
                    g.drawString(font, briefingLines.get(i), left, y, 0xFFB7B7C7, true); y += 12;
                }
                y += 8;
                line(g, "Цель: " + ClientSorcererData.storyEvent, left, y, 0xFF80D9FF); y += 20;
                line(g, ClientSorcererData.storyComplete ? "Все главы пролога завершены." :
                        ("Прогресс: " + ClientSorcererData.storyProgress + "/" + ClientSorcererData.storyTarget),
                        left, y, ClientSorcererData.storyComplete ? 0xFF8CFFB0 : 0xFFFFFFFF); y += 22;
                line(g, "Награды выдаются автоматически при завершении главы.", left, y, 0xFFB7B7C7);
            }
'''
    screen = once(screen, '            case "materials" -> {', story_case + '            case "materials" -> {', "story page renderer")
    screen_path.write_text(screen, encoding="utf-8")

    docs = root / "docs/STAGE30_STORY_CAMPAIGN_PROLOGUE_RU.md"
    docs.write_text("""# Stage 30 — сюжетная кампания: Пролог

## Содержание
Добавлена постоянная последовательная цепочка из 12 сюжетных глав. Прогресс хранится в существующем сериализуемом профиле игрока, поэтому не требует отдельной базы или сброса старых миров.

Главы охватывают знакомство с NPC, изгнание проклятий, применение техник, городскую операцию, контакты, парирование, усиление угрозы, восстановление CE, домен и бой с враждебными магами. Задачи используют реальные игровые счётчики — отдельные фальшивые цели и автоматический спавн не создаются.

## Награды и интерфейс
- Каждая завершённая глава выдаёт опыт грейда и репутацию Токио.
- Следующая глава открывается автоматически; излишек прогресса не переносится через главы.
- В B-терминале добавлена вкладка «Сюж.» с главой, описанием, целью и текущим прогрессом.
- Сюжетная кампания независима от трёх параллельных контрактов.

## Этап 2
Проверить синхронизацию в мультиплеере, сохранение прогресса после перезапуска, переходы глав при больших приращениях счётчиков, выдачу наград и размещение вкладок на разных разрешениях. Сборка и тесты не запускались в Этапе 1.
""", encoding="utf-8")

    status = root / "docs/IMPLEMENTATION_STATUS.md"
    text = status.read_text(encoding="utf-8")
    if "Stage 30" not in text:
        text += "\n\n## Stage 30 — сюжетная кампания: Пролог\n\n- Добавлена последовательная кампания из 12 глав на существующих игровых событиях; прогресс сохраняется в attachment игрока.\n- Завершение главы выдаёт опыт грейда и репутацию; следующая глава открывается автоматически.\n- В B-терминал добавлена вкладка «Сюж.» с текущей задачей и прогрессом.\n- Сборка, игровые проверки и мультиплеер намеренно отложены на Этап 2.\n"
        status_path = root / "docs/IMPLEMENTATION_STATUS.md"
        status_path.write_text(text, encoding="utf-8")

    required = [service_path, achievement_path, sync_path, client_path, screen_path, docs]
    missing = [str(p.relative_to(root)) for p in required if not p.is_file()]
    if missing:
        raise FileNotFoundError("Stage 30 files missing: " + ", ".join(missing))
    print("Stage 30 applied: 12-chapter persistent story campaign and B-menu page.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
