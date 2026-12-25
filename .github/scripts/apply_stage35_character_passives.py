#!/usr/bin/env python3
"""Stage 35 — distinct passive traits for the playable character families."""
from pathlib import Path
import sys

def replace_once(path: Path, old: str, new: str, label: str) -> None:
    text = path.read_text(encoding="utf-8")
    if text.count(old) != 1:
        raise RuntimeError(f"{label}: expected exactly one anchor, found {text.count(old)}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")

def main() -> int:
    if len(sys.argv) != 2:
        print("Usage: apply_stage35_character_passives.py <project-root>", file=sys.stderr)
        return 2
    root = Path(sys.argv[1]).resolve()
    java = root / "src/main/java/ru/jujutsucraft"

    service = java / "characters/CharacterPassiveService.java"
    service.write_text(r'''package ru.jujutsucraft.characters;

import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.effect.MobEffectInstance;
import net.minecraft.world.effect.MobEffects;

/** Small, predictable passive identity bonuses. Applied server-side and refreshed on a bounded cadence. */
public final class CharacterPassiveService {
    private static final int REFRESH_TICKS = 45;
    private CharacterPassiveService() {}

    public static void tick(ServerPlayer player) {
        if (player.tickCount % 40 != 0 || !player.isAlive()) return;
        String id = player.getData(ru.jujutsucraft.data.ModAttachments.SORCERER_DATA).characterId();
        switch (family(id)) {
            case "yuji" -> effect(player, MobEffects.DAMAGE_BOOST, 0);
            case "megumi" -> { effect(player, MobEffects.MOVEMENT_SPEED, 0); effect(player, MobEffects.NIGHT_VISION, 0); }
            case "nobara" -> { effect(player, MobEffects.DAMAGE_BOOST, 0); effect(player, MobEffects.MOVEMENT_SPEED, 0); }
            case "gojo" -> { effect(player, MobEffects.NIGHT_VISION, 0); effect(player, MobEffects.DAMAGE_RESISTANCE, 0); }
            case "yuta" -> effect(player, MobEffects.REGENERATION, 0);
            case "maki" -> { effect(player, MobEffects.MOVEMENT_SPEED, 1); effect(player, MobEffects.DAMAGE_BOOST, 0); }
            case "toge" -> effect(player, MobEffects.DAMAGE_RESISTANCE, 0);
            case "panda" -> effect(player, MobEffects.ABSORPTION, 0);
            case "hakari" -> {
                if (player.getHealth() <= player.getMaxHealth() * 0.6F) effect(player, MobEffects.REGENERATION, 1);
                else effect(player, MobEffects.REGENERATION, 0);
            }
            case "todo" -> { effect(player, MobEffects.DAMAGE_BOOST, 0); effect(player, MobEffects.MOVEMENT_SPEED, 0); }
            case "nanami" -> effect(player, MobEffects.DAMAGE_BOOST,
                    player.getHealth() <= player.getMaxHealth() * 0.5F ? 1 : 0);
            case "mei_mei" -> { effect(player, MobEffects.NIGHT_VISION, 0); effect(player, MobEffects.MOVEMENT_SPEED, 0); }
            case "kusakabe" -> effect(player, MobEffects.DAMAGE_RESISTANCE, 0);
            case "kamo" -> { effect(player, MobEffects.MOVEMENT_SPEED, 0); effect(player, MobEffects.DAMAGE_BOOST, 0); }
            case "mai" -> effect(player, MobEffects.NIGHT_VISION, 0);
            case "toji" -> { effect(player, MobEffects.MOVEMENT_SPEED, 1); effect(player, MobEffects.DAMAGE_RESISTANCE, 0); }
            case "geto" -> { effect(player, MobEffects.DAMAGE_RESISTANCE, 0); effect(player, MobEffects.ABSORPTION, 0); }
            case "choso" -> {
                effect(player, MobEffects.REGENERATION, 0);
                if (player.getHealth() <= player.getMaxHealth() * 0.5F) effect(player, MobEffects.DAMAGE_BOOST, 0);
            }
            case "mechamaru" -> { effect(player, MobEffects.NIGHT_VISION, 0); effect(player, MobEffects.MOVEMENT_SPEED, 0); }
            case "yuki" -> { effect(player, MobEffects.DAMAGE_BOOST, 1); effect(player, MobEffects.DAMAGE_RESISTANCE, 0); }
            case "higuruma" -> effect(player, MobEffects.DAMAGE_RESISTANCE, 0);
            case "takaba" -> { effect(player, MobEffects.MOVEMENT_SPEED, 1); effect(player, MobEffects.REGENERATION, 0); }
            case "miguel" -> effect(player, MobEffects.DAMAGE_RESISTANCE, 1);
            case "yaga" -> effect(player, MobEffects.ABSORPTION, 0);
            case "mahito" -> effect(player, MobEffects.DAMAGE_RESISTANCE, 0);
            case "jogo" -> effect(player, MobEffects.FIRE_RESISTANCE, 0);
            case "hanami" -> { effect(player, MobEffects.DAMAGE_RESISTANCE, 0); effect(player, MobEffects.REGENERATION, 0); }
            case "dagon" -> { effect(player, MobEffects.WATER_BREATHING, 0); effect(player, MobEffects.DAMAGE_RESISTANCE, 0); }
            case "uraume" -> effect(player, MobEffects.FIRE_RESISTANCE, 0);
            default -> { }
        }
    }

    private static String family(String id) {
        if (id == null) return "none";
        if (id.startsWith("yuji")) return "yuji";
        if (id.startsWith("megumi")) return "megumi";
        if (id.startsWith("nobara")) return "nobara";
        if (id.startsWith("gojo")) return "gojo";
        if (id.startsWith("yuta")) return "yuta";
        if (id.startsWith("maki")) return "maki";
        if (id.startsWith("toge")) return "toge";
        if (id.startsWith("panda")) return "panda";
        if (id.startsWith("hakari")) return "hakari";
        if (id.startsWith("todo")) return "todo";
        if (id.startsWith("nanami")) return "nanami";
        if (id.startsWith("mei_mei")) return "mei_mei";
        if (id.startsWith("kusakabe")) return "kusakabe";
        if (id.startsWith("kamo")) return "kamo";
        if (id.startsWith("mai")) return "mai";
        if (id.startsWith("toji")) return "toji";
        if (id.startsWith("geto")) return "geto";
        if (id.startsWith("choso")) return "choso";
        if (id.startsWith("mechamaru")) return "mechamaru";
        if (id.startsWith("yuki")) return "yuki";
        if (id.startsWith("higuruma")) return "higuruma";
        if (id.startsWith("takaba")) return "takaba";
        if (id.startsWith("miguel")) return "miguel";
        if (id.startsWith("yaga")) return "yaga";
        if (id.startsWith("mahito")) return "mahito";
        if (id.startsWith("jogo")) return "jogo";
        if (id.startsWith("hanami")) return "hanami";
        if (id.startsWith("dagon")) return "dagon";
        if (id.startsWith("uraume")) return "uraume";
        return "none";
    }

    private static void effect(ServerPlayer player, net.minecraft.core.Holder<net.minecraft.world.effect.MobEffect> type,
                               int amplifier) {
        player.addEffect(new MobEffectInstance(type, REFRESH_TICKS, amplifier, false, false, true));
    }

    public static String description(String id) {
        return switch (family(id)) {
            case "yuji" -> "Физическое давление: небольшой бонус к урону.";
            case "megumi" -> "Теневая мобильность и улучшенное зрение.";
            case "nobara" -> "Точность и скорость выполнения действий.";
            case "gojo" -> "Шесть глаз: ночное зрение и защитный импульс.";
            case "yuta" -> "Связь с Рикой: постепенное восстановление.";
            case "maki" -> "Небесное ограничение: скорость и физическая сила.";
            case "toge" -> "Сдерживание: краткая пассивная защита.";
            case "panda" -> "Ядра Панды: небольшой запас поглощения урона.";
            case "hakari" -> "Джекпотный ритм: усиленное восстановление при низком здоровье.";
            case "todo" -> "Боевой интеллект: скорость и сила.";
            case "nanami" -> "Сверхурочная работа: усиление при низком здоровье.";
            case "mei_mei" -> "Тактическое зрение и мобильность.";
            case "kusakabe" -> "Защитная специализация.";
            case "kamo" -> "Контроль крови: мобильность и сила.";
            case "mai" -> "Точное восприятие пространства.";
            case "toji" -> "Небесное ограничение: высокая мобильность.";
            case "geto" -> "Контроль проклятий: защита и поглощение.";
            case "choso" -> "Особая физиология: восстановление и усиление.";
            case "mechamaru" -> "Дистанционный контроль и обзор.";
            case "yuki" -> "Звёздная масса: силовой импульс.";
            case "higuruma" -> "Судебная стойкость.";
            case "takaba" -> "Непредсказуемость: мобильность и восстановление.";
            case "miguel" -> "Высокая стойкость.";
            case "yaga" -> "Проклятые куклы: дополнительная защита.";
            case "mahito" -> "Изменение души: защитная устойчивость.";
            case "jogo" -> "Врожденная защита от жара.";
            case "hanami" -> "Природная устойчивость и восстановление.";
            case "dagon" -> "Водная адаптация.";
            case "uraume" -> "Ледяная адаптация к высокой температуре.";
            default -> "У персонажа нет активной пассивной особенности.";
        };
    }
}
''', encoding="utf-8")

    events = java / "events/GameEvents.java"
    old = '''        if (player.tickCount % 40 != 0) return;
        String id = player.getData(ModAttachments.SORCERER_DATA).characterId();
        if (id.startsWith("yuji") || id.startsWith("todo") || id.equals("maki_awakened") || id.equals("toji")) {
            player.addEffect(new net.minecraft.world.effect.MobEffectInstance(
                    net.minecraft.world.effect.MobEffects.DAMAGE_BOOST, 45, 0, false, false));
        } else if (id.startsWith("gojo")) {
            player.addEffect(new net.minecraft.world.effect.MobEffectInstance(
                    net.minecraft.world.effect.MobEffects.NIGHT_VISION, 80, 0, false, false));
        }'''
    replace_once(events, old,
        '        ru.jujutsucraft.characters.CharacterPassiveService.tick(player);',
        "replace limited character passive implementation")
    screen = java / "client/SorcererTerminalScreen.java"
    replace_once(screen,
        '                line(g, "Стиль боя: " + melee.description(), left, y, 0xFF80D9FF); y += 20;',
        '                line(g, "Стиль боя: " + melee.description(), left, y, 0xFF80D9FF); y += 20;\n'
        '                line(g, "Пассивная особенность: " + ru.jujutsucraft.characters.CharacterPassiveService.description(ClientSorcererData.characterId), left, y, 0xFFFFD98A); y += 20;',
        "show character passive in B menu")
    doc = root / "docs/STAGE35_CHARACTER_PASSIVES_RU.md"
    doc.write_text("""# Stage 35 — пассивные особенности персонажей

- Добавлен отдельный серверный сервис пассивных особенностей.
- Расширено покрытие персонажей: Юдзи, Мегуми, Нобара, Годжо, Юта, Маки, Тоге, Панда, Хакари, Тодо, Нанами, Мэй Мэй, Кусакабэ, Камо, Май, Тодзи, Гето, Чосо, Мехамару, Юки, Хигурума, Такаба, Мигель, Яга, Махито, Дзёго, Ханами, Дагон и Урауме.
- Эффекты серверные, обновляются раз в 40 тиков и имеют ограниченную длительность; часть особенностей зависит от здоровья.
- Во вкладке персонажа меню B отображается описание пассивной особенности.
- Числовой баланс и поведение в мультиплеере проверяются на Этапе 2.
""", encoding="utf-8")
    status = root / "docs/IMPLEMENTATION_STATUS.md"
    text = status.read_text(encoding="utf-8")
    if "Stage 35" not in text:
        text += "\n\n## Stage 35 — пассивные особенности персонажей\n\n- Добавлены отдельные пассивные профили для 29 семейств персонажей.\n- Пассивные эффекты обновляются сервером на ограниченном интервале и учитывают состояние игрока.\n- Описание пассивной особенности отображается во вкладке персонажа меню B.\n- Баланс и мультиплеерные проверки оставлены Этапу 2.\n"
        status.write_text(text, encoding="utf-8")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
