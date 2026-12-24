package ru.jujutsucraft.client;

import net.minecraft.client.Minecraft;
import net.minecraft.client.gui.GuiGraphics;
import ru.jujutsucraft.network.WorldCampaignPayload;

/** Local manga-style event overlay; it does not own or mutate shared campaign state. */
public final class ClientWorldCampaign {
    private static String chapter="", eventId="", title="ХРОНИКА ПРОКЛЯТОГО МИРА", subtitle="", recap="";
    private static int remainingTicks, revision;
    private ClientWorldCampaign() {}
    public static void accept(WorldCampaignPayload p) {
        if (p.revision() < revision) return;
        revision=p.revision(); chapter=p.chapter(); eventId=p.eventId(); title=p.title(); subtitle=p.subtitle(); recap=p.recap();
        remainingTicks=p.cinematic()?Math.max(1,p.durationTicks()):0;
    }
    public static void tick() { if (remainingTicks>0) remainingTicks--; }
    public static void render(GuiGraphics g, Minecraft mc) {
        if (remainingTicks<=0 || mc.player==null) return;
        int w=mc.getWindow().getGuiScaledWidth(), h=mc.getWindow().getGuiScaledHeight();
        int alpha=Math.min(220,105+(int)(Math.min(1F,remainingTicks/20F)*90));
        g.fill(0,0,w,h,(alpha<<24)|0x05050B);
        int top=h/2-54;
        g.fill(0,top-8,w,top+72,0xD9000000); g.fill(0,top-9,w,top-7,0xFFE5D9F4); g.fill(0,top+71,w,top+73,0xFF9A63C5);
        centered(g,mc,chapter.isBlank()?"МИРОВОЕ СОБЫТИЕ":chapter.toUpperCase(java.util.Locale.ROOT),h/2-43,0xFFBDA4D8,0.8F);
        centered(g,mc,title,h/2-23,0xFFFFFFFF,1F);
        centered(g,mc,subtitle,h/2+5,0xFFE4E0EA,0.8F);
        if(remainingTicks<60&&!recap.isBlank()) centered(g,mc,recap,h/2+45,0xFFBFB8C9,0.7F);
        g.fill(w/2-42,h-24,w/2+42,h-21,0x66333333);
        g.fill(w/2-42,h-24,w/2-42+(int)(84*(1F-Math.min(1F,remainingTicks/240F))),h-21,0xFFB58ADF);
    }
    private static void centered(GuiGraphics g,Minecraft mc,String s,int y,int color,float scale) {
        int sw=mc.font.width(s); g.pose().pushPose();
        g.pose().translate((mc.getWindow().getGuiScaledWidth()-sw*scale)/2F,y,0);
        g.pose().scale(scale,scale,1F); g.drawString(mc.font,s,0,0,color,true); g.pose().popPose();
    }
    public static String chapter(){return chapter;}
    public static String title(){return title;}
    public static String recap(){return recap;}
}