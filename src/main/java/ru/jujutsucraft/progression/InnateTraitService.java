package ru.jujutsucraft.progression;

import ru.jujutsucraft.data.SorcererData;

/** Resolves innate traits separately from the player's awakened technique. */
public final class InnateTraitService {
    private InnateTraitService() {}
    public static String id(SorcererData d) {
        String selected=d.selection("innate_trait");
        if(!selected.equals("none")&&!selected.equals("auto")) return selected;
        String c=d.characterId();
        if(c.startsWith("gojo")) return "six_eyes";
        if(c.equals("maki_awakened")||c.equals("toji")) return "heavenly_restriction";
        if(c.startsWith("hakari")) return "rough_cursed_energy";
        if(c.startsWith("yuji")||c.startsWith("mahito")) return "soul_perception";
        if(c.startsWith("yuta")) return "boundless_reserves";
        if(c.startsWith("megumi")) return "shikigami_affinity";
        return "none";
    }
    public static String displayName(SorcererData d) {
        return switch(id(d)) {
            case "six_eyes" -> "Шесть глаз";
            case "heavenly_restriction" -> "Небесное ограничение";
            case "rough_cursed_energy" -> "Грубая проклятая энергия";
            case "soul_perception" -> "Восприятие души";
            case "boundless_reserves" -> "Большой запас CE";
            case "shikigami_affinity" -> "Синергия сикигами";
            default -> "Не определена";
        };
    }
    public static boolean hasSixEyes(SorcererData d){return id(d).equals("six_eyes");}
    public static boolean hasRoughCursedEnergy(SorcererData d){return id(d).equals("rough_cursed_energy");}
    public static int infinityCost(SorcererData d,float damage) {
        int base=Math.max(1,(int)Math.ceil(damage*10F));
        return hasSixEyes(d)?Math.max(1,(int)Math.ceil(base*0.35D)):base;
    }
}