package ru.jujutsucraft.progression;

import java.util.List;
import net.minecraft.network.chat.Component;
import net.minecraft.server.level.ServerPlayer;
import ru.jujutsucraft.campaign.WorldCampaignService;
import ru.jujutsucraft.characters.CharacterCatalog;
import ru.jujutsucraft.characters.CharacterDefinition;
import ru.jujutsucraft.data.ModAttachments;
import ru.jujutsucraft.data.SorcererData;
import ru.jujutsucraft.network.PlayerSync;

/** Unlocks character forms without resetting the player's core profile. */
public final class CharacterTransformationService {
    private record Form(String from,String to,int minGrade,int minMastery,int minWorldEvent,String technique) {}
    private static final List<Form> FORMS=List.of(
        new Form("yuji_start","yuji_shibuya",Grade.GRADE_2.ordinal(),20,2,"none"),
        new Form("yuji_shibuya","yuji_awakened",Grade.GRADE_1.ordinal(),45,6,"none"),
        new Form("megumi_student","megumi_shibuya",Grade.GRADE_2.ordinal(),20,2,"none"),
        new Form("megumi_shibuya","megumi_late",Grade.GRADE_1.ordinal(),40,6,"ten_shadows"),
        new Form("gojo_young","gojo_adult",Grade.GRADE_1.ordinal(),25,0,"limitless"),
        new Form("gojo_adult","gojo_awakened",Grade.SPECIAL.ordinal(),50,6,"limitless"),
        new Form("hakari_base","hakari_jackpot",Grade.GRADE_1.ordinal(),30,0,"none"),
        new Form("dagon_juvenile","dagon_awakened",Grade.GRADE_2.ordinal(),25,2,"none"),
        new Form("mahito_early","mahito_shibuya",Grade.GRADE_1.ordinal(),35,2,"idle_transfiguration"),
        new Form("mahito_shibuya","mahito_isbod",Grade.SPECIAL.ordinal(),55,6,"idle_transfiguration"));
    private CharacterTransformationService() {}
    public static List<String> requirementsFor(SorcererData d) {
        return FORMS.stream().filter(f->f.from().equals(d.characterId())).map(f->
            "Следующая форма: "+f.to()+" | "+Grade.values()[f.minGrade()].displayName()+" | мастерство "+f.minMastery()
            +" | событие мира "+(f.minWorldEvent()+1)+(f.technique().equals("none")?"":" | техника "+f.technique())).toList();
    }
    public static boolean transform(ServerPlayer p) {
        SorcererData d=p.getData(ModAttachments.SORCERER_DATA);
        Form f=FORMS.stream().filter(x->x.from().equals(d.characterId())).findFirst().orElse(null);
        if(f==null){p.sendSystemMessage(Component.literal("§7Для этой версии персонажа пока нет следующей формы."));return false;}
        if(Grade.byId(d.gradeId()).ordinal()<f.minGrade()||d.stat("character_mastery")<f.minMastery()
                ||WorldCampaignService.data(p.getServer()).eventIndex()<f.minWorldEvent()
                ||(!f.technique().equals("none")&&!d.techniqueId().equals(f.technique()))) {
            p.sendSystemMessage(Component.literal("§cТребования трансформации ещё не выполнены."));
            for(String line:requirementsFor(d)) p.sendSystemMessage(Component.literal("§7"+line));
            return false;
        }
        CharacterDefinition target=CharacterCatalog.find(f.to()).orElse(null);
        if(target==null){p.sendSystemMessage(Component.literal("§cЦелевая форма отсутствует в каталоге."));return false;}
        p.setData(ModAttachments.SORCERER_DATA,d.withCharacter(target.id(),target.maxEnergy(),target.faction()));
        p.sendSystemMessage(Component.literal("§dТрансформация открыта: §f"+target.displayName()));
        PlayerSync.sync(p); return true;
    }
}