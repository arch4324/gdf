#!/usr/bin/env python3
"""JUJUTSU CRAFT Stages 43–49: story, titles, NPC bonds, and character dossier."""
from pathlib import Path
import sys

def replace_once(path: Path, old: str, new: str, label: str) -> None:
    text = path.read_text(encoding="utf-8")
    count = text.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected exactly one anchor, found {count}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")

def write_doc(root: Path, name: str, body: str) -> None:
    path = root / "docs" / name
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(body, encoding="utf-8")

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: apply_stages43_49.py <project-root>", file=sys.stderr)
        return 2
    root = Path(sys.argv[1]).resolve()
    java = root / "src/main/java/ru/jujutsucraft"

    # Stage 43 — continue the sequential campaign through chapter 36.
    story = java / "quests/StoryCampaignService.java"
    missions = '''
        new Mission("shibuya_aftershock", "Глава 25 — Последствия Сибуи",
            "Изгони ещё шестьдесят проклятий. Город постепенно возвращается к жизни.",
            "curse_kills", 60, 520, 20),
        new Mission("trusted_network", "Глава 26 — Надёжные связи",
            "Взаимодействуй с NPC ещё 150 раз. Собери сведения для следующей операции.",
            "npc_interactions", 150, 500, 20),
        new Mission("domain_refinement", "Глава 27 — Точность барьера",
            "Активируй домен ещё пятнадцать раз и изучи его ограничения.",
            "domains_used", 15, 650, 22),
        new Mission("perfect_reading", "Глава 28 — Чтение намерений",
            "Успешно парируй ещё сорок атак.",
            "successful_parries", 40, 560, 18),
        new Mission("shikigami_partnership", "Глава 29 — Верные сикигами",
            "Успешно призови сикигами ещё сорок раз.",
            "shikigami_summons", 40, 600, 20),
        new Mission("technique_archive", "Глава 30 — Архив техник",
            "Примени ещё двести навыков техники.",
            "total_casts", 200, 620, 20),
        new Mission("school_conflict", "Глава 31 — Разногласия школ",
            "Победи ещё тридцать враждебных магов.",
            "sorcerer_kills", 30, 700, 25),
        new Mission("shibuya_routes", "Глава 32 — Маршруты города",
            "Выполни ещё сто рывков, исследуя безопасные пути между районами.",
            "dash_count", 100, 500, 18),
        new Mission("energy_discipline", "Глава 33 — Дисциплина энергии",
            "Восстанови ещё 5000 единиц проклятой энергии.",
            "ce_regenerated", 5000, 620, 22),
        new Mission("faction_cooperation", "Глава 34 — Сотрудничество",
            "Получи ещё 150 очков репутации за игровые события.",
            "reputation_earned", 150, 650, 25),
        new Mission("district_defender", "Глава 35 — Защитник района",
            "Победи ещё двести противников.",
            "total_kills", 200, 800, 28),
        new Mission("long_watch", "Глава 36 — Долгое дежурство",
            "Проведи в мире ещё 360 минут. Эта глава завершает текущую сюжетную арку.",
            "playtime_minutes", 360, 1000, 35)
'''
    story_text = story.read_text(encoding="utf-8")
    if 'new Mission("shibuya_aftershock"' not in story_text:
        if story_text.count("new Mission(") != 24:
            raise RuntimeError(f"Stage 43: expected 24 existing missions, found {story_text.count('new Mission(')}")
        closing = story_text.rfind("\\n    );")
        if closing < 0:
            raise RuntimeError("Stage 43: campaign list closing marker not found")
        prefix = story_text[:closing].rstrip()
        if not prefix.endswith(")"):
            raise RuntimeError("Stage 43: final existing mission is malformed")
        story_text = prefix + ",\\n" + missions.strip("\\n") + story_text[closing:]
        story.write_text(story_text, encoding="utf-8")
    # Stage 44 — titles are derived from persistent profile progress, not combat buffs.
    title_service = java / "progression/PlayerTitleService.java"
    title_service.parent.mkdir(parents=True, exist_ok=True)
    title_service.write_text(r'''package ru.jujutsucraft.progression;
import ru.jujutsucraft.data.SorcererData;
/** Cosmetic profile titles derived from persistent progress; no gameplay power is granted. */
public final class PlayerTitleService {
    private PlayerTitleService() {}
    public static String title(SorcererData data) {
        if (data.stat("story_chapters_completed") >= 36) return "Легенда Сибуи";
        if (data.stat("domain_clash_wins") >= 25) return "Арбитр доменов";
        if (data.stat("domains_used") >= 50) return "Мастер барьеров";
        if (data.stat("shikigami_summons") >= 100) return "Повелитель сикигами";
        if (data.stat("npc_interactions") >= 100) return "Надёжный союзник";
        if (data.stat("total_kills") >= 250) return "Защитник района";
        return "Начинающий маг";
    }
}
''', encoding="utf-8")

    sync = java / "network/PlayerSync.java"
    replace_once(sync,
        '        tag.putInt("ce", d.cursedEnergy());',
        '        tag.putInt("ce", d.cursedEnergy());\n'
        '        tag.putString("player_title", ru.jujutsucraft.progression.PlayerTitleService.title(d));',
        "Stage 44 title sync")
    client = java / "client/ClientSorcererData.java"
    replace_once(client,
        '    public static int fieldOperationProgress, fieldOperationTarget;',
        '    public static int fieldOperationProgress, fieldOperationTarget;\n'
        '    public static String playerTitle = "Начинающий маг";',
        "Stage 44 client title field")
    replace_once(client,
        '        fieldOperationTarget = tag.getInt("field_operation_target");',
        '        fieldOperationTarget = tag.getInt("field_operation_target");\n'
        '        playerTitle = tag.getString("player_title");',
        "Stage 44 client title parser")
    screen = java / "client/SorcererTerminalScreen.java"
    replace_once(screen,
        '                line(g, "Ранг отражает известность персонажа среди выбранной фракции.", left, y, 0xFFB7B7C7);',
        '                line(g, "Ранг отражает известность персонажа среди выбранной фракции.", left, y, 0xFFB7B7C7); y += 16;\n'
        '                line(g, "Титул: " + ClientSorcererData.playerTitle, left, y, 0xFFFFD98A);',
        "Stage 44 B-menu title display")

    # Stage 45 — higher NPC relationship milestones.
    npc = java / "entities/SorcererNpc.java"
    replace_once(npc,
        '            if (previousTrust > -3 && nextTrust <= -3)\n'
        '                ru.jujutsucraft.achievements.AchievementService.unlock(serverPlayer, "npc_hostile_3");',
        '            if (previousTrust > -3 && nextTrust <= -3)\n'
        '                ru.jujutsucraft.achievements.AchievementService.unlock(serverPlayer, "npc_hostile_3");\n'
        '            if (previousTrust < 8 && nextTrust >= 8)\n'
        '                ru.jujutsucraft.achievements.AchievementService.unlock(serverPlayer, "npc_trust_8");\n'
        '            if (previousTrust > -6 && nextTrust <= -6)\n'
        '                ru.jujutsucraft.achievements.AchievementService.unlock(serverPlayer, "npc_hostile_6");\n'
        '            if (previousTrust > -8 && nextTrust <= -8)\n'
        '                ru.jujutsucraft.achievements.AchievementService.unlock(serverPlayer, "npc_hostile_8");',
        "Stage 45 NPC trust milestones")
    achievements = java / "achievements/AchievementService.java"
    replace_once(achievements,
        '                new Definition("npc_hostile_3", "Старая обида", "Опусти доверие одного NPC до -3."),',
        '                new Definition("npc_hostile_3", "Старая обида", "Опусти доверие одного NPC до -3."),\n'
        '                new Definition("npc_trust_8", "Полное доверие", "Достигни максимального доверия одного NPC."),\n'
        '                new Definition("npc_hostile_6", "Непримиримость", "Опусти доверие одного NPC до -6."),\n'
        '                new Definition("npc_hostile_8", "Разрыв отношений", "Достигни минимального доверия одного NPC."),',
        "Stage 45 NPC relationship achievements")
    achievement_text = achievements.read_text(encoding="utf-8")
    if "out.size() != 200" in achievement_text:
        achievement_text = achievement_text.replace("out.size() != 200", "out.size() != 203", 1)
        achievements.write_text(achievement_text, encoding="utf-8")

    # Stage 46 — add Choso to the existing discovery dossier.
    codex = java / "codex/CursedCodexService.java"
    replace_once(codex,
        '"yuji", "megumi", "gojo", "mahito", "jogo", "hanami", "dagon", "finger_curse",',
        '"yuji", "megumi", "gojo", "mahito", "jogo", "hanami", "dagon", "choso", "finger_curse",',
        "Stage 46 Choso dossier catalogue")
    replace_once(codex,
        '            case "dagon" -> "Дагон";',
        '            case "dagon" -> "Дагон";\n'
        '            case "choso" -> "Чосо";',
        "Stage 46 Choso dossier name")

    # Stage 47 — award story milestones without resetting old saves.
    replace_once(story,
        '        player.setData(ModAttachments.SORCERER_DATA, next);\n'
        '        player.sendSystemMessage(Component.literal("§d✦ Сюжетная глава завершена: §f" + mission.title()));',
        '        player.setData(ModAttachments.SORCERER_DATA, next);\n'
        '        int completedChapters = index(data) + 1;\n'
        '        if (completedChapters == 12) ru.jujutsucraft.achievements.AchievementService.unlock(player, "story_arc_12");\n'
        '        if (completedChapters == 24) ru.jujutsucraft.achievements.AchievementService.unlock(player, "story_arc_24");\n'
        '        if (completedChapters == 36) ru.jujutsucraft.achievements.AchievementService.unlock(player, "story_arc_36");\n'
        '        player.sendSystemMessage(Component.literal("§d✦ Сюжетная глава завершена: §f" + mission.title()));',
        "Stage 47 story milestone rewards")
    replace_once(achievements,
        '                new Definition("npc_hostile_8", "Разрыв отношений", "Достигни минимального доверия одного NPC."),',
        '                new Definition("npc_hostile_8", "Разрыв отношений", "Достигни минимального доверия одного NPC."),\n'
        '                new Definition("story_arc_12", "Первая большая арка", "Заверши первые 12 сюжетных глав."),\n'
        '                new Definition("story_arc_24", "Хроники Сибуи", "Заверши 24 сюжетные главы."),\n'
        '                new Definition("story_arc_36", "Легенда Сибуи", "Заверши 36 сюжетных глав."),',
        "Stage 47 story achievements")
    achievement_text = achievements.read_text(encoding="utf-8")
    if "out.size() != 203" in achievement_text:
        achievements.write_text(achievement_text.replace("out.size() != 203", "out.size() != 206", 1), encoding="utf-8")

    # Stage 48 — keep the new chapter count visible through the existing campaign readout.
    replace_once(story,
        '    public static int totalMissions() { return MISSIONS.size(); }',
        '    public static int totalMissions() { return MISSIONS.size(); }\n'
        '    public static String arcLabel() { return "Сюжетная арка: 36 глав"; }',
        "Stage 48 campaign arc label")

    docs = {
      "STAGE43_STORY_CAMPAIGN_CHAPTERS_25_36_RU.md": "# Stage 43 — сюжетные главы 25–36\n\nКампания расширена до 36 последовательных глав. Новые главы используют существующие игровые счётчики: победы, домены, сикигами, парирования, взаимодействия с NPC, CE и репутацию. Старый индекс прохождения не сбрасывается.\n",
      "STAGE44_PLAYER_TITLES_RU.md": "# Stage 44 — титулы игрока\n\nДобавлены косметические титулы, вычисляемые из сохранённого прогресса. Титулы не дают боевых преимуществ и отображаются в B-терминале.\n",
      "STAGE45_NPC_RELATIONSHIP_MILESTONES_RU.md": "# Stage 45 — уровни отношений с NPC\n\nДобавлены достижения за максимальное доверие и глубокую враждебность. Пороги используют существующую персональную память NPC; новые значения не меняют её диапазон.\n",
      "STAGE46_CHARACTER_DOSSIERS_RU.md": "# Stage 46 — досье персонажей\n\nВ существующий кодекс добавлена запись Чосо. Она открывается при первой реальной встрече с соответствующим NPC и не создаётся автоматически.\n",
      "STAGE47_STORY_ACHIEVEMENTS_RU.md": "# Stage 47 — достижения сюжетных арок\n\nНаграды выдаются за завершение 12, 24 и 36 глав. Старые достижения и прогресс профиля сохраняются.\n",
      "STAGE48_CAMPAIGN_ARC_STATUS_RU.md": "# Stage 48 — статус сюжетной арки\n\nДобавлена единая подпись текущей арки для интерфейсных и диагностических экранов. Полная проверка отображения остаётся на Этапе 2.\n",
      "STAGE49_SOURCE_HANDOFF_RU.md": "# Stage 49 — контроль исходного этапа\n\nЭтап 1 остаётся source-only: новые системы добавлены в исходники, но сборка Gradle, запуск Minecraft, сохранение мира, мультиплеер, баланс и FPS проверяются на Этапе 2. Не считать неподтверждённые runtime-сценарии пройденными.\n"
    }
    for name, body in docs.items():
        write_doc(root, name, body)
    status = root / "docs/IMPLEMENTATION_STATUS.md"
    current = status.read_text(encoding="utf-8")
    if "Stages 43–49" not in current:
        current += "\n\n## Stages 43–49 — campaign and identity expansion\n\n- Story campaign extended through chapter 36 without resetting existing completion.\n- Cosmetic player titles are derived from persistent milestones and shown in the B-terminal.\n- NPC relationship milestones add three achievements using the existing trust range.\n- Choso is included in the discovery dossier and unlocks through a real NPC interaction.\n- Story arc achievements are granted at 12, 24, and 36 completed chapters.\n- Source-only integration; compilation and Minecraft runtime checks remain Stage 2.\n"
        status.write_text(current, encoding="utf-8")
    print("Stages 43–49 applied: story 36, player titles, NPC milestones, Choso dossier, story achievements.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
