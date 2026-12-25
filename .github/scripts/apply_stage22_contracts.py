#!/usr/bin/env python3
"""Stage 22 — expand the contract board to 50 playable, tracked contracts."""
from __future__ import annotations
import json, re, sys
from pathlib import Path

QUESTS = json.loads(r'''[["curse_sweep","Зачистка проклятий","Победи 5 противников любого типа.","total_kills",5,75,"reputation_tokyo",5,1],["ce_training","Контроль CE","Примени 10 навыков техники.","total_casts",10,65,"reputation_tokyo",3,0],["domain_practice","Практика домена","Активируй домен один раз.","domains_used",1,100,"reputation_kyoto",5,1],["curse_hunt","Охота на проклятых","Победи 3 проклятых существа.","curse_kills",3,120,"reputation_tokyo",8,2],["sorcerer_duel","Дуэль двух школ","Победи 2 враждебных мага-NPC.","sorcerer_kills",2,110,"reputation_kyoto",8,1],["field_operations","Полевые операции","Победи 8 противников любого типа.","total_kills",8,130,"reputation_tokyo",6,2],["technique_drill","Тренировка техники","Примени 20 навыков.","total_casts",20,140,"reputation_kyoto",6,2],["curse_pressure","Сдерживание угрозы","Победи 6 проклятых существ.","curse_kills",6,180,"reputation_curses",10,3],["domain_mastery","Контроль барьера","Активируй домен дважды.","domains_used",2,180,"reputation_kyoto",10,3],["night_watch","Ночная тревога","Победи 4 противника любого типа.","total_kills",4,90,"reputation_tokyo",4,1],["curse_cluster","Гнездо проклятий","Победи 4 проклятых существа.","curse_kills",4,145,"reputation_curses",7,2],["rival_school","Соперничество школ","Победи 3 враждебных мага-NPC.","sorcerer_kills",3,155,"reputation_kyoto",9,2],["focused_training","Точная настройка","Примени 12 навыков техники.","total_casts",12,95,"reputation_tokyo",5,1],["barrier_research","Исследование барьера","Активируй домен трижды.","domains_used",3,210,"reputation_kyoto",12,3],["street_cleanup","Чистые улицы","Победи 10 противников любого типа.","total_kills",10,165,"reputation_tokyo",8,2],["spirit_hunter","Охотник на духов","Победи 8 проклятых существ.","curse_kills",8,220,"reputation_curses",13,4],["school_challenge","Полевой контракт школы","Победи 5 враждебных магов-NPC.","sorcerer_kills",5,230,"reputation_kyoto",14,4],["ce_discipline","Дисциплина CE","Примени 30 навыков техники.","total_casts",30,200,"reputation_tokyo",10,3],["domain_specialist","Специалист доменов","Активируй домен пять раз.","domains_used",5,300,"reputation_kyoto",18,5],["field_veteran","Полевой ветеран","Победи 15 противников любого типа.","total_kills",15,240,"reputation_tokyo",12,4],["steady_guard","Надёжная защита","Успешно парируй 5 атак.","successful_parries",5,90,"reputation_tokyo",5,1],["reading_enemy","Чтение противника","Успешно парируй 20 атак.","successful_parries",20,190,"reputation_kyoto",10,2],["close_quarters","Ближний бой","Попади по противникам 75 раз обычными атаками.","melee_attacks",75,110,"reputation_tokyo",6,1],["iron_fists","Стальные кулаки","Попади по противникам 250 раз обычными атаками.","melee_attacks",250,260,"reputation_kyoto",14,3],["quick_step","Быстрый шаг","Выполни 25 рывков.","dash_count",25,90,"reputation_tokyo",5,1],["shibuya_runner","Манёвр Сибуи","Выполни 100 рывков.","dash_count",100,210,"reputation_tokyo",12,3],["ce_recovery","Восстановление резерва","Восстанови суммарно 250 единиц CE.","ce_regenerated",250,100,"reputation_tokyo",6,1],["ce_wellspring","Глубокий источник","Восстанови суммарно 1000 единиц CE.","ce_regenerated",1000,220,"reputation_kyoto",12,3],["ce_output","Управляемый расход","Потрать 250 единиц CE на способности.","ce_spent",250,105,"reputation_tokyo",6,1],["maximum_output","Предельная нагрузка","Потрать 1000 единиц CE на способности.","ce_spent",1000,240,"reputation_kyoto",14,3],["first_shikigami","Первый сикигами","Призыви сикигами 3 раза.","shikigami_summons",3,125,"reputation_tokyo",7,2],["shikigami_handler","Командир сикигами","Призыви сикигами 10 раз.","shikigami_summons",10,270,"reputation_kyoto",15,4],["mahoraga_taming","Ритуал усмирения","Заверши ритуал Махораги один раз.","mahoraga_rituals",1,250,"reputation_curses",12,4],["ritual_expert","Опыт ритуалов","Заверши 3 ритуала Махораги.","mahoraga_rituals",3,420,"reputation_curses",20,6],["tool_bearer","Орудие мага","Экипируй проклятый инструмент 2 раза.","tool_equip_count",2,100,"reputation_tokyo",6,1],["tool_collector","Арсенал","Экипируй проклятый инструмент 8 раз.","tool_equip_count",8,230,"reputation_kyoto",13,3],["first_contact","Первый контакт","Взаимодействуй с NPC 10 раз.","npc_interactions",10,90,"reputation_tokyo",5,1],["city_network","Связи города","Взаимодействуй с NPC 30 раз.","npc_interactions",30,190,"reputation_tokyo",10,2],["new_path","Новый путь","Смени персонажа или активную форму 3 раза.","character_changes",3,110,"reputation_kyoto",6,1],["many_paths","Несколько воплощений","Смени персонажа или активную форму 10 раз.","character_changes",10,240,"reputation_kyoto",12,3],["earned_trust","Заслуженное доверие","Получи 25 единиц репутации за выполненные поручения.","reputation_earned",25,140,"reputation_tokyo",8,2],["trusted_sorcerer","Надёжный союзник","Получи 100 единиц репутации.","reputation_earned",100,290,"reputation_kyoto",16,4],["watchful_presence","Наблюдатель","Проведи в мире суммарно 30 минут.","playtime_minutes",30,130,"reputation_tokyo",7,1],["city_guardian","Страж города","Проведи в мире суммарно 120 минут.","playtime_minutes",120,310,"reputation_kyoto",18,4],["veteran_casting","Мастер приёмов","Примени 75 навыков техники.","total_casts",75,320,"reputation_tokyo",16,4],["special_hunter","Особый охотник","Победи 15 проклятых существ.","curse_kills",15,360,"reputation_curses",20,5],["sorcerer_hunter","Противник магов","Победи 10 враждебных магов-NPC.","sorcerer_kills",10,390,"reputation_kyoto",22,5],["barrier_commander","Командир барьеров","Активируй домен 10 раз.","domains_used",10,480,"reputation_kyoto",28,7],["combat_endurance","Боевая выносливость","Нанеси 500 обычных ударов по противникам.","melee_attacks",500,420,"reputation_tokyo",24,6],["ce_reservoir","Безупречный контроль CE","Восстанови 2500 единиц CE за всё время.","ce_regenerated",2500,500,"reputation_kyoto",30,8]]''')

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: apply_stage22_contracts.py <project-root>", file=sys.stderr)
        return 2
    root = Path(sys.argv[1]).resolve()
    quest_file = root / "src/main/java/ru/jujutsucraft/quests/QuestService.java"
    achievement_file = root / "src/main/java/ru/jujutsucraft/achievements/AchievementService.java"
    screen_file = root / "src/main/java/ru/jujutsucraft/client/SorcererTerminalScreen.java"
    catalog_file = root / "docs/catalogs/quest_catalog_50.json"
    docs_file = root / "docs/STAGE22_50_PLAYABLE_CONTRACTS_RU.md"
    for path in (quest_file, achievement_file, screen_file, catalog_file):
        if not path.is_file():
            raise FileNotFoundError(path)

    qsrc = quest_file.read_text(encoding="utf-8")
    entries = []
    for q in QUESTS:
        qid, title, description, event, target, xp, rep, rep_value, tokens = q
        esc = lambda s: str(s).replace("\\", "\\\\").replace('"', '\\"')
        entries.append(
            f'        new QuestDefinition("{esc(qid)}", "{esc(title)}", "{esc(description)}", '
            f'"{event}", {target}, {xp}, "{rep}", {rep_value}, {tokens})'
        )
    block = "    private static final List<QuestDefinition> QUESTS = List.of(\n" + ",\n".join(entries) + "\n    );"
    qsrc, count = re.subn(
        r"    private static final List<QuestDefinition> QUESTS = List\.of\(.*?\n    \);",
        lambda _: block, qsrc, count=1, flags=re.S
    )
    if count != 1:
        raise RuntimeError("Could not replace the live QuestService contract catalogue.")

    marker = '    public static void onDomainUse(ServerPlayer player) { progress(player, "domain"); }'
    if "onTrackedProgress(ServerPlayer player" not in qsrc:
        if marker not in qsrc:
            raise RuntimeError("QuestService event callback anchor not found.")
        qsrc = qsrc.replace(marker, marker + """

    /** Achievement counters are the single source of truth for contract objective progress. */
    public static void onTrackedProgress(ServerPlayer player, String progressKey, int amount) {
        if (amount > 0) progress(player, progressKey, amount);
    }
""")
    method_anchor = '    private static void progress(ServerPlayer player, String eventType) {'
    if "private static void progress(ServerPlayer player, String eventType, int amount)" not in qsrc:
        if method_anchor not in qsrc:
            raise RuntimeError("QuestService progress method anchor not found.")
        qsrc = qsrc.replace(method_anchor, method_anchor + """
        progress(player, eventType, 1);
    }

    private static void progress(ServerPlayer player, String eventType, int amount) {""", 1)
    old_increment = 'int progress = d.stat("quest_progress") + 1;'
    if old_increment in qsrc:
        qsrc = qsrc.replace(old_increment, 'int progress = (int) Math.min(q.target(), (long) d.stat("quest_progress") + amount);', 1)
    elif 'd.stat("quest_progress") + amount' not in qsrc:
        raise RuntimeError("QuestService progress increment anchor not found.")
    quest_file.write_text(qsrc, encoding="utf-8")

    asrc = achievement_file.read_text(encoding="utf-8")
    imp = "import ru.jujutsucraft.quests.QuestService;"
    if imp not in asrc:
        package_match = re.search(r"package [^;]+;", asrc)
        if not package_match:
            raise RuntimeError("AchievementService package declaration not found.")
        asrc = asrc.replace(package_match.group(0), package_match.group(0) + "\n\n" + imp, 1)
    if "QuestService.onTrackedProgress(player, progressKey, amount);" not in asrc:
        needle = "if (!unlocked.isEmpty()) PlayerSync.sync(player);"
        idx = asrc.find(needle)
        if idx < 0:
            raise RuntimeError("AchievementService sync anchor not found.")
        idx += len(needle)
        asrc = asrc[:idx] + "\n        QuestService.onTrackedProgress(player, progressKey, amount);" + asrc[idx:]
    achievement_file.write_text(asrc, encoding="utf-8")

    cat = {
        "version": "1.1-stage22",
        "count": len(QUESTS),
        "note": "Все 50 контрактов подключены к постоянным счётчикам прогресса. Экзамены и школьные испытания не используются.",
        "progression": "one_active_contract",
        "quests": [
            {
                "id": q[0], "name": q[1], "type": "contract", "description": q[2],
                "progress_key": q[3], "target": q[4], "reward_xp": q[5],
                "reputation_key": q[6], "reputation": q[7],
                "cursed_tool_tokens": q[8], "implemented": True
            } for q in QUESTS
        ]
    }
    catalog_file.write_text(json.dumps(cat, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    scr = screen_file.read_text(encoding="utf-8")
    scr = scr.replace('line(g, "ЗАДАНИЯ", left, y, 0xFFB88CFF);', 'line(g, "КОНТРАКТЫ · ПУЛ 50", left, y, 0xFFB88CFF);')
    scr = scr.replace('line(g, "ДОСКА ПРЕДЛОЖЕНИЙ", left, y, 0xFFFFD98A);', 'line(g, "ДОСКА ПРЕДЛОЖЕНИЙ · ЦИКЛИЧЕСКИЙ / СЛУЧАЙНЫЙ ВЫБОР", left, y, 0xFFFFD98A);')
    screen_file.write_text(scr, encoding="utf-8")

    docs_file.write_text("""# Stage 22 — 50 полноценных контрактов

## Что реализовано
- Рабочий пул QuestService расширен до 50 уникальных контрактов с описанием, целью, опытом, репутацией и печатями инструмента.
- Цели привязаны к постоянным счётчикам: убийства, изгнание проклятий, победы над враждебными магами, применения техник, домены, парирования, обычные удары, рывки, расход/восстановление CE, сикигами, ритуалы Махораги, инструменты, NPC, смены персонажа/формы, репутация и время в мире.
- AchievementService после сохранения счётчика передаёт прогресс в QuestService. Это единый маршрут, предотвращающий рассинхронизацию и перезапись обновлённых attachment старыми данными.
- Суммовые события используют размер приращения; прогресс ограничивается целью контракта.
- Сохранены ID первых 20 контрактов, чтобы уже выбранные контракты в существующих мирах не потеряли ссылку.
- «Экзамен школы» и «Испытание школы» заменены обычными полевыми контрактами.

## Ограничения
Одновременно активен один контракт — сохранена исходная модель attachment. Доска предложений выбирает из всего пула 50 контрактов.

## Этап 2
Компиляция, игровые проверки, мультиплеер, баланс, анимации и FPS оставлены Этапу 2.
""", encoding="utf-8")

    if len(QUESTS) != 50 or "new QuestDefinition(" not in qsrc or qsrc.count("new QuestDefinition(") != 50:
        raise RuntimeError("Stage 22 live catalogue must contain exactly 50 entries.")
    if "QuestService.onTrackedProgress(player, progressKey, amount);" not in asrc:
        raise RuntimeError("Stage 22 tracked-progress bridge is missing.")
    if "Экзамен школы" in qsrc or "Испытание школы" in qsrc:
        raise RuntimeError("Forbidden school exam wording remains in live QuestService.")
    print("Stage 22 applied: 50 live contracts, 50 JSON records, tracked progression bridge, no school exams.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
