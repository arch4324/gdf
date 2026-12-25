#!/usr/bin/env python3
"""Stage 53: GeckoLib model detail, secondary animation and texture refinement."""
import json, random, sys
from pathlib import Path
from PIL import Image, ImageChops, ImageFilter

NPCS = ('yuji','megumi','gojo','mahito','jogo','hanami','dagon','finger_curse','tool_vendor','contract_board','civilian_worker','civilian_student','civilian_shopkeeper','sorcerer_student','sorcerer_teacher','independent_sorcerer')
SHIKI = ('divine_dog','nue','toad','great_serpent','max_elephant','rabbit_escape','mahoraga')
# name, parent, pivot, cube origin, cube size
DETAIL = {
 'mahoraga': [('arm_left','body',[-5,19,0],[-8,11,-2],[4,9,4]),('arm_right','body',[5,19,0],[4,11,-2],[4,9,4]),('forearm_left','arm_left',[-7,12,0],[-9,6,-2],[3,7,3]),('forearm_right','arm_right',[7,12,0],[6,6,-2],[3,7,3]),('hand_left','forearm_left',[-8,6,0],[-9,3,-2],[3,3,3]),('hand_right','forearm_right',[8,6,0],[6,3,-2],[3,3,3])],
 'nue': [('beak','head',[0,15,-5],[-2,13,-8],[4,3,4]),('crest','head',[0,18,-2],[-2,18,-3],[4,3,2]),('tail','body',[0,10,3],[-1,8,3],[2,2,6]),('wingtip_left','wings',[-14,10,0],[-17,8,-2],[4,2,4]),('wingtip_right','wing2',[14,10,0],[13,8,-2],[4,2,4])],
 'toad': [('eye_left','head',[-3,12,-7],[-4,11,-9],[2,2,2]),('eye_right','head',[3,12,-7],[2,11,-9],[2,2,2]),('back_bump_left','body',[-3,10,2],[-5,9,1],[3,3,3]),('back_bump_right','body',[3,10,2],[2,9,1],[3,3,3])],
 'divine_dog': [('ear_left','head',[-2,19,0],[-4,18,-1],[2,4,3]),('ear_right','head',[2,19,0],[2,18,-1],[2,4,3]),('tail','body',[0,8,3],[-1,7,3],[2,3,6]),('chest_mane','body',[0,11,-2],[-4,8,-5],[8,5,2])],
 'great_serpent': [('neck','body',[0,9,-4],[-3,7,-9],[6,6,6]),('jaw','head',[0,8,-9],[-3,7,-11],[6,2,4]),('tail_tip','tail',[0,6,12],[-1,5,12],[2,2,4])],
 'max_elephant': [('ear_left','head',[-5,15,-8],[-9,12,-9],[4,7,2]),('ear_right','head',[5,15,-8],[5,12,-9],[4,7,2]),('tusk_left','head',[-3,11,-10],[-4,8,-15],[2,3,5]),('tusk_right','head',[3,11,-10],[2,8,-15],[2,3,5]),('trunk_tip','trunk',[0,5,-18],[-2,4,-21],[4,3,3])],
 'rabbit_escape': [('tail','body',[0,7,3],[-1,6,3],[3,3,3]),('ear_inner_left','ear1',[-2,19,-1],[-2,17,-3],[1,6,1]),('ear_inner_right','ear2',[2,19,-1],[1,17,-3],[1,6,1]),('foot_left','leg0',[-3,1,-1],[-5,0,-3],[4,2,3]),('foot_right','leg1',[3,1,-1],[1,0,-3],[4,2,3])]
}
ACCESSORY = {'yuji':('hair_spike_1','jacket_hem'),'megumi':('hair_spike_1','uniform_front_left'),'gojo':('hair_spike_1','coat_hem'),'mahito':('hair_lock_a','coat_tail_l'),'jogo':('volcano','head'),'hanami':('branch_left','branch_right'),'dagon':('fin_left','fin_right'),'finger_curse':('jaw','head'),'tool_vendor':('hair_back','coat_hem'),'contract_board':('frame_top','notice'),'civilian_worker':('hair_back','coat_hem'),'civilian_student':('hair_back','hair_fringe'),'civilian_shopkeeper':('hair_back','coat_hem'),'sorcerer_student':('hair_back','uniform_front_left'),'sorcerer_teacher':('hair_back','coat_hem'),'independent_sorcerer':('hair_back','coat_hem'),'divine_dog':('tail','ear_left'),'nue':('wings','tail'),'toad':('tongue','eye_left'),'great_serpent':('tail','tail_tip'),'max_elephant':('trunk','tusk_left'),'rabbit_escape':('ear1','tail'),'mahoraga':('wheel','head')}

def dump(path, data): path.write_text(json.dumps(data, ensure_ascii=False, indent=2)+'\n', encoding='utf-8')
def add_channel(clip, bone, channel, keys): clip.setdefault('bones',{}).setdefault(bone,{}).setdefault(channel,keys)

def upgrade_geo(asset):
 for entity, additions in DETAIL.items():
  path=asset/'geo'/f'{entity}.geo.json'; data=json.loads(path.read_text(encoding='utf-8')); bones=data['minecraft:geometry'][0]['bones']; names={b['name'] for b in bones}
  for name,parent,pivot,origin,size in additions:
   if name not in names:
    bones.append({'name':name,'parent':parent,'pivot':pivot,'cubes':[{'origin':origin,'size':size,'uv':[0,0]}]}); names.add(name)
  dump(path,data)

def refine_texture(path, seed, organic=False):
 with Image.open(path) as src: image=src.convert('RGBA')
 alpha=image.getchannel('A')
 if alpha.getbbox() is None: raise RuntimeError(f'{path.name}: transparent atlas')
 edge=ImageChops.subtract(alpha,alpha.filter(ImageFilter.MinFilter(5)))
 rng=random.Random(seed); tile=Image.frombytes('L',(64,64),bytes(128+rng.randint(-28,28) for _ in range(4096))).resize(image.size,Image.Resampling.NEAREST)
 rgb=Image.blend(image.convert('RGB'),Image.merge('RGB',(tile,tile,tile)),0.02 if organic else 0.035)
 if not organic:
  weave=Image.new('L',(16,16),128); px=weave.load()
  for y in range(16):
   for x in range(16):
    if (x+2*y)%13==0: px[x,y]=90
    elif (2*x+y)%17==0: px[x,y]=158
  weave=weave.resize(image.size,Image.Resampling.NEAREST); rgb=Image.blend(rgb,Image.merge('RGB',(weave,weave,weave)),0.025)
 rgb=Image.composite(Image.new('RGB',image.size,(0,0,0)),rgb,edge.point(lambda v:min(42,v//6)))
 out=rgb.convert('RGBA'); out.putalpha(alpha); out.save(path,format='PNG',optimize=True)

def upgrade_animations(asset):
 for entity in (*NPCS,*SHIKI):
  gp=asset/'geo'/f'{entity}.geo.json'; ap=asset/'animations'/f'{entity}.animation.json'
  bones={b['name'] for b in json.loads(gp.read_text(encoding='utf-8'))['minecraft:geometry'][0]['bones']}
  data=json.loads(ap.read_text(encoding='utf-8')); clips=data['animations']; idle=clips[f'animation.{entity}.idle']; walk=clips[f'animation.{entity}.walk']
  motion='body' if 'body' in bones else 'frame_top' if 'frame_top' in bones else 'root'
  if motion!='body':
   for clip in (idle,walk):
    stale=clip.get('bones',{}).pop('body',None)
    if stale: clip.setdefault('bones',{}).setdefault(motion,stale)
  add_channel(idle,motion,'position',{'0.0':[0,0,0],'1.0':[0,0.12,0],'2.0':[0,0,0]})
  add_channel(walk,motion,'position',{'0.0':[0,0,0],'0.2':[0,0.28,0],'0.4':[0,0,0],'0.6':[0,0.28,0],'0.8':[0,0,0]})
  if 'head' in bones: add_channel(idle,'head','rotation',{'0.0':[0,0,0],'1.0':[-1.2,0.8,0],'2.0':[0,0,0]})
  a,b=ACCESSORY.get(entity,('', ''))
  if a in bones:
   if entity=='mahoraga':
    add_channel(idle,a,'rotation',{'0.0':[0,0,0],'2.0':[0,180,0]}); add_channel(walk,a,'rotation',{'0.0':[0,0,0],'0.8':[0,360,0]})
   elif entity=='nue':
    add_channel(idle,a,'rotation',{'0.0':[0,0,-5],'1.0':[0,0,5],'2.0':[0,0,-5]}); add_channel(walk,a,'rotation',{'0.0':[0,0,-16],'0.4':[0,0,16],'0.8':[0,0,-16]})
   elif entity=='great_serpent':
    add_channel(idle,a,'rotation',{'0.0':[0,-6,0],'1.0':[0,6,0],'2.0':[0,-6,0]}); add_channel(walk,a,'rotation',{'0.0':[0,-14,0],'0.4':[0,14,0],'0.8':[0,-14,0]})
   else: add_channel(idle,a,'rotation',{'0.0':[0,0,-3],'1.0':[0,0,3],'2.0':[0,0,-3]})
  if b in bones: add_channel(idle,b,'rotation',{'0.0':[0,0,2],'1.0':[0,0,-2],'2.0':[0,0,2]})
  if entity=='mahoraga':
   for arm,sign in (('arm_left',-1),('arm_right',1)):
    add_channel(idle,arm,'rotation',{'0.0':[0,0,sign*3],'1.0':[0,0,sign*6],'2.0':[0,0,sign*3]}); add_channel(walk,arm,'rotation',{'0.0':[24*sign,0,0],'0.4':[-24*sign,0,0],'0.8':[24*sign,0,0]})
  combat=f'animation.{entity}.combat_idle'
  if combat not in clips:
   pose={'loop':True,'animation_length':1.2,'bones':{motion:{'rotation':{'0.0':[2,0,0],'0.6':[0,0,0],'1.2':[2,0,0]}}}}
   if 'head' in bones: pose['bones']['head']={'rotation':{'0.0':[-2,0,0],'0.6':[1,0,0],'1.2':[-2,0,0]}}
   if a in bones and entity!='mahoraga': pose['bones'][a]={'rotation':{'0.0':[0,0,-4],'0.6':[0,0,4],'1.2':[0,0,-4]}}
   clips[combat]=pose
  dump(ap,data)

def patch_java(root):
 p=root/'src/main/java/ru/jujutsucraft/entities/ShikigamiEntity.java'; s=p.read_text(encoding='utf-8')
 old='''        return super.hurt(source, amount);\n    }\n\n    public void displayAdaptationWheel(ServerPlayer owner) {'''
 new='''        boolean accepted = super.hurt(source, amount);\n        if (accepted && !level().isClientSide && isAlive()) triggerAnim("main", "hit_react");\n        return accepted;\n    }\n\n    public void displayAdaptationWheel(ServerPlayer owner) {'''
 if old in s: s=s.replace(old,new,1)
 elif 'triggerAnim("main", "hit_react")' not in s: raise RuntimeError('Shikigami hurt hook anchor missing')
 old='''.triggerableAnim("melee_3", RawAnimation.begin().thenPlay("animation." + variantId() + ".m1_4"));'''
 new='''.triggerableAnim("melee_3", RawAnimation.begin().thenPlay("animation." + variantId() + ".m1_4"))\n                .triggerableAnim("hit_react", RawAnimation.begin().thenPlay("animation." + variantId() + ".hit_react"));'''
 if old in s: s=s.replace(old,new,1)
 elif 'triggerableAnim("hit_react"' not in s: raise RuntimeError('Shikigami hit reaction controller anchor missing')
 old='''    private PlayState animation(AnimationState<ShikigamiEntity> state) {\n        if (state.isMoving()) state.setAnimation(RawAnimation.begin().thenLoop("animation." + variantId() + ".walk"));\n        else state.setAnimation(RawAnimation.begin().thenLoop("animation." + variantId() + ".idle"));\n        return PlayState.CONTINUE;\n    }'''
 new='''    private PlayState animation(AnimationState<ShikigamiEntity> state) {\n        String pose = state.isMoving() ? "walk" : getTarget() != null ? "combat_idle" : "idle";\n        state.setAnimation(RawAnimation.begin().thenLoop("animation." + variantId() + "." + pose));\n        return PlayState.CONTINUE;\n    }'''
 if old in s: s=s.replace(old,new,1)
 elif 'getTarget() != null ? "combat_idle"' not in s: raise RuntimeError('Shikigami pose controller anchor missing')
 p.write_text(s,encoding='utf-8')
 p=root/'src/main/java/ru/jujutsucraft/entities/SorcererNpc.java'; s=p.read_text(encoding='utf-8')
 old='''    private <E extends SorcererNpc> PlayState locomotion(AnimationState<E> state) {\n        String animation = "animation." + variantId() + (state.isMoving() ? ".walk" : ".idle");\n        return state.setAndContinue(RawAnimation.begin().thenLoop(animation));\n    }'''
 new='''    private <E extends SorcererNpc> PlayState locomotion(AnimationState<E> state) {\n        boolean combatReady = getTarget() != null && !variantId().equals("tool_vendor") && !variantId().equals("contract_board");\n        String pose = state.isMoving() ? "walk" : combatReady ? "combat_idle" : "idle";\n        String animation = "animation." + variantId() + "." + pose;\n        return state.setAndContinue(RawAnimation.begin().thenLoop(animation));\n    }'''
 if old in s: s=s.replace(old,new,1)
 elif 'boolean combatReady = getTarget() != null' not in s: raise RuntimeError('NPC pose controller anchor missing')
 p.write_text(s,encoding='utf-8')
 v=root/'tools/validate_shikigami_system.py'; s=v.read_text(encoding='utf-8')
 old='check(\\'variant-specific animation controller\\', \\'variantId() + ".walk"\\' in entity and \\'variantId() + ".idle"\\' in entity)'
 new='check(\\'variant-specific animation controller\\', \\'variantId() + "." + pose\\' in entity and \\'getTarget() != null ? "combat_idle"\\' in entity)'
 if old in s: v.write_text(s.replace(old,new,1),encoding='utf-8')
 elif new not in s: raise RuntimeError('Shikigami validator assertion anchor missing')

def main():
 if len(sys.argv)!=2: raise SystemExit('usage: apply_stage53_visual_overhaul.py PROJECT_ROOT')
 root=Path(sys.argv[1]).resolve(); asset=root/'src/main/resources/assets/jujutsucraft'
 upgrade_geo(asset); upgrade_animations(asset)
 count=0
 for i,entity in enumerate((*NPCS,*SHIKI)):
  for suffix in ('','_alt_1','_alt_2'):
   p=asset/'textures/entity'/f'{entity}{suffix}.png'
   if p.is_file(): refine_texture(p,5300+i*17+len(suffix),entity in SHIKI); count+=1
 patch_java(root)
 (root/'docs/STAGE53_CHARACTER_MODEL_ANIMATION_OVERHAUL_RU.md').write_text('''# Stage 53 — обновление моделей, текстур и анимаций\n\n- Для семи шикигами добавлены новые геометрические детали: конечности Махораги, клюв/хвост Нюэ, глаза и спинные выступы жабы, уши/хвост божественного пса, шея и кончик хвоста змеи, уши/бивни слона, хвост/внутренние уши/лапы кролика.\n- Для 23 моделей обновлены вторичные движения, дыхание, покачивание и боевая стойка.\n- Для NPC боевая стойка теперь выбирается при наличии цели; для шикигами добавлены combat_idle и синхронизированная реакция на получение урона.\n- 69 текстурных атласов получили сдержанную пиксельную фактуру и контур UV-островов без изменения размеров, UV и альфа-каналов.\n- Статические проверки проверяют геометрию, кости, текстуры, анимационные клипы и их связи. Сборка Gradle и запуск Minecraft в эту проверку не входят.\n''',encoding='utf-8')
 print(f'Stage 53 applied: {len(NPCS)} NPC rigs, {len(SHIKI)} shikigami rigs, {count} refined textures.')
if __name__=='__main__': main()
