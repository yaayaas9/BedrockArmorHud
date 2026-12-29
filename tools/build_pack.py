import json,os,zipfile,colorsys
from PIL import Image
import numpy as np
R='/home/claude/ah/'; P=R+'pack/'; T='/home/claude/as/vs/resource_pack/textures/'
for d in('ui/armorhud','textures/armorhud'): os.makedirs(P+d,exist_ok=True)
def w(p,o): open(P+p,'w').write(json.dumps(o,indent=1))
V=[1,3,0]
w('manifest.json',{"format_version":2,"header":{"name":"Bedrock Armor HUD","description":"Made by Yousef. Shows your armor beside the hotbar. Needs the matching server mod. Inspired by uku's Armor HUD.","uuid":"8c5e0f1b-7a43-4c0e-9d5a-1f2b6e8d7c34","version":V,"min_engine_version":[1,21,0]},
 "modules":[{"type":"resources","uuid":"d4b7a2c9-5e61-4f38-8b0a-93c1e7f6a502","version":V}]})
PIECE=['helmet','chestplate','leggings','boots']
# Bedrock tints leather while drawing it, which a plain picture can't do, so make brown ones
for n in PIECE:
    f=[x for x in(T+f'items/leather_{n}.tga',T+f'items/leather_{n}.png') if os.path.exists(x)][0]
    a=np.asarray(Image.open(f).convert('RGBA')).astype(float).copy(); tint=a[...,3]==255; a[a[...,3]>0,3]=255 # nearly see-through pixels are trim that keeps its own colour
    a[tint,:3]*=np.array([160,101,64])/255; Image.fromarray(a.round().astype('uint8')).save(P+f'textures/armorhud/leather_{n}.png')
for n in PIECE:
    a=np.asarray(Image.open(T+f'ui/empty_armor_slot_{n}.png').convert('RGBA')).copy(); a[a[...,3]>0]=(225,225,225,255); Image.fromarray(a).save(P+f'textures/armorhud/other_{n}.png')
# Bedrock keeps a picture's proportions, so every bar length gets its own 13x2 picture instead of a stretched pixel
for l in range(14):
    b=Image.new('RGBA',(13,2),(0,0,0,255))
    for x in range(l): b.putpixel((x,0),tuple(round(v*255) for v in colorsys.hsv_to_rgb(l/39,1,1))+(255,))
    b.save(P+f'textures/armorhud/bar_{l:02d}.png')
from glint import glints,strip,S as GS,FR,FPS
GLINT={}
for q,k,f in glints(): GLINT.setdefault(q,[]).append(k); Image.fromarray(strip(f)).save(P+f'textures/armorhud/glint_{q}{k}.png',optimize=True)
def on(t): return [{"binding_type":"view","source_control_name":"armorhud_data","resolve_sibling_scope":True,"source_property_name":f"(not ((#preserved_text - 'v{t}') = #preserved_text))","target_property_name":"#visible"}]
def img(tex,size,off,layer,token,**k): return {"type":"image","texture":tex,"size":size,"offset":off,"layer":layer,"anchor_from":"top_left","anchor_to":"top_left","bindings":on(token),**k}
MAT={'a':'textures/armorhud/leather_%s','b':'textures/items/chainmail_%s','c':'textures/items/iron_%s','d':'textures/items/gold_%s','e':'textures/items/diamond_%s','f':'textures/items/netherite_%s','g':'textures/items/copper_%s'}
def pic_(tex,size,off): return {"type":"image","texture":tex,"size":size,"offset":off,"anchor_from":"top_left","anchor_to":"top_left"}
def bar(show,places):
    # The boxes only ever show together, so one panel switches them all
    x0=0; c=[{"boxes":{"type":"panel","size":[82,22],"layer":1,"anchor_from":"top_left","anchor_to":"top_left","bindings":on(show),"controls":[{"start":pic_('textures/ui/hotbar_start_cap',[1,22],[0,0])},{"end":pic_('textures/ui/hotbar_end_cap',[1,22],[81,0])}]
      +[{f"box{i}":pic_(f'textures/ui/hotbar_{i}',[20,22],[1+20*i,0])} for i in range(4)]}}]
    for i,p in enumerate(places):
        n=PIECE[i]; x=x0+1+20*i; ix=x0+3+20*i; pic=dict((k,v%n) for k,v in MAT.items())
        if i==0: pic.update(h='textures/items/turtle_helmet',j='textures/blocks/pumpkin_face_off')
        if i==1: pic['i']='textures/items/elytra'
        for k,t in pic.items(): c.append({p+k:img(t,[16,16],[ix,3],3,p+k)})
        c.append({p+'z':img(f'textures/ui/empty_armor_slot_{n}',[16,16],[ix,3],2,p+'z',alpha=0.5)})
        c.append({p+'k':img(f'textures/armorhud/other_{n}',[16,16],[ix,3],3,p+'k')})
        # The finished enchanted item lies over the plain one. Bedrock would keep the proportions of the whole strip without keep_ratio
        for k in GLINT[p]:
            t=f"{p}2{ord(k)-97}"; c.append({t:img(f'textures/armorhud/glint_{p}{k}',[16,16],[ix,3],4,t,uv="@armorhud.glint",uv_size=[GS,GS],keep_ratio=False)})
        for l in range(14):
            t=f"{p}{l:02d}"; c.append({t:img(f'textures/armorhud/bar_{l:02d}',[13,2],[ix+2,16],5,t)})
    return c
data={"type":"panel","size":[0,0],"bindings":[{"binding_name":"#tip_text","binding_condition":"always"},{"binding_name":"#tip_text","binding_name_override":"#preserved_text","binding_condition":"visibility_changed"},
 {"binding_type":"view","source_property_name":"(not (#tip_text = #preserved_text) and not ((#tip_text - $update_string) = #tip_text))","target_property_name":"#visible"}]}
# The left edge with an offhand box: 82 armour + 7 gap + 22 offhand + 4 gap, then the hotbar. Without one it moves 26 right
keep="geyseropt:cooldown:"
w('ui/armorhud/ui.json',{"namespace":"armorhud",
 "glint":{"anim_type":"flip_book","initial_uv":[0,0],"frame_count":FR,"frame_step":GS,"fps":FPS,"easing":"linear"},
 # Without an offhand box an empty space pushes the armour over to the hotbar
 "armor":{"type":"stack_panel","orientation":"horizontal","size":[108,22],"$update_string":keep,"controls":[{"armorhud_data":data},{"push":{"type":"panel","size":[26,22],"bindings":on('s2')}},{"pieces@armorhud.pieces":{}}]},
 "pieces":{"type":"panel","size":[82,22],"$update_string":keep,"controls":[{"armorhud_data":data}]+bar('s1','HCLB')}})
w('ui/_ui_defs.json',{"ui_defs":["ui/armorhud/ui.json"]})
def ins(x): return {"modifications":[{"array_name":"controls","operation":"insert_back","value":[{"bedrock_armor_hud@armorhud.armor":{"anchor_from":"bottom_left","anchor_to":"bottom_left","offset":[x,-1]}}]}]}
w('ui/hud_screen.json',{"namespace":"hud","centered_gui_elements_at_bottom_middle":ins(-116),"centered_gui_elements_at_bottom_middle_touch":ins(-106)})
ic=Image.new('RGBA',(128,128),(60,46,20,255)); ic.alpha_composite(Image.open(T+'items/diamond_chestplate.png').convert('RGBA').resize((112,112),0),(8,8)); ic.save(P+'pack_icon.png')
z=zipfile.ZipFile(R+'dist/Bedrock_Armor_HUD.mcpack','w',zipfile.ZIP_DEFLATED)
for a,_,fs in os.walk(P):
    for n in sorted(fs): z.write(os.path.join(a,n),os.path.relpath(os.path.join(a,n),P))
z.close()
