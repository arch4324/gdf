#!/usr/bin/env python3
"""Stage 50: domain cooldown tiers, binding-vow recast, and impaired RCT.
Source-only integration; compilation and runtime validation remain Stage 2."""
from pathlib import Path
import sys

def replace_once(path, old, new, label):
    text = path.read_text(encoding="utf-8")
    n = text.count(old)
    if n != 1:
        raise RuntimeError(f"{label}: expected one anchor, found {n}")
    path.write_text(text.replace(old, new, 1), encoding="utf-8")

def main():
    if len(sys.argv) != 2:
        return 2
    root = Path(sys.argv[1]).resolve()
    java = root / "src/main/java/ru/jujutsucraft"

    mastery = java / "domains/DomainMasteryService.java"
    replace_once(mastery,
        '    public static int cooldownTicks(SorcererData d, int base) { return Math.max(600, base - level(d) * 40); }',
        '''    /** Level 0–4 maps to 180, 165, 150, 135, and 120 seconds. */
    private static final int[] COOLDOWN_SECONDS = {180, 165, 150, 135, 120};
    public static int cooldownTicks(SorcererData d, int ignoredBase) {
        return COOLDOWN_SECONDS[Math.max(0, Math.min(4, level(d)))] * 20;
    }''',
        "Stage 50 mastery cooldown tiers")

    domain = java / "domains/DomainService.java"
    replace_once(domain,
        '    public static final int COOLDOWN_TICKS = 1200;',
        '    public static final int COOLDOWN_TICKS = 3600;',
        "Stage 50 domain base cooldown")
    replace_once(domain,
        '    public static void activate(ServerPlayer player) {',
        '''    public static void activate(ServerPlayer player) { activate(player, false); }

    /** Binding vow: bypass the active cooldown at doubled CE cost and reduced duration. */
    public static void activateWithPact(ServerPlayer player) { activate(player, true); }

    private static void activate(ServerPlayer player, boolean pact) {''',
        "Stage 50 domain activation overload")
    replace_once(domain,
        '''        int cooldown = data.stat("domain_cooldown_ticks");
        if (cooldown > 0) {
            player.sendSystemMessage(Component.literal("Домен перезаряжается: " + String.format(java.util.Locale.ROOT, "%.1f", cooldown / 20.0) + " сек."));
            PlayerSync.sync(player); return;
        }
        int domainCost = costFor(data);''',
        '''        int cooldown = data.stat("domain_cooldown_ticks");
        if (cooldown > 0 && !pact) {
            player.sendSystemMessage(Component.literal("§7Домен перезаряжается: " + String.format(java.util.Locale.ROOT, "%.1f", cooldown / 20.0) + " сек. §dМожно заключить обет повторного раскрытия."));
            PlayerSync.sync(player); return;
        }
        if (pact && cooldown <= 0) {
            player.sendSystemMessage(Component.literal("§7Обет доступен только во время перезарядки домена."));
            return;
        }
        int domainCost = costFor(data) * (pact ? 2 : 1);''',
        "Stage 50 pact cooldown and cost")
    replace_once(domain,
        '''        player.setData(ModAttachments.SORCERER_DATA, afterSpend.withStat("domain_cooldown_ticks", DomainMasteryService.cooldownTicks(data, COOLDOWN_TICKS)));''',
        '''        int normalCooldown = DomainMasteryService.cooldownTicks(data, COOLDOWN_TICKS);
        int nextCooldown = pact ? cooldown : normalCooldown;
        SorcererData cooldownData = afterSpend.withStat("domain_cooldown_ticks", nextCooldown);
        player.setData(ModAttachments.SORCERER_DATA, cooldownData);''',
        "Stage 50 preserve cooldown during pact")
    replace_once(domain,
        '        int domainDuration = def.durationTicks() + DomainMasteryService.durationBonus(data);',
        '        int domainDuration = def.durationTicks() + DomainMasteryService.durationBonus(data);\n        if (pact) domainDuration = Math.max(40, domainDuration * 3 / 4);',
        "Stage 50 pact duration")
    replace_once(domain,
        '        OverloadService.addLoad(player, 25);',
        '''        OverloadService.addLoad(player, pact ? 100 : 25);
        if (pact) player.sendSystemMessage(Component.literal("§dОбет принят: длительность домена −25%, расход CE ×2, перегрузка усилена."));''',
        "Stage 50 pact strain")
    replace_once(domain,
        '''            player.setData(ModAttachments.SORCERER_DATA, data.withStat("burnout_ticks", Math.max(data.stat("burnout_ticks"), 600)));
            player.sendSystemMessage(Component.literal("§7Домен завершён. Началось выгорание техники."));''',
        '''            int pactLoad = data.stat("domain_pact_active") > 0 ? 1 : 0;
            SorcererData ended = data.withStat("burnout_ticks",
                    Math.max(data.stat("burnout_ticks"), pactLoad > 0 ? 1200 : 600))
                    .withStat("domain_pact_active", 0);
            player.setData(ModAttachments.SORCERER_DATA, ended);
            player.sendSystemMessage(Component.literal(pactLoad > 0
                    ? "§5Домен завершён после обета. Сильное выгорание техники."
                    : "§7Домен завершён. Началось выгорание техники."));''',
        "Stage 50 pact burnout on completion")

    actions = java / "combat/ActionService.java"
    replace_once(actions,
        '            case "domain" -> DomainService.activate(player);',
        '            case "domain" -> DomainService.activate(player);\n            case "domain_pact" -> DomainService.activateWithPact(player);',
        "Stage 50 pact action route")

    rct = java / "combat/TechniqueAbilityService.java"
    replace_once(rct,
        '''    private static void reverseCursedTechnique(ServerPlayer p, int slot) {
        switch (slot) {
            case 1 -> p.heal(4.0F);
            case 2 -> { p.heal(6.0F); p.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 100, 0)); }
            case 3 -> { p.heal(3.0F); p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, 100, 1)); p.addEffect(new MobEffectInstance(MobEffects.ABSORPTION, 80, 0)); }
            case 4 -> { p.heal(8.0F); p.addEffect(new MobEffectInstance(MobEffects.REGENERATION, 140, 1)); area(p, 5, 5.0F, t -> slow(t, 40, 1)); }
        }
        visual(p, ParticleTypes.HAPPY_VILLAGER, 18 + slot * 6, SoundEvents.PLAYER_LEVELUP, 0.9F + slot * 0.08F);
    }''',
        '''    private static void reverseCursedTechnique(ServerPlayer p, int slot) {
        SorcererData data = p.getData(ModAttachments.SORCERER_DATA);
        int burnout = Math.max(0, data.stat("burnout_ticks"));
        // RCT remains usable under strain, but its output falls and the brain load rises.
        float efficiency = burnout <= 0 ? 1.0F : Math.max(0.25F, 1.0F - Math.min(750, burnout) / 1000.0F);
        float[] healing = {0.0F, 4.0F, 6.0F, 3.0F, 8.0F};
        float amount = healing[slot] * efficiency;
        switch (slot) {
            case 1 -> p.heal(amount);
            case 2 -> { p.heal(amount); p.addEffect(new MobEffectInstance(MobEffects.REGENERATION, Math.max(20, (int)(100 * efficiency)), 0)); }
            case 3 -> { p.heal(amount); p.addEffect(new MobEffectInstance(MobEffects.DAMAGE_RESISTANCE, Math.max(20, (int)(100 * efficiency)), 1)); p.addEffect(new MobEffectInstance(MobEffects.ABSORPTION, Math.max(20, (int)(80 * efficiency)), 0)); }
            case 4 -> { p.heal(amount); p.addEffect(new MobEffectInstance(MobEffects.REGENERATION, Math.max(20, (int)(140 * efficiency)), 1)); area(p, 5, 5.0F, t -> slow(t, 40, 1)); }
        }
        if (burnout > 0) {
            p.setData(ModAttachments.SORCERER_DATA, p.getData(ModAttachments.SORCERER_DATA)
                    .withStat("burnout_ticks", Math.min(2400, burnout + 40 + slot * 10)));
            ru.jujutsucraft.combat.OverloadService.addLoad(p, 12 + slot * 3);
            p.sendSystemMessage(Component.literal("§cПерегрузка замедляет обратную технику и усиливает нагрузку."));
        }
        visual(p, ParticleTypes.HAPPY_VILLAGER, 18 + slot * 6, SoundEvents.PLAYER_LEVELUP, 0.9F + slot * 0.08F);
    }''',
        "Stage 50 impaired reverse cursed technique")

    # RCT must be castable during burnout; it pays a surcharge instead of being blocked by the normal CE gate.
    combat = java / "combat/CombatService.java"
    replace_once(combat,
        '''        if (data.stat("burnout_ticks") > 0) {
            player.sendSystemMessage(Component.literal("Техника выгорела. Подожди восстановления."));
            return;
        }''',
        '''        boolean reverseTechnique = technique.id().equals("reverse_cursed_technique");
        boolean impairedRct = reverseTechnique && data.stat("burnout_ticks") > 0;
        if (data.stat("burnout_ticks") > 0 && !reverseTechnique) {
            player.sendSystemMessage(Component.literal("Техника выгорела. Подожди восстановления."));
            return;
        }''',
        "Stage 50 allow RCT during burnout")
    replace_once(combat,
        '''        int finalCost = costFor(data, slot);
        if (!CursedEnergyService.spend(player, finalCost)) {
            player.sendSystemMessage(Component.literal("Недостаточно CE или активировано выгорание."));
            return;
        }''',
        '''        int finalCost = costFor(data, slot) + (impairedRct ? 12 + slot * 5 : 0);
        if (impairedRct) {
            if (data.cursedEnergy() < finalCost) {
                player.sendSystemMessage(Component.literal("§cДля обратной техники при перегрузке требуется дополнительная CE."));
                return;
            }
            player.setData(ModAttachments.SORCERER_DATA, data.withCursedEnergy(data.cursedEnergy() - finalCost));
            AchievementService.addProgress(player, "ce_spent", finalCost);
        } else if (!CursedEnergyService.spend(player, finalCost)) {
            player.sendSystemMessage(Component.literal("Недостаточно CE или активировано выгорание."));
            return;
        }''',
        "Stage 50 RCT surcharge during burnout")
    domain = java / "domains/DomainService.java"
    replace_once(domain,
        '        OverloadService.addLoad(player, pact ? 100 : 25);',
        '        OverloadService.addLoad(player, pact ? 55 : 25);',
        "Stage 50 pact adds major but non-guaranteed critical strain")
    replace_once(domain,
        '''        ACTIVE.put(player.getUUID(), new ActiveDomain(player.serverLevel(), player.getUUID(), faction,
                player.getX(), player.getY(), player.getZ(), def.name(), domainRadius, domainDuration, power + DomainMasteryService.level(data) * 5));
        DomainMasteryService.recordActivation(player);''',
        '''        ACTIVE.put(player.getUUID(), new ActiveDomain(player.serverLevel(), player.getUUID(), faction,
                player.getX(), player.getY(), player.getZ(), def.name(), domainRadius, domainDuration, power + DomainMasteryService.level(data) * 5));
        if (pact) {
            SorcererData pactData = player.getData(ModAttachments.SORCERER_DATA);
            player.setData(ModAttachments.SORCERER_DATA, pactData.withStat("domain_pact_active", 1));
        }
        DomainMasteryService.recordActivation(player);''',
        "Stage 50 mark pact only after successful domain activation")

    # Client-side pact shortcut and cooldown visibility.
    client_keys = java / "client/ClientModEvents.java"
    replace_once(client_keys,
        '    public static final KeyMapping GUARD = key("key.jujutsucraft.guard", GLFW.GLFW_KEY_H);',
        '    public static final KeyMapping GUARD = key("key.jujutsucraft.guard", GLFW.GLFW_KEY_H);\n    public static final KeyMapping DOMAIN_PACT = key("key.jujutsucraft.domain_pact", GLFW.GLFW_KEY_K);',
        "Stage 50 pact keybind")
    replace_once(client_keys,
        'event.register(M1); event.register(M2); event.register(GUARD);',
        'event.register(M1); event.register(M2); event.register(GUARD); event.register(DOMAIN_PACT);',
        "Stage 50 pact key registration")

    client_tick = java / "client/ClientGameEvents.java"
    replace_once(client_tick,
        '        while (ClientModEvents.GUARD.consumeClick()) PacketDistributor.sendToServer(new ActionPayload("guard", 0));',
        '        while (ClientModEvents.GUARD.consumeClick()) PacketDistributor.sendToServer(new ActionPayload("guard", 0));\n        while (ClientModEvents.DOMAIN_PACT.consumeClick()) PacketDistributor.sendToServer(new ActionPayload("domain_pact", 0));',
        "Stage 50 pact action key route")

    sync = java / "network/PlayerSync.java"
    replace_once(sync,
        '        tag.putInt("domain_mastery_next", ru.jujutsucraft.domains.DomainMasteryService.nextThreshold(d));',
        '        tag.putInt("domain_mastery_next", ru.jujutsucraft.domains.DomainMasteryService.nextThreshold(d));\n        tag.putInt("domain_cooldown_ticks", d.stat("domain_cooldown_ticks"));',
        "Stage 50 cooldown sync")
    client_data = java / "client/ClientSorcererData.java"
    replace_once(client_data,
        '    public static int domainMasteryXp, domainMasteryLevel, domainMasteryNext;',
        '    public static int domainMasteryXp, domainMasteryLevel, domainMasteryNext, domainCooldownTicks; ',
        "Stage 50 client cooldown field")
    replace_once(client_data,
        '        domainMasteryNext = tag.getInt("domain_mastery_next");',
        '        domainMasteryNext = tag.getInt("domain_mastery_next");\n        domainCooldownTicks = tag.getInt("domain_cooldown_ticks");',
        "Stage 50 client cooldown sync")
    hud = java / "client/ClientGameEvents.java"
    replace_once(hud,
        '        g.drawString(mc.font, "R — сменить   Z — применить" + (ClientSorcererData.infinityEnabled ? "  |  ∞ ON -" + ClientSorcererData.infinityLastCost + " CE/удар" : ""),',
        '        g.drawString(mc.font, "R — сменить   Z — применить" + (ClientSorcererData.domainCooldownTicks > 0 ? "   K — обет домена" : "") + (ClientSorcererData.infinityEnabled ? "  |  ∞ ON -" + ClientSorcererData.infinityLastCost + " CE/удар" : ""),',
        "Stage 50 pact HUD hint")
    replace_once(hud,
        '        g.fill(x - 5, y - 5, x + 270, y + 135, 0x990A0B13);',
        '        g.fill(x - 5, y - 5, x + 270, y + 155, 0x990A0B13);',
        "Stage 50 extend HUD panel for cooldown line")
    replace_once(hud,
        '        if (ClientSorcererData.transformationActive) {',
        '        if (ClientSorcererData.domainCooldownTicks > 0) g.drawString(mc.font, "Домен КД: " + String.format(java.util.Locale.ROOT, "%.1f", ClientSorcererData.domainCooldownTicks / 20.0) + "с", x, y + 145, 0xFFB88CFF, true);\n        if (ClientSorcererData.transformationActive) {',
        "Stage 50 cooldown HUD")

    docs = root / "docs/STAGE50_DOMAIN_PACT_RCT_RU.md"
    docs.write_text("""# Stage 50 — домены, обет и обратная техника

- Перезарядка домена по мастерству: 180 / 165 / 150 / 135 / 120 секунд (уровни 0–4).
- Обет повторного раскрытия доступен только пока домен на перезарядке.
- Обет удваивает стоимость CE, сокращает длительность домена на 25%, добавляет усиленную перегрузку и увеличивает выгорание после завершения.
- Текущая перезарядка сохраняет точное оставшееся время и продолжает идти во время повторного домена.
- Обет фиксируется только если раскрытие прошло проверку столкновения; проигрыш или ничья не оставляют флаг усиленного выгорания.
- Флаг обета устанавливается только после успешного создания домена; интерфейс показывает подсказку K только во время перезарядки.
- Обратная техника остаётся доступной при выгорании, но эффективность лечения и длительность эффектов снижаются; использование усиливает накопленную нагрузку.
- Система не снимает существующее выгорание.
- Source-only: компиляция и тесты Minecraft остаются частью Этапа 2.
""", encoding="utf-8")
    status = root / "docs/IMPLEMENTATION_STATUS.md"
    if status.exists():
        text = status.read_text(encoding="utf-8")
        if "Stage 50 — domain pact and impaired RCT" not in text:
            status.write_text(text + "\n\n## Stage 50 — domain pact and impaired RCT\n\n- Domain cooldown uses five mastery tiers from 180s down to 120s.\n- Binding vow recast doubles CE cost, reduces duration by 25%, preserves remaining cooldown and increases burnout/overload.\n- RCT healing/effect duration is reduced during burnout and its use adds further strain without clearing existing burnout.\n- Source-only integration; compile and runtime validation remain Stage 2.\n", encoding="utf-8")
    print("Stage 50 applied.")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
