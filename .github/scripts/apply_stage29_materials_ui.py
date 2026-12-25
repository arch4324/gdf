#!/usr/bin/env python3
"""Stage 29 — expose boss materials and conversion in the B-menu."""
from __future__ import annotations

import sys
from pathlib import Path

def replace_once(source: str, old: str, new: str, label: str) -> str:
    count = source.count(old)
    if count != 1:
        raise RuntimeError(f"{label}: expected exactly one source anchor, found {count}")
    return source.replace(old, new, 1)

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: apply_stage29_materials_ui.py <project-root>", file=sys.stderr)
        return 2
    root = Path(sys.argv[1]).resolve()

    sync_path = root / "src/main/java/ru/jujutsucraft/network/PlayerSync.java"
    sync = sync_path.read_text(encoding="utf-8")
    sync = replace_once(
        sync,
        '        tag.putInt("ce", d.cursedEnergy());',
        '        tag.putInt("ce", d.cursedEnergy());\n'
        '        tag.putInt("material_cursed_residue", player.getInventory().countItem(ru.jujutsucraft.registry.ModItems.CURSED_RESIDUE.get()));\n'
        '        tag.putInt("material_disaster_core", player.getInventory().countItem(ru.jujutsucraft.registry.ModItems.DISASTER_CORE.get()));\n'
        '        tag.putInt("material_soul_fragment", player.getInventory().countItem(ru.jujutsucraft.registry.ModItems.SOUL_FRAGMENT.get()));\n'
        '        tag.putInt("material_finger_relic", player.getInventory().countItem(ru.jujutsucraft.registry.ModItems.FINGER_RELIC.get()));',
        "server material inventory sync"
    )
    sync_path.write_text(sync, encoding="utf-8")

    client_path = root / "src/main/java/ru/jujutsucraft/client/ClientSorcererData.java"
    client = client_path.read_text(encoding="utf-8")
    client = replace_once(
        client,
        "    public static int selectedAbility = 1;",
        "    public static int materialResidue, materialDisasterCore, materialSoulFragment, materialFingerRelic;\n"
        "    public static int selectedAbility = 1;",
        "client material counters"
    )
    client = replace_once(
        client,
        '        ce = tag.getInt("ce"); maxCe = tag.getInt("max_ce"); grade = tag.getString("grade"); xp = tag.getInt("xp");',
        '        ce = tag.getInt("ce"); maxCe = tag.getInt("max_ce"); grade = tag.getString("grade"); xp = tag.getInt("xp");\n'
        '        materialResidue = tag.getInt("material_cursed_residue");\n'
        '        materialDisasterCore = tag.getInt("material_disaster_core");\n'
        '        materialSoulFragment = tag.getInt("material_soul_fragment");\n'
        '        materialFingerRelic = tag.getInt("material_finger_relic");',
        "client material counter parser"
    )
    client_path.write_text(client, encoding="utf-8")

    action_path = root / "src/main/java/ru/jujutsucraft/combat/ActionService.java"
    action = action_path.read_text(encoding="utf-8")
    action = replace_once(
        action,
        '            case "transformation_toggle" -> TransformationService.toggle(player);',
        '            case "transformation_toggle" -> TransformationService.toggle(player);\n'
        '            case "materials_sync" -> PlayerSync.sync(player);\n'
        '            case "material_convert" -> ru.jujutsucraft.tools.CursedToolService.convertMaterial(player, switch (value) {\n'
        '                case 1 -> "cursed_residue";\n'
        '                case 2 -> "disaster_core";\n'
        '                case 3 -> "soul_fragment";\n'
        '                case 4 -> "finger_relic";\n'
        '                default -> "unknown";\n'
        '            });',
        "material conversion actions"
    )
    action_path.write_text(action, encoding="utf-8")

    screen_path = root / "src/main/java/ru/jujutsucraft/client/SorcererTerminalScreen.java"
    screen = screen_path.read_text(encoding="utf-8")
    screen = replace_once(
        screen,
        '    private final java.util.List<net.minecraft.client.gui.components.AbstractWidget> transformationButtons = new java.util.ArrayList<>();',
        '    private final java.util.List<net.minecraft.client.gui.components.AbstractWidget> transformationButtons = new java.util.ArrayList<>();\n'
        '    private final java.util.List<net.minecraft.client.gui.components.AbstractWidget> materialButtons = new java.util.ArrayList<>();',
        "material button collection"
    )
    screen = replace_once(
        screen,
        '        standardButtons.forEach(w -> w.visible = !page.equals("shikigami") && !page.equals("achievements") && !page.equals("transformations"));',
        '        standardButtons.forEach(w -> w.visible = !page.equals("shikigami") && !page.equals("achievements") && !page.equals("transformations") && !page.equals("materials"));',
        "standard button visibility"
    )
    screen = replace_once(
        screen,
        '        transformationButtons.forEach(w -> w.visible = page.equals("transformations"));',
        '        transformationButtons.forEach(w -> w.visible = page.equals("transformations"));\n'
        '        materialButtons.forEach(w -> w.visible = page.equals("materials"));',
        "material button visibility"
    )
    old_tabs = '''        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Проф."), b -> setPage("profile")).bounds(left, top, 50, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Нав."), b -> setPage("technique")).bounds(left + 52, top, 50, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Перс."), b -> setPage("character")).bounds(left + 104, top, 50, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Задач"), b -> setPage("quests")).bounds(left + 156, top, 52, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Дост."), b -> setPage("achievements")).bounds(left + 210, top, 56, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Дом."), b -> setPage("domains")).bounds(left + 268, top, 50, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Сикиг."), b -> setPage("shikigami")).bounds(left + 320, top, 56, 20).build());
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Формы"), b -> setPage("transformations")).bounds(left + 378, top, 56, 20).build());
'''
    new_tabs = '''        PacketDistributor.sendToServer(new ActionPayload("materials_sync", 0));
        int tabX = left;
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
    screen = replace_once(screen, old_tabs, new_tabs, "B-menu tab row")
    old_bottom = '''        transformationButtons.forEach(w -> w.visible = false);
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Закрыть"), b -> onClose()).bounds(left + 350, top + 164, 72, 20).build());
'''
    new_bottom = '''        transformationButtons.forEach(w -> w.visible = false);
        var convertResidue = addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Остатки"), b -> PacketDistributor.sendToServer(new ActionPayload("material_convert", 1))).bounds(left, top + 164, 70, 20).build());
        var convertCore = addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Ядро"), b -> PacketDistributor.sendToServer(new ActionPayload("material_convert", 2))).bounds(left + 74, top + 164, 62, 20).build());
        var convertSoul = addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Душа"), b -> PacketDistributor.sendToServer(new ActionPayload("material_convert", 3))).bounds(left + 140, top + 164, 62, 20).build());
        var convertFinger = addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Палец"), b -> PacketDistributor.sendToServer(new ActionPayload("material_convert", 4))).bounds(left + 206, top + 164, 62, 20).build());
        materialButtons.addAll(java.util.List.of(convertResidue, convertCore, convertSoul, convertFinger));
        materialButtons.forEach(w -> w.visible = false);
        addRenderableWidget(net.minecraft.client.gui.components.Button.builder(Component.literal("Закрыть"), b -> onClose()).bounds(left + 350, top + 164, 72, 20).build());
'''
    screen = replace_once(screen, old_bottom, new_bottom, "material conversion buttons")
    material_case = '''            case "materials" -> {
                line(g, "ПРОКЛЯТЫЕ МАТЕРИАЛЫ", left, y, 0xFFB88CFF); y += 22;
                line(g, "Остаток проклятой энергии: " + ClientSorcererData.materialResidue, left, y, 0xFFFFFFFF); y += 20;
                line(g, "Ядро бедствия: " + ClientSorcererData.materialDisasterCore, left, y, 0xFFFFB36A); y += 20;
                line(g, "Осколок души: " + ClientSorcererData.materialSoulFragment, left, y, 0xFF80D9FF); y += 20;
                line(g, "Реликвия пальца: " + ClientSorcererData.materialFingerRelic, left, y, 0xFFFFD98A); y += 24;
                line(g, "Обмен на печати инструмента:", left, y, 0xFFB7B7C7); y += 18;
                line(g, "5 остатков → 1 печать  |  Ядро / Душа → 2 печати", left, y, 0xFFFFFFFF); y += 18;
                line(g, "Реликвия пальца → 4 печати. Кнопки обмена — внизу.", left, y, 0xFFFFFFFF);
            }
'''
    screen = replace_once(screen, '            case "domains" -> {', material_case + '            case "domains" -> {', "materials page renderer")
    screen_path.write_text(screen, encoding="utf-8")

    docs = root / "docs/STAGE29_MATERIALS_B_MENU_INVENTORY_RU.md"
    docs.write_text("""# Stage 29 — инвентарь материалов в B-меню

## Что добавлено
- В терминал B добавлена отдельная вкладка «Мат.».
- Сервер синхронизирует количество четырёх материалов из инвентаря: остаток проклятой энергии, ядро бедствия, осколок души и реликвия пальца.
- Вкладка показывает актуальные количества и курс обмена на печати проклятых инструментов.
- Четыре нижние кнопки выполняют серверный обмен выбранного материала; логика расхода и начисления остаётся в CursedToolService.
- Команда /jcraft materials остаётся доступной как альтернативный способ.

## Этап 2
Проверить синхронизацию инвентаря после подбора/обмена, отображение на клиенте, мобильное разрешение интерфейса и обмен в мультиплеере.
""", encoding="utf-8")

    required = (sync_path, client_path, action_path, screen_path, docs)
    missing = [str(path.relative_to(root)) for path in required if not path.is_file()]
    if missing:
        raise FileNotFoundError("Stage 29 source files missing: " + ", ".join(missing))
    if "materials_sync" not in action or "material_convert" not in action or 'setPage("materials")' not in screen:
        raise RuntimeError("Stage 29 material tab and conversion actions are incomplete.")
    print("Stage 29 applied: B-menu material inventory, live count sync, and four conversion buttons integrated.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
