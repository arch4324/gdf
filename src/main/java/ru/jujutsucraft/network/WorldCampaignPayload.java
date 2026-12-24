package ru.jujutsucraft.network;

import net.minecraft.nbt.CompoundTag;
import net.minecraft.network.codec.ByteBufCodecs;
import net.minecraft.network.codec.StreamCodec;
import net.minecraft.network.protocol.common.custom.CustomPacketPayload;
import net.minecraft.resources.ResourceLocation;

/** Server-authored world campaign state and cinematic event. */
public record WorldCampaignPayload(CompoundTag data) implements CustomPacketPayload {
    public static final Type<WorldCampaignPayload> TYPE =
            new Type<>(ResourceLocation.fromNamespaceAndPath("jujutsucraft", "world_campaign"));
    public static final StreamCodec<io.netty.buffer.ByteBuf, WorldCampaignPayload> STREAM_CODEC =
            ByteBufCodecs.COMPOUND_TAG.map(WorldCampaignPayload::new, WorldCampaignPayload::data);

    public static WorldCampaignPayload of(String chapter, String eventId, String title, String subtitle,
                                          String recap, int durationTicks, int revision, boolean cinematic) {
        CompoundTag tag = new CompoundTag();
        tag.putString("chapter", chapter);
        tag.putString("event_id", eventId);
        tag.putString("title", title);
        tag.putString("subtitle", subtitle);
        tag.putString("recap", recap);
        tag.putInt("duration_ticks", durationTicks);
        tag.putInt("revision", revision);
        tag.putBoolean("cinematic", cinematic);
        return new WorldCampaignPayload(tag);
    }
    public String chapter() { return data.getString("chapter"); }
    public String eventId() { return data.getString("event_id"); }
    public String title() { return data.getString("title"); }
    public String subtitle() { return data.getString("subtitle"); }
    public String recap() { return data.getString("recap"); }
    public int durationTicks() { return data.getInt("duration_ticks"); }
    public int revision() { return data.getInt("revision"); }
    public boolean cinematic() { return data.getBoolean("cinematic"); }
    @Override public Type<? extends CustomPacketPayload> type() { return TYPE; }
}