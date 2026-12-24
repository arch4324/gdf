package ru.jujutsucraft.combat;

import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import net.minecraft.world.damagesource.DamageSource;
import net.minecraft.world.entity.projectile.Projectile;
import ru.jujutsucraft.data.ModAttachments;
import ru.jujutsucraft.data.SorcererData;
import ru.jujutsucraft.network.PlayerSync;
import ru.jujutsucraft.progression.InnateTraitService;

/** Automatic CE-funded Infinity defense for Gojo character profiles. */
public final class InfinityService {
    private InfinityService() {}
    public static boolean tryBlock(ServerPlayer player, DamageSource source, float damage) {
        SorcererData d=player.getData(ModAttachments.SORCERER_DATA);
        if(!d.characterId().startsWith("gojo")||damage<=0F) return false;
        if(source.getEntity()==null&&!(source.getDirectEntity() instanceof Projectile)) return false;
        int cost=InnateTraitService.infinityCost(d,damage);
        if(d.stat("burnout_ticks")>0||d.cursedEnergy()<cost) return false;
        player.setData(ModAttachments.SORCERER_DATA,d.withCursedEnergy(d.cursedEnergy()-cost)
                .addStat("infinity_blocks",1).addStat("infinity_ce_spent",cost));
        player.sendSystemMessage(Component.literal("§bБесконечность §7— атака остановлена, §dCE -"+cost));
        PlayerSync.sync(player);
        return true;
    }
}