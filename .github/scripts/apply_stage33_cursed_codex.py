#!/usr/bin/env python3
"""Stage 33 — persistent Cursed Codex for techniques, NPCs and shikigami."""
from pathlib import Path
import sys

def replace_once(path: Path, old: str, new: str, label: str) -> None:
    text = path.read_text(encoding="utf-8")
    if text.count(old) != 1:
        raise RuntimeError(f"{label}: expected exactly one anchor, found {text.count(old)}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: apply_stage33_cursed_codex.py <project-root>", file=sys.stderr)
        return 2
    root = Path(sys.argv[1]).resolve()
    java = root / "src/main/java/ru/jujutsucraft"

    codex = java / "codex/CursedCodexService.java"
    codex.parent.mkdir(parents=True, exist_ok=True)
    codex.write_text(r'''package ru.jujutsucraft.codex;

import java.util.List;
import java.util.ArrayList;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import ru.jujutsucraft.data.ModAttachments;
import ru.jujutsucraft.data.SorcererData;
import ru.jujutsucraft.network.PlayerSync;
import ru.jujutsucraft.progression.TechniqueDefinition;
import ru.jujutsucraft.progression.TechniquePool;

/** Persistent discovery journal. Entries unlock only from real player interactions and events. */
public final class CursedCodexService {
    private static final List<String> NPC_IDS = List.of(
        "yuji", "megumi", "gojo", "mahito", "jogo", "hanami", "dagon", "finger_curse",
        "tool_vendor", "contract_board", "civilian_worker", "civilian_student",
        "civilian_shopkeeper", "sorcerer_student", "sorcerer_teacher", "independent_sorcerer"
    );
    private static final List<String> SHIKIGAMI_IDS = List.of(
        "divine_dog", "nue", "toad", "great_serpent", "max_elephant", "rabbit_escape", "mahoraga"
    );
    private CursedCodexService() {}

    public static int totalEntries() { return TechniquePool.all().size() + NPC_IDS.size() + SHIKIGAMI_IDS.size() + 5; }

    private static void discover(ServerPlayer player, String key, String title, String category) {
        SorcererData data = player.getData(ModAttachments.SORCERER_DATA);
        if (data.stat(key) != 0) return;
        SorcererData next = data.withStat(key, 1).addStat("codex_entries", 1);
        player.setData(ModAttachments.SORCERER_DATA, next);
        player.sendSystemMessage(Component.literal("§d✦ Кодекс пополнен §7[" + category + "]: §f" + title));
        PlayerSync.sync(player);
    }

    public static void discoverTechnique(ServerPlayer player, String id) {
        TechniqueDefinition technique = TechniquePool.find(id);
        if (technique != null) discover(player, "codex_technique_" + id, technique.displayName(), "ТЕХНИКА");
    }

    public static void discoverNpc(ServerPlayer player, String id) {
        if (!NPC_IDS.contains(id)) return;
        String title = switch (id) {
            case "yuji" -> "Юдзи Итадори";
            case "megumi" -> "Мегуми Фушигуро";
            case "gojo" -> "Сатору Годжо";
            case "mahito" -> "Махито";
            case "jogo" -> "Дзёго";
            case "hanami" -> "Ханами";
            case "dagon" -> "Дагон";
            case "finger_curse" -> "Проклятие пальца";
            case "tool_vendor" -> "Торговец инструментами";
            case "contract_board" -> "Доска контрактов";
            case "civilian_worker" -> "Рабочий";
            case "civilian_student" -> "Студент";
            case "civilian_shopkeeper" -> "Продавец";
            case "sorcerer_student" -> "Ученик магов";
            case "sorcerer_teacher" -> "Преподаватель";
            default -> "Независимый маг";
        };
        discover(player, "codex_npc_" + id, title, "ВСТРЕЧА");
    }

    public static void discoverBoss(ServerPlayer player, String id) {
        if (List.of("mahito", "jogo", "hanami", "dagon", "finger_curse").contains(id))
            discover(player, "codex_boss_" + id, "Побеждён: " + id.replace('_', ' '), "БОСС");
    }

    public static void discoverShikigami(ServerPlayer player, String id) {
        if (!SHIKIGAMI_IDS.contains(id)) return;
        String title = ru.jujutsucraft.entities.ShikigamiService.displayName(id);
        discover(player, "codex_shikigami_" + id, title, "СИКИГАМИ");
    }

    private static int count(SorcererData data, List<String> ids, String prefix) {
        int result = 0;
        for (String id : ids) if (data.stat(prefix + id) != 0) result++;
        return result;
    }

    public static int discoveredCount(SorcererData data) { return data.stat("codex_entries"); }

    public static String summary(SorcererData data) {
        int techniques = 0;
        List<String> recent = new ArrayList<>();
        for (TechniqueDefinition t : TechniquePool.all()) {
            if (data.stat("codex_technique_" + t.id()) != 0) {
                techniques++;
                if (recent.size() < 5) recent.add("§b• " + t.displayName());
            }
        }
        int npcs = count(data, NPC_IDS, "codex_npc_");
        int shikigami = count(data, SHIKIGAMI_IDS, "codex_shikigami_");
        int bosses = count(data, List.of("mahito", "jogo", "hanami", "dagon", "finger_curse"), "codex_boss_");
        StringBuilder out = new StringBuilder();
        out.append("Техники: ").append(techniques).append("/").append(TechniquePool.all().size())
           .append("\nВстречи: ").append(npcs).append("/").append(NPC_IDS.size())
           .append("\nБоссы: ").append(bosses).append("/5")
           .append("\nСикигами: ").append(shikigami).append("/").append(SHIKIGAMI_IDS.size());
        for (String line : recent) out.append("\n").append(line);
        return out.toString();
    }
}
''', encoding="utf-8")

    progression = java / "progression/ProgressionService.java"
    replace_once(progression,
        '        player.setData(ModAttachments.SORCERER_DATA, next);\n'
        '        if (newGrade.ordinal() >= Grade.GRADE_3.ordinal()) AchievementService.unlock(player, "grade_3");',
        '        player.setData(ModAttachments.SORCERER_DATA, next);\n'
        '        if (!data.techniqueAwakened() && next.techniqueAwakened())\n'
        '            ru.jujutsucraft.codex.CursedCodexService.discoverTechnique(player, next.techniqueId());\n'
        '        if (newGrade.ordinal() >= Grade.GRADE_3.ordinal()) AchievementService.unlock(player, "grade_3");',
        "discover awakened technique")
    npc = java / "entities/SorcererNpc.java"
    replace_once(npc,
        '                ru.jujutsucraft.achievements.AchievementService.addProgress(serverPlayer, "npc_interactions", 1);',
        '                ru.jujutsucraft.achievements.AchievementService.addProgress(serverPlayer, "npc_interactions", 1);\n'
        '                ru.jujutsucraft.codex.CursedCodexService.discoverNpc(serverPlayer, variantId());',
        "discover NPC on conversation")
    events = java / "events/GameEvents.java"
    replace_once(events,
        '                ru.jujutsucraft.reputation.ReputationService.onDefeat(player, npc);',
        '                ru.jujutsucraft.reputation.ReputationService.onDefeat(player, npc);\n'
        '                ru.jujutsucraft.codex.CursedCodexService.discoverBoss(player, npc.variantId());',
        "discover boss on defeat")
    shikigami = java / "entities/ShikigamiService.java"
    replace_once(shikigami,
        '        ru.jujutsucraft.achievements.AchievementService.addProgress(player, "shikigami_summons", 1);',
        '        ru.jujutsucraft.achievements.AchievementService.addProgress(player, "shikigami_summons", 1);\n'
        '        ru.jujutsucraft.codex.CursedCodexService.discoverShikigami(player, id);',
        "discover shikigami on summon")

    sync = java / "network/PlayerSync.java"
    replace_once(sync,
        '        tag.putInt("ce", d.cursedEnergy());',
        '        tag.putInt("ce", d.cursedEnergy());\n'
        '        tag.putInt("codex_count", ru.jujutsucraft.codex.CursedCodexService.discoveredCount(d));\n'
        '        tag.putInt("codex_total", ru.jujutsucraft.codex.CursedCodexService.totalEntries());\n'
        '        tag.putString("codex_summary", ru.jujutsucraft.codex.CursedCodexService.summary(d));',
        "sync codex summary")
    client = java / "client/ClientSorcererData.java"
    replace_once(client,
        '    public static int storyChapter, storyTotal, storyProgress, storyTarget;',
        '    public static int storyChapter, storyTotal, storyProgress, storyTarget;\n'
        '    public static int codexCount, codexTotal;\n'
        '    public static String codexSummary = "";',
        "client codex fields")
    replace_once(client,
        '        storyBriefing = tag.getString("story_briefing"); storyEvent = tag.getString("story_event");',
        '        storyBriefing = tag.getString("story_briefing"); storyEvent = tag.getString("story_event");\n'
        '        codexCount = tag.getInt("codex_count"); codexTotal = tag.getInt("codex_total");\n'
        '        codexSummary = tag.getString("codex_summary");',
        "client codex parser")
    screen = java / "client/SorcererTerminalScreen.java"
    replace_once(screen,
        ' && !page.equals("materials") && !page.equals("story"));',
        ' && !page.equals("materials") && !page.equals("story") && !page.equals("codex"));',
        "hide standard buttons on codex page")
    replace_once(screen,
        '        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Сюж"), b -> setPage("story")).bounds(tabX, top, 38, 20).build());',
        '        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Сюж"), b -> setPage("story")).bounds(tabX, top, 38, 20).build()); tabX += 39;\n'
        '        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Код"), b -> setPage("codex")).bounds(tabX, top, 34, 20).build());',
        "add codex tab")
    replace_once(screen,
        '            case "materials" -> {',
        '            case "codex" -> {\n'
        '                line(g, "ПРОКЛЯТЫЙ КОДЕКС", left, y, 0xFFB88CFF); y += 22;\n'
        '                line(g, "Открыто записей: " + ClientSorcererData.codexCount + "/" + ClientSorcererData.codexTotal, left, y, 0xFFFFD98A); y += 24;\n'
        '                String[] entries = ClientSorcererData.codexSummary.split("\\\\n");\n'
        '                for (int i = 0; i < Math.min(entries.length, 8); i++) { line(g, entries[i], left, y, 0xFFFFFFFF); y += 18; }\n'
        '                y += 8;\n'
        '                line(g, "Записи открываются при пробуждении техник, встречах, победах над боссами и призыве сикигами.", left, y, 0xFFB7B7C7);\n'
        '            }\n'
        '            case "materials" -> {',
        "codex page renderer")
    doc = root / "docs/STAGE33_CURSED_CODEX_RU.md"
    doc.write_text("""# Stage 33 — Проклятый кодекс

- Добавлен сохраняемый журнал открытий: техники, встречи с NPC, победы над боссами и призывы сикигами.
- Открытия происходят только после реальных игровых событий; повторные события не дублируют запись.
- В B-терминале добавлена вкладка «Код» с общим прогрессом и разбивкой по категориям.
- Каталог формируется из реального пула техник и зарегистрированных типов NPC/сикигами.
- Проверка сохранения, мультиплеера и интерфейса отложена на Этап 2.
""", encoding="utf-8")
    status = root / "docs/IMPLEMENTATION_STATUS.md"
    text = status.read_text(encoding="utf-8")
    if "Stage 33" not in text:
        text += "\n\n## Stage 33 — Проклятый кодекс\n\n- Добавлен сохраняемый журнал техник, NPC, боссов и сикигами.\n- Записи открываются по игровым событиям и отображаются в новой вкладке B-терминала.\n- Сохранение и мультиплеерная синхронизация требуют проверки на Этапе 2.\n"
        status.write_text(text, encoding="utf-8")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
