#!/usr/bin/env python3
"""Apply the stage-10 runtime source layer to the assembled project archive."""
from pathlib import Path
import shutil, sys

if len(sys.argv)!=2: raise SystemExit("usage: apply_stage10_runtime.py <project-root>")
project=Path(sys.argv[1]).resolve()
repo_root=Path(__file__).resolve().parents[1]
if not (project/"src/main/java/ru/jujutsucraft").is_dir(): raise SystemExit("not a JUJUTSU CRAFT project root")

for package in ("campaign","network","client","progression","combat"):
    source=repo_root/"src/main/java/ru/jujutsucraft"/package
    target=project/"src/main/java/ru/jujutsucraft"/package
    if source.exists():
        target.mkdir(parents=True,exist_ok=True)
        for f in source.glob("*.java"): shutil.copy2(f,target/f.name)

def edit(rel, old, new):
    p=project/rel
    text=p.read_text(encoding="utf-8")
    if new in text: return
    if old not in text: raise SystemExit(f"patch anchor missing: {rel}: {old[:90]!r}")
    p.write_text(text.replace(old,new,1),encoding="utf-8")

edit("src/main/java/ru/jujutsucraft/network/NetworkHandler.java",
'''registrar.playToClient(SyncPayload.TYPE, SyncPayload.STREAM_CODEC, ClientPacketHandler::handleSync);''',
'''registrar.playToClient(SyncPayload.TYPE, SyncPayload.STREAM_CODEC, ClientPacketHandler::handleSync);
        registrar.playToClient(WorldCampaignPayload.TYPE, WorldCampaignPayload.STREAM_CODEC, ClientPacketHandler::handleWorldCampaign);''')

edit("src/main/java/ru/jujutsucraft/network/ClientPacketHandler.java",
'''        context.enqueueWork(() -> ClientSorcererData.update(payload.data()));
    }''',
'''        context.enqueueWork(() -> ClientSorcererData.update(payload.data()));
    }
    public static void handleWorldCampaign(WorldCampaignPayload payload, IPayloadContext context) {
        context.enqueueWork(() -> ru.jujutsucraft.client.ClientWorldCampaign.accept(payload));
    }''')

edit("src/main/java/ru/jujutsucraft/events/GameEvents.java",
'''            PlayerSync.sync(player);
        }
    }

    @SubscribeEvent
    public static void onPlayerLogout''',
'''            PlayerSync.sync(player);
            ru.jujutsucraft.campaign.WorldCampaignService.startOrSync(player);
        }
    }

    @SubscribeEvent
    public static void onPlayerLogout''')

edit("src/main/java/ru/jujutsucraft/events/GameEvents.java",
'''        if (!(event.getEntity() instanceof ServerPlayer victim)) return;
        if (DefenseService.handleIncoming(victim,''',
'''        if (!(event.getEntity() instanceof ServerPlayer victim)) return;
        if (ru.jujutsucraft.combat.InfinityService.tryBlock(victim, event.getSource(), event.getAmount())) {
            event.setCanceled(true);
            return;
        }
        if (DefenseService.handleIncoming(victim,''')

edit("src/main/java/ru/jujutsucraft/client/ClientGameEvents.java",
'''        Minecraft mc = Minecraft.getInstance();
        while (ClientModEvents.OPEN_MENU.consumeClick())''',
'''        Minecraft mc = Minecraft.getInstance();
        ClientWorldCampaign.tick();
        while (ClientModEvents.OPEN_MENU.consumeClick())''')

edit("src/main/java/ru/jujutsucraft/client/ClientGameEvents.java",
'''        if (!compact) g.drawString(mc.font, "Техника: " + ClientSorcererData.technique, x, y + 39, 0xFFFFD98A, true);''',
'''        if (!compact) g.drawString(mc.font, "Техника: " + ClientSorcererData.technique, x, y + 39, 0xFFFFD98A, true);
        ClientWorldCampaign.render(g, mc);''')

edit("src/main/java/ru/jujutsucraft/entities/SorcererNpc.java",
'''import ru.jujutsucraft.data.ModAttachments;''',
'''import ru.jujutsucraft.data.ModAttachments;
import ru.jujutsucraft.data.SorcererData;''')

edit("src/main/java/ru/jujutsucraft/entities/SorcererNpc.java",
'''    protected void addAdditionalSaveData(CompoundTag tag) {''',
'''    public void addAdditionalSaveData(CompoundTag tag) {''')
edit("src/main/java/ru/jujutsucraft/entities/SorcererNpc.java",
'''    protected void readAdditionalSaveData(CompoundTag tag) {''',
'''    public void readAdditionalSaveData(CompoundTag tag) {''')
edit("src/main/java/ru/jujutsucraft/entities/SorcererNpc.java",
'''                ru.jujutsucraft.campaign.WorldCampaignService.onNpcConversation(serverPlayer);''',
'''                // Story contact is counted only for sorcerer NPCs, not civilians or service vendors.''')
edit("src/main/java/ru/jujutsucraft/entities/SorcererNpc.java",
'''                if (!id.equals("tool_vendor") && !id.equals("contract_board")) {''',
'''                if (!id.equals("tool_vendor") && !id.equals("contract_board")) {
                    if (factionId().equals("sorcerer")) ru.jujutsucraft.campaign.WorldCampaignService.onNpcConversation(serverPlayer);''')

edit("src/main/java/ru/jujutsucraft/combat/MeleeComboService.java",
'''.addStat("m1_total_attacks", 1);''',
'''.addStat("m1_total_attacks", 1)
                .addStat("character_mastery", 1);''')

edit("src/main/java/ru/jujutsucraft/combat/MeleeComboService.java",
'''            float damage = profile.baseDamage() * chainScale * (1.0F + toolBonus / 100.0F);
            target.hurt(player.damageSources().playerAttack(player), damage);''',
'''            boolean roughEnergy = ru.jujutsucraft.progression.InnateTraitService.hasRoughCursedEnergy(data);
            float roughPulse = roughEnergy ? (step % 2 == 0 ? 1.8F : 0.6F) : 0.0F;
            float damage = profile.baseDamage() * chainScale * (1.0F + toolBonus / 100.0F) + roughPulse;
            target.hurt(player.damageSources().playerAttack(player), damage);
            if (roughEnergy) {
                level.sendParticles(ParticleTypes.CRIT, target.getX(), target.getY() + target.getBbHeight() * 0.55,
                        target.getZ(), step % 2 == 0 ? 10 : 4, 0.22, 0.2, 0.22, 0.12);
                if (step % 2 == 0) level.playSound(null, target.blockPosition(), SoundEvents.ANVIL_LAND,
                        SoundSource.PLAYERS, 0.22F, 1.7F);
            }''')

edit("src/main/java/ru/jujutsucraft/network/PlayerSync.java",
'''        tag.putString("technique", d.techniqueId());''',
'''        tag.putString("technique", d.techniqueId());
        tag.putString("innate_trait", ru.jujutsucraft.progression.InnateTraitService.displayName(d));''')

edit("src/main/java/ru/jujutsucraft/client/ClientSorcererData.java",
'''public static String grade = "unranked", character = "Не выбран", technique = "Не пробуждена", clan = "none", faction = "sorcerer", quest = "none", questTitle''',
'''public static String grade = "unranked", character = "Не выбран", technique = "Не пробуждена", innateTrait = "Не определена", clan = "none", faction = "sorcerer", quest = "none", questTitle''')
edit("src/main/java/ru/jujutsucraft/client/ClientSorcererData.java",
'''character = tag.getString("character_name"); technique = tag.getString("technique_name");''',
'''character = tag.getString("character_name"); technique = tag.getString("technique_name"); innateTrait = tag.getString("innate_trait");''')

edit("src/main/java/ru/jujutsucraft/client/SorcererTerminalScreen.java",
'''String[] pages = {"profile", "technique", "character", "quests", "achievements", "party", "graphics"};''',
'''String[] pages = {"profile", "technique", "character", "quests", "achievements", "party", "world", "graphics"};''')
edit("src/main/java/ru/jujutsucraft/client/SorcererTerminalScreen.java",
'''String[] labels = {"Профиль", "Техника", "Перс.", "Задания", "Достиж.", "Группа", "Графика"};
        int tabWidth = 58;''',
'''String[] labels = {"Профиль", "Техника", "Перс.", "Задания", "Достиж.", "Группа", "Мир", "Графика"};
        int tabWidth = 50;''')
edit("src/main/java/ru/jujutsucraft/client/SorcererTerminalScreen.java",
'''.bounds(left + i * 61, top, tabWidth, 20).build());''',
'''.bounds(left + i * 53, top, tabWidth, 20).build());''')

edit("src/main/java/ru/jujutsucraft/client/SorcererTerminalScreen.java",
'''                line(g, "Фракция: " + ClientSorcererData.faction + "  |  Клан: " + ClientSorcererData.clan, left, y, 0xFFFFFFFF); y += 20;
                var clan''',
'''                line(g, "Фракция: " + ClientSorcererData.faction + "  |  Клан: " + ClientSorcererData.clan, left, y, 0xFFFFFFFF); y += 20;
                line(g, "Врождённая особенность: " + ClientSorcererData.innateTrait, left, y, 0xFFFFD98A); y += 20;
                var clan''')
edit("src/main/java/ru/jujutsucraft/client/SorcererTerminalScreen.java",
'''line(g, "Альтернативные версии выбираются как отдельные боевые профили.", left, y, 0xFFB7B7C7);''',
'''line(g, "Формы открываются через грейд, мастерство и мировые события.", left, y, 0xFFB7B7C7); y += 16;
                line(g, "Используй /jcraft transform для проверки следующей формы.", left, y, 0xFF80D9FF);''')

edit("src/main/java/ru/jujutsucraft/client/SorcererTerminalScreen.java",
'''            case "party" -> {
                line(g, "ГРУППА / КООПЕРАТИВ", left, y, 0xFFB88CFF); y += 24;
                line(g, ClientSorcererData.partyStatus, left, y, 0xFFFFFFFF); y += 34;
                line(g, "Максимум 5 игроков. Приглашение отправляется ближайшему", left, y, 0xFFB7B7C7); y += 16;
                line(g, "свободному игроку в радиусе 24 блоков.", left, y, 0xFFB7B7C7); y += 22;
                line(g, "Все действия группы проверяются сервером.", left, y, 0xFF80D9FF);
            }
''',
'''            case "party" -> {
                line(g, "ГРУППА / КООПЕРАТИВ", left, y, 0xFFB88CFF); y += 24;
                line(g, ClientSorcererData.partyStatus, left, y, 0xFFFFFFFF); y += 34;
                line(g, "Максимум 5 игроков. Приглашение отправляется ближайшему", left, y, 0xFFB7B7C7); y += 16;
                line(g, "свободному игроку в радиусе 24 блоков.", left, y, 0xFFB7B7C7); y += 22;
                line(g, "Все действия группы проверяются сервером.", left, y, 0xFF80D9FF);
            }
            case "world" -> {
                line(g, "ЕДИНАЯ МИРОВАЯ СЮЖЕТНАЯ КАМПАНИЯ", left, y, 0xFFB88CFF); y += 22;
                line(g, ru.jujutsucraft.client.ClientWorldCampaign.chapter().isBlank() ? "Глава: пролог ещё не запущен" : "Глава: " + ru.jujutsucraft.client.ClientWorldCampaign.chapter(), left, y, 0xFFFFFFFF); y += 20;
                line(g, ru.jujutsucraft.client.ClientWorldCampaign.title(), left, y, 0xFFFFD98A); y += 22;
                line(g, ru.jujutsucraft.client.ClientWorldCampaign.recap(), left, y, 0xFFB7B7C7); y += 26;
                line(g, "Сюжет общий для мира и сохраняется после перезапуска.", left, y, 0xFF80D9FF); y += 18;
                line(g, "Позднее подключение получает сводку без повтора сцены.", left, y, 0xFFB7B7C7); y += 20;
                line(g, "Оператор сервера: /jcraft campaign status | advance", left, y, 0xFFFFD98A);
            }
''')

edit("src/main/java/ru/jujutsucraft/energy/CursedEnergyService.java",
'''        if (data.stat("burnout_ticks") > 0 || data.cursedEnergy() >= data.maxCursedEnergy()) return;
        player.setData(ModAttachments.SORCERER_DATA,
                data.withCursedEnergy(Math.min(data.maxCursedEnergy(), data.cursedEnergy() + amount)));''',
'''        if (data.stat("burnout_ticks") > 0 || data.cursedEnergy() >= data.maxCursedEnergy()) return;
        int recoveryBonus = Math.min(5, Math.max(0, data.stat("ce_recovery") / 20));
        int recovered = amount + recoveryBonus;
        player.setData(ModAttachments.SORCERER_DATA,
                data.withCursedEnergy(Math.min(data.maxCursedEnergy(), data.cursedEnergy() + recovered)));''')

edit("src/main/java/ru/jujutsucraft/commands/JujutsuCommands.java",
'''            .then(Commands.literal("debug").requires(s -> s.hasPermission(2))''',
'''            .then(Commands.literal("transform").executes(ctx ->
                ru.jujutsucraft.progression.CharacterTransformationService.transform(ctx.getSource().getPlayerOrException()) ? 1 : 0))
            .then(Commands.literal("trait").executes(ctx -> {
                ServerPlayer p = ctx.getSource().getPlayerOrException();
                SorcererData d = p.getData(ModAttachments.SORCERER_DATA);
                ctx.getSource().sendSuccess(() -> Component.literal("§dВрождённая особенность: §f" + ru.jujutsucraft.progression.InnateTraitService.displayName(d)), false);
                return 1;
            }))
            .then(Commands.literal("campaign")
                .then(Commands.literal("status").executes(ctx -> {
                    var state = ru.jujutsucraft.campaign.WorldCampaignService.data(ctx.getSource().getServer());
                    var current = ru.jujutsucraft.campaign.WorldCampaignService.current(ctx.getSource().getServer());
                    String status = current == null ? "Мировая сюжетка ещё не началась." :
                        "Глава: " + current.chapter() + " | Событие: " + current.title() + " | Прогресс: " +
                        (state.eventIndex()+1) + "/" + ru.jujutsucraft.campaign.WorldCampaignService.events().size();
                    ctx.getSource().sendSuccess(() -> Component.literal("§5[Мировая история] §f" + status), false);
                    return 1;
                }))
                .then(Commands.literal("advance").requires(s -> s.hasPermission(2)).executes(ctx -> {
                    boolean advanced = ru.jujutsucraft.campaign.WorldCampaignService.advance(ctx.getSource().getServer());
                    if (!advanced) ctx.getSource().sendFailure(Component.literal("Все события мировой кампании уже пройдены."));
                    return advanced ? 1 : 0;
                }))
            )
            .then(Commands.literal("debug").requires(s -> s.hasPermission(2))''')

print("Stage 10 runtime source layer applied.")
