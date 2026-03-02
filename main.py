import pymem
import pymem.process
import time
import glfw
import OpenGL.GL as gl
import imgui
import json
import os
import subprocess
from imgui.integrations.glfw import GlfwRenderer
import win32gui, win32con, win32api
import struct
import math
from threading import Thread, Lock
import ctypes
import sys

# --- NVIDIA GPU OPTIMIZASYONU (SIYAH EKRAN FIX) ---
os.environ['KMP_DUPLICATE_LIB_OK'] = 'True'
os.environ['CUDA_VISIBLE_DEVICES'] = '0'

# --- OFSETLERI DISARIDAN CEKIYORUZ (offsets.py) ---
from offsets import OFFSETS

# Dumper gecikmelerine karsi kritik guvenlik yedekleri
if 'm_pWeaponServices' not in OFFSETS:
    OFFSETS['m_pWeaponServices'] = 4360 
if 'm_hMyWeapons' not in OFFSETS:
    OFFSETS['m_hMyWeapons'] = 64 

if 'm_bBombTicking' not in OFFSETS:
    OFFSETS['m_bBombTicking'] = 12928 
if 'm_bBeingDefused' not in OFFSETS:
    OFFSETS['m_bBeingDefused'] = 12948 
if 'm_bBombDefused' not in OFFSETS:
    OFFSETS['m_bBombDefused'] = 12964 

# --- EKRAN VE PERFORMANS AYARLARI ---
try:
    ctypes.windll.shcore.SetProcessDpiAwareness(2)
except:
    pass

user32 = ctypes.windll.user32
W_WIDTH, W_HEIGHT = user32.GetSystemMetrics(0), user32.GetSystemMetrics(1)
CENTER_X, CENTER_Y = W_WIDTH / 2, W_HEIGHT / 2

WEAPON_MAP = {
    1: "DEAGLE", 2: "ELITE", 3: "FIVESEVEN", 4: "GLOCK", 7: "AK-47", 8: "AUG", 9: "AWP", 10: "FAMAS", 
    11: "G3SG1", 13: "GALIL", 14: "M249", 16: "M4A4", 17: "MAC-10", 19: "P90", 23: "MP5-SD", 24: "UMP-45", 
    25: "XM1014", 26: "BIZON", 27: "MAG-7", 28: "NEGEV", 29: "SAWEDOFF", 30: "TEC-9", 31: "ZEUS", 32: "P2000", 
    33: "MP7", 34: "MP9", 35: "NOVA", 36: "P250", 38: "SCAR-20", 39: "SG553", 40: "SSG08", 
    60: "M4A1-S", 61: "USP-S", 63: "CZ75", 64: "R8", 49: "C4"
}

BOMB_NAMES = {43: "Flash", 44: "El Bombasi", 45: "Sis", 46: "Molotof", 47: "Sahte", 48: "Yanici"}

SKEL_LINES = [(6, 5), (5, 0), (5, 9), (9, 10), (10, 11), (5, 13), (13, 14), (14, 15), (0, 22), (22, 23), (23, 24), (0, 25), (25, 26), (26, 27)]

update_status_msg = "Sistem Hazir."

def load_json_offsets():
    global update_status_msg
    possible_paths = ["output", "."]
    off_file = "offsets.json"
    client_file = "client_dll.json"
    btn_file = "buttons.json"
    
    success = False
    for path in possible_paths:
        off_p = os.path.join(path, off_file)
        cli_p = os.path.join(path, client_file)
        btn_p = os.path.join(path, btn_file)
        
        if os.path.exists(off_p) and os.path.exists(cli_p):
            try:
                with open(off_p, "r") as f:
                    data = json.load(f).get("client.dll", {})
                    for k in ['dwEntityList', 'dwLocalPlayerPawn', 'dwLocalPlayerController', 'dwViewMatrix']:
                        if k in data:
                            OFFSETS[k] = data[k]
                    
                    if 'dwPlantedC4' in data:
                        OFFSETS['dwPlantedC4'] = data['dwPlantedC4']
                
                with open(cli_p, "r") as f:
                    classes = json.load(f).get("client.dll", {}).get("classes", {})
                    def get_off(cls, field, d):
                        return classes.get(cls, {}).get("fields", {}).get(field, d)
                        
                    OFFSETS['m_iHealth'] = get_off('C_BaseEntity', 'm_iHealth', OFFSETS['m_iHealth'])
                    OFFSETS['m_fFlags'] = get_off('C_BaseEntity', 'm_fFlags', OFFSETS['m_fFlags'])
                    OFFSETS['m_pCameraServices'] = get_off('C_BasePlayerPawn', 'm_pCameraServices', OFFSETS['m_pCameraServices'])
                    OFFSETS['m_iDesiredFOV'] = get_off('CBasePlayerController', 'm_iDesiredFOV', OFFSETS['m_iDesiredFOV'])
                    OFFSETS['m_bIsScoped'] = get_off('C_CSPlayerPawn', 'm_bIsScoped', OFFSETS['m_bIsScoped'])
                    OFFSETS['m_flFlashDuration'] = get_off('C_CSPlayerPawnBase', 'm_flFlashDuration', OFFSETS.get('m_flFlashDuration', 5624))
                    
                    OFFSETS['m_pWeaponServices'] = get_off('C_BasePlayerPawn', 'm_pWeaponServices', OFFSETS.get('m_pWeaponServices', 4360))
                    OFFSETS['m_hMyWeapons'] = get_off('CPlayer_WeaponServices', 'm_hMyWeapons', OFFSETS.get('m_hMyWeapons', 64))
                    
                    OFFSETS['m_bBombTicking'] = get_off('C_PlantedC4', 'm_bBombTicking', OFFSETS.get('m_bBombTicking', 12928))
                    OFFSETS['m_bBeingDefused'] = get_off('C_PlantedC4', 'm_bBeingDefused', OFFSETS.get('m_bBeingDefused', 12948))
                    OFFSETS['m_bBombDefused'] = get_off('C_PlantedC4', 'm_bBombDefused', OFFSETS.get('m_bBombDefused', 12964))

                    sky_off = get_off('C_EnvSky', 'm_vTintColorLightingOnly', OFFSETS.get('m_vTintColorLightingOnly', 3741))
                    if sky_off == 0:
                        sky_off = get_off('C_EnvSky', 'm_tintColor', OFFSETS.get('m_vTintColorLightingOnly', 3741))
                    if sky_off != 0:
                        OFFSETS['m_vTintColorLightingOnly'] = sky_off
                
                if os.path.exists(btn_p):
                    with open(btn_p, "r") as f:
                        btns = json.load(f).get("client.dll", {})
                        if "jump" in btns:
                            OFFSETS['dwForceJump'] = btns['jump']

                update_status_msg = f"GUNCELLEME BASARILI! ({path} klasorunden okundu)"
                success = True
                break
            except Exception as e:
                update_status_msg = f"OKUMA HATASI: {str(e)[:30]}"
                
    if not success and update_status_msg == "Sistem Hazir.":
        update_status_msg = "HATA: offsets.json veya client_dll.json bulunamadi."
        
    return success

def run_dumper_thread():
    global update_status_msg
    if not os.path.exists("cs2-dumper.exe"):
        update_status_msg = "HATA: cs2-dumper.exe ayni klasorde yok!"
        return

    update_status_msg = "cs2-dumper.exe calisiyor... Lutfen bekleyin."
    try:
        subprocess.run(["cs2-dumper.exe"], creationflags=0x08000000, check=True)
        update_status_msg = "Dosyalar diske yaziliyor..."
        time.sleep(1.0)
        
        for _ in range(50):
            if load_json_offsets():
                return
            time.sleep(0.1)
    except Exception as e:
        update_status_msg = f"HATA: {str(e)[:30]}"

def initial_offset_check():
    load_json_offsets()

class Config:
    def __init__(self):
        self.esp_enabled = True
        self.box = True
        self.skeleton = True
        self.head = True
        self.health = True
        self.armor = True
        self.weapon = True
        self.ammo = True
        self.name = True
        
        self.grenade_esp = True 
        self.grenade_tracer = True
        self.inventory_esp = True 
        
        self.c4_esp = True
        self.c4_timer_ui = True 
        self.show_fps = True
        
        self.distance_esp = True
        self.proximity_alert = True
        self.proximity_radius = 15.0 
        self.local_pos = (0.0, 0.0, 0.0)
        
        self.offscreen_arrows = True
        self.arrow_radius = 250.0  
        self.arrow_size = 15.0     
        
        self.snaplines = False
        self.box_width_scale = 0.55
        self.box_top_margin = 0.20
        self.box_bot_margin = 0.05
        self.fix_x = 0.0
        self.fix_y = 0.0
        
        self.aim_enabled = True
        self.aim_visible_only = True
        self.aim_fov = 100.0
        self.aim_smooth = 3.0
        self.aim_sens = 0.5
        self.aim_key_idx = 4 
        self.aim_bone = 0 
        self.aim_priority = 0 
        self.aim_auto_shoot = False
        self.draw_fov = True
        self.aim_recoil_comp = True
        self.rcs_val_x = 18.0 
        self.rcs_val_y = 18.0
        
        self.rcs_enabled = True
        self.rcs_strength = 5.0
        self.sniper_cross = True
        self.no_flash = False
        self.fov_changer = False
        self.custom_fov = 110 
        
        self.skybox_tint = False
        self.sky_color = [0.5, 0.0, 1.0]
        
        self.color_box = [1.0, 0.0, 0.0, 1.0]
        self.color_skel_visible = [0.0, 1.0, 0.0, 1.0]
        self.color_skel_invisible = [1.0, 0.0, 0.0, 1.0]
        self.color_head = [1.0, 1.0, 1.0, 1.0]
        
        self.running = True
        self.menu_open = True
        self.tab_index = 0
        self.lock = Lock()
        self.entities = []
        self.view_matrix = []
        self.name_cache = {}
        self.entity_cache = {}
        self.local_team = 0
        
        self.grenades = []
        self.grenade_trails = {} 
        self.c4_items = [] 
        
        self.bomb_planted_time = 0.0
        self.bomb_is_ticking = False
        self.bomb_is_defused = False
        self.bomb_being_defused = False
        
        self.load()

    def save(self):
        try:
            with open("premium_config.json", "w") as f:
                data = {k: v for k, v in self.__dict__.items() if k not in ['lock', 'entities', 'grenades', 'c4_items', 'view_matrix', 'running', 'menu_open', 'entity_cache', 'grenade_trails', 'local_pos', 'bomb_planted_time', 'bomb_is_ticking', 'bomb_is_defused', 'bomb_being_defused']}
                json.dump(data, f)
        except:
            pass

    def load(self):
        try:
            with open("premium_config.json", "r") as f:
                data = json.load(f)
                for k, v in data.items():
                    if hasattr(self, k):
                        setattr(self, k, v)
        except:
            pass

cfg = Config()
pm = None
client_base = None

def w2s(x, y, z, vm):
    if not vm: return None
    w = vm[12]*x + vm[13]*y + vm[14]*z + vm[15]
    if w < 0.01: return None
    inv_w = 1.0 / w
    screen_x = CENTER_X * (1.0 + (vm[0]*x + vm[1]*y + vm[2]*z + vm[3]) * inv_w)
    screen_y = CENTER_Y * (1.0 - (vm[4]*x + vm[5]*y + vm[6]*z + vm[7]) * inv_w)
    return [screen_x, screen_y, w]

def restore_on_exit():
    global pm, client_base
    if not pm or not client_base: return
    try:
        local_p = pm.read_longlong(client_base + OFFSETS['dwLocalPlayerPawn'])
        if local_p:
            cam = pm.read_longlong(local_p + OFFSETS['m_pCameraServices'])
            if cam: pm.write_uint(cam + OFFSETS['m_iFOV'], 90) 
            ctrl = pm.read_longlong(client_base + OFFSETS['dwLocalPlayerController'])
            if ctrl: pm.write_uint(ctrl + OFFSETS['m_iDesiredFOV'], 90)
                
        elist = pm.read_longlong(client_base + OFFSETS['dwEntityList'])
        for i in range(64, 1024):
            entry = pm.read_longlong(elist + 0x8 * ((i & 0x7FFF) >> 9) + 0x10)
            if not entry: continue
            entity = pm.read_longlong(entry + 0x70 * (i & 0x1FF))
            if entity:
                ent_id = pm.read_longlong(entity + 0x10)
                name_ptr = pm.read_longlong(ent_id + 0x20)
                d_name = pm.read_string(name_ptr, 32)
                if "env_sky" in d_name:
                    pm.write_bytes(entity + OFFSETS['m_vTintColorLightingOnly'], struct.pack('BBBB', 255, 255, 255, 255), 4)
                    break
    except: pass

def matrix_thread():
    global pm, client_base
    while cfg.running:
        if pm and client_base:
            try:
                vm_buff = pm.read_bytes(client_base + OFFSETS['dwViewMatrix'], 64)
                with cfg.lock:
                    cfg.view_matrix = struct.unpack('16f', vm_buff)
            except: pass
        time.sleep(0.0001)

def memory_thread():
    global pm, client_base
    while cfg.running:
        if not pm:
            try:
                pm = pymem.Pymem("cs2.exe")
                client_base = pymem.process.module_from_name(pm.process_handle, "client.dll").lpBaseOfDll
            except:
                time.sleep(1)
                continue
        try:
            elist = pm.read_longlong(client_base + OFFSETS['dwEntityList'])
            local_p = pm.read_longlong(client_base + OFFSETS['dwLocalPlayerPawn'])
            if not local_p: continue
            
            try:
                local_scene = pm.read_longlong(local_p + OFFSETS['m_pGameSceneNode'])
                if local_scene:
                    cfg.local_pos = struct.unpack('fff', pm.read_bytes(local_scene + OFFSETS['m_vecAbsOrigin'], 12))
            except: pass

            cfg.local_team = pm.read_int(local_p + OFFSETS['m_iTeamNum'])
            temp_ents = []
            local_idx = -1
            
            for i in range(1, 64):
                try:
                    entry = pm.read_longlong(elist + 0x8 * ((i & 0x7FFF) >> 9) + 0x10)
                    if not entry: continue
                    ctrl = pm.read_longlong(entry + 0x70 * (i & 0x1FF))
                    if not ctrl: continue
                    
                    pawn_h = pm.read_uint(ctrl + OFFSETS['m_hPlayerPawn'])
                    if not pawn_h: continue
                    
                    pawn = pm.read_longlong(pm.read_longlong(elist + 0x8 * ((pawn_h & 0x7FFF) >> 9) + 0x10) + 0x70 * (pawn_h & 0x1FF))
                    
                    if pawn == local_p:
                        local_idx = i - 1; continue
                        
                    if not pawn or pm.read_int(pawn + OFFSETS['m_iTeamNum']) == cfg.local_team: continue
                        
                    hp = pm.read_int(pawn + OFFSETS['m_iHealth'])
                    if hp <= 0 or hp > 100: continue
                        
                    mask = pm.read_longlong(pawn + OFFSETS['m_entitySpottedState'] + OFFSETS['m_bSpottedByMask'])
                    is_vis = False
                    if local_idx != -1: is_vis = (mask & (1 << local_idx)) != 0

                    scene = pm.read_longlong(pawn + OFFSETS['m_pGameSceneNode'])
                    bones_ptr = pm.read_longlong(scene + OFFSETS['m_modelState'] + 0x80)
                    raw_bones = pm.read_bytes(bones_ptr, 32 * 30)
                    
                    bones_3d = {}
                    for b_idx in [6, 5, 4, 0, 9, 10, 11, 13, 14, 15, 22, 23, 24, 25, 26, 27]:
                        offset = b_idx * 32
                        x, y, z = struct.unpack_from('fff', raw_bones, offset)
                        bones_3d[b_idx] = (x, y, z)
                    
                    dist_m = 0
                    if cfg.local_pos != (0.0, 0.0, 0.0) and 0 in bones_3d:
                        ex, ey, ez = bones_3d[0]
                        lx, ly, lz = cfg.local_pos
                        dist_3d = math.sqrt((ex - lx)**2 + (ey - ly)**2 + (ez - lz)**2)
                        dist_m = int(dist_3d * 0.0254)

                    p_name = cfg.name_cache.get(ctrl)
                    if not p_name:
                        try:
                            n_addr = pm.read_longlong(ctrl + OFFSETS['m_sSanitizedPlayerName'])
                            if n_addr: 
                                p_name = pm.read_string(n_addr, 32)
                                cfg.name_cache[ctrl] = p_name
                        except: p_name = "Bilinmeyen"

                    w_name, ammo = "Yok", -1
                    try:
                        wpn_ptr_active = pm.read_longlong(pawn + OFFSETS['m_pClippingWeapon'])
                        if wpn_ptr_active > 0:
                            wid = pm.read_short(wpn_ptr_active + OFFSETS['m_AttributeManager'] + 80 + OFFSETS['m_iItemDefinitionIndex'])
                            w_name = WEAPON_MAP.get(wid, f"ID:{wid}")
                            ammo = pm.read_int(wpn_ptr_active + OFFSETS['m_iClip1'])
                    except: pass
                    
                    player_bombs = []
                    if cfg.inventory_esp:
                        try:
                            wpn_srv = pm.read_longlong(pawn + OFFSETS['m_pWeaponServices'])
                            if wpn_srv:
                                wpn_count = pm.read_int(wpn_srv + OFFSETS['m_hMyWeapons'])
                                if 0 < wpn_count <= 10: 
                                    wpn_list_ptr = pm.read_longlong(wpn_srv + OFFSETS['m_hMyWeapons'] + 0x8)
                                    for w_idx in range(wpn_count):
                                        wpn_handle = pm.read_uint(wpn_list_ptr + (w_idx * 4))
                                        if wpn_handle:
                                            wpn_ent_ptr = pm.read_longlong(elist + 0x8 * ((wpn_handle & 0x7FFF) >> 9) + 0x10)
                                            w_pawn = pm.read_longlong(wpn_ent_ptr + 0x70 * (wpn_handle & 0x1FF))
                                            if w_pawn:
                                                w_id = pm.read_short(w_pawn + OFFSETS['m_AttributeManager'] + 80 + OFFSETS['m_iItemDefinitionIndex'])
                                                if w_id in BOMB_NAMES:
                                                    b_isim = BOMB_NAMES[w_id]
                                                    if b_isim not in player_bombs:
                                                        player_bombs.append(b_isim)
                        except: pass

                    temp_ents.append({
                        'bones_3d': bones_3d, 'hp': hp, 'w': w_name, 'ammo': ammo,
                        'n': p_name, 'visible': is_vis, 'ar': pm.read_int(pawn + OFFSETS['m_ArmorValue']),
                        'dist': dist_m,
                        'bombs': player_bombs 
                    })
                except: continue

            with cfg.lock: cfg.entities = temp_ents
        except: pass
        time.sleep(0.001)

def world_thread():
    global pm, client_base
    prev_sky_tint = False
    
    while cfg.running:
        if pm and client_base:
            try:
                elist = pm.read_longlong(client_base + OFFSETS['dwEntityList'])
                if not elist: continue
                
                temp_grenades = []
                temp_c4 = [] 
                if len(cfg.entity_cache) > 2000: cfg.entity_cache.clear()
                
                current_trails = cfg.grenade_trails.copy()
                active_grenade_ids = set()
                
                c4_found_vip = False
                c4_ticking = False
                c4_defused = False
                c4_being_defused = False
                
                if 'dwPlantedC4' in OFFSETS and OFFSETS['dwPlantedC4'] != 0:
                    try:
                        planted_c4_ptr = pm.read_longlong(client_base + OFFSETS['dwPlantedC4'])
                        if planted_c4_ptr:
                            planted_c4_ent = pm.read_longlong(planted_c4_ptr)
                            if planted_c4_ent:
                                scene = pm.read_longlong(planted_c4_ent + OFFSETS['m_pGameSceneNode'])
                                if scene:
                                    x, y, z = struct.unpack('fff', pm.read_bytes(scene + OFFSETS['m_vecAbsOrigin'], 12))
                                    temp_c4.append({'pos': (x, y, z)})
                                    c4_found_vip = True
                                    
                                    c4_ticking = pm.read_bool(planted_c4_ent + OFFSETS['m_bBombTicking'])
                                    c4_defused = pm.read_bool(planted_c4_ent + OFFSETS['m_bBombDefused'])
                                    c4_being_defused = pm.read_bool(planted_c4_ent + OFFSETS['m_bBeingDefused'])
                    except: pass

                for i in range(64, 1024):
                    try:
                        entry = pm.read_longlong(elist + 0x8 * ((i & 0x7FFF) >> 9) + 0x10)
                        if not entry: continue
                        
                        entity = pm.read_longlong(entry + 0x70 * (i & 0x1FF))
                        if not entity: continue
                        
                        ent_id = pm.read_longlong(entity + 0x10)
                        if not ent_id: continue
                        
                        d_name = cfg.entity_cache.get(ent_id)
                        if not d_name:
                            name_ptr = pm.read_longlong(ent_id + 0x20)
                            d_name = pm.read_string(name_ptr, 32)
                            cfg.entity_cache[ent_id] = d_name
                            
                        d_name_lower = d_name.lower()
                        
                        if "planted_c4" in d_name_lower and not c4_found_vip:
                            scene = pm.read_longlong(entity + OFFSETS['m_pGameSceneNode'])
                            if scene:
                                x, y, z = struct.unpack('fff', pm.read_bytes(scene + OFFSETS['m_vecAbsOrigin'], 12))
                                temp_c4.append({'pos': (x, y, z)})
                                
                                try:
                                    c4_ticking = pm.read_bool(entity + OFFSETS['m_bBombTicking'])
                                    c4_defused = pm.read_bool(entity + OFFSETS['m_bBombDefused'])
                                    c4_being_defused = pm.read_bool(entity + OFFSETS['m_bBeingDefused'])
                                except: pass
                                
                        elif "projectile" in d_name_lower:
                            scene = pm.read_longlong(entity + OFFSETS['m_pGameSceneNode'])
                            
                            x, y, z = struct.unpack('fff', pm.read_bytes(scene + OFFSETS['m_vecAbsOrigin'], 12))
                            
                            is_moving = False
                            if ent_id in current_trails and len(current_trails[ent_id]) > 0:
                                last_x, last_y, last_z = current_trails[ent_id][-1]
                                if abs(x - last_x) > 1.0 or abs(y - last_y) > 1.0 or abs(z - last_z) > 1.0:
                                    is_moving = True
                            else:
                                is_moving = True
                            
                            if is_moving:
                                active_grenade_ids.add(ent_id)
                                
                            g_name, g_color = "Bomba", (1.0, 1.0, 1.0, 1.0)
                            if "hegrenade" in d_name_lower: g_name, g_color = "[HE]", (1.0, 0.0, 0.0, 1.0)
                            elif "flash" in d_name_lower: g_name, g_color = "[KOR]", (1.0, 1.0, 0.0, 1.0)
                            elif "smoke" in d_name_lower: g_name, g_color = "[SIS]", (0.0, 1.0, 1.0, 1.0)
                            elif "molotov" in d_name_lower or "incendiary" in d_name_lower: g_name, g_color = "[ATES]", (1.0, 0.5, 0.0, 1.0)
                            
                            if is_moving:
                                temp_grenades.append({'id': ent_id, 'pos': (x, y, z), 'name': g_name, 'color': g_color})
                                
                                if cfg.grenade_tracer:
                                    if ent_id not in current_trails:
                                        current_trails[ent_id] = []
                                    current_pos = (x, y, z)
                                    if not current_trails[ent_id] or current_trails[ent_id][-1] != current_pos:
                                        current_trails[ent_id].append(current_pos)
                                    if len(current_trails[ent_id]) > 150: 
                                        current_trails[ent_id].pop(0)
                        
                        elif "env_sky" in d_name_lower:
                            if cfg.skybox_tint:
                                r, g_val, b = int(cfg.sky_color[0]*255), int(cfg.sky_color[1]*255), int(cfg.sky_color[2]*255)
                                pm.write_bytes(entity + OFFSETS['m_vTintColorLightingOnly'], struct.pack('BBBB', r, g_val, b, 255), 4)
                                prev_sky_tint = True
                            elif prev_sky_tint:
                                pm.write_bytes(entity + OFFSETS['m_vTintColorLightingOnly'], struct.pack('BBBB', 255, 255, 255, 255), 4) 
                                prev_sky_tint = False
                                
                    except: continue

                new_trails = {k: v for k, v in current_trails.items() if k in active_grenade_ids}

                with cfg.lock:
                    cfg.grenades = temp_grenades
                    cfg.c4_items = temp_c4 
                    cfg.grenade_trails = new_trails
                    
                    if c4_ticking and not cfg.bomb_is_ticking:
                        cfg.bomb_planted_time = time.time() 
                        
                    cfg.bomb_is_ticking = c4_ticking
                    cfg.bomb_is_defused = c4_defused
                    cfg.bomb_being_defused = c4_being_defused
                    
            except: pass
        time.sleep(0.02) 

def combat_thread():
    global pm, client_base
    old_punch = {"x": 0.0, "y": 0.0}
    is_firing = False
    rcs_start = 0
    
    while cfg.running:
        try:
            hwnd_cs2 = win32gui.FindWindow(None, "Counter-Strike 2")
            if win32gui.GetForegroundWindow() != hwnd_cs2:
                time.sleep(0.1); is_firing = False; continue
        except: pass

        if cfg.rcs_enabled and not cfg.menu_open and pm and client_base:
            if win32api.GetAsyncKeyState(0x01) < 0:
                if not is_firing:
                    is_firing = True
                    rcs_start = time.time()
                    old_punch = {"x": 0.0, "y": 0.0}
                
                if time.time() - rcs_start > 0.1:
                    try:
                        local_p = pm.read_longlong(client_base + OFFSETS['dwLocalPlayerPawn'])
                        if local_p and pm.read_int(local_p + OFFSETS['m_iShotsFired']) > 1:
                            px = pm.read_float(local_p + OFFSETS['m_aimPunchAngle'])
                            py = pm.read_float(local_p + OFFSETS['m_aimPunchAngle'] + 4)
                            dx = (py - old_punch["y"]) * cfg.rcs_strength * 20.0
                            dy = (px - old_punch["x"]) * cfg.rcs_strength * 20.0
                            win32api.mouse_event(win32con.MOUSEEVENTF_MOVE, int(-dx), int(dy), 0, 0)
                            old_punch = {"x": px, "y": py}
                    except: pass
            else:
                is_firing = False
                old_punch = {"x": 0.0, "y": 0.0}
        time.sleep(0.005)

def extra_thread():
    global pm, client_base
    prev_fov_changer = False
    
    while cfg.running:
        if pm and client_base:
            try:
                local_p = pm.read_longlong(client_base + OFFSETS['dwLocalPlayerPawn'])
                if local_p:
                    if cfg.no_flash: 
                        if OFFSETS.get('m_flFlashDuration', 0) != 0:
                            pm.write_float(local_p + OFFSETS['m_flFlashDuration'], 0.0)
                    
                    hp = pm.read_int(local_p + OFFSETS['m_iHealth'])
                    if hp > 0: 
                        try: is_scoped = pm.read_bool(local_p + OFFSETS['m_bIsScoped'])
                        except: is_scoped = False

                        cam = pm.read_longlong(local_p + OFFSETS['m_pCameraServices'])
                        ctrl = pm.read_longlong(client_base + OFFSETS['dwLocalPlayerController'])
                        
                        if cfg.fov_changer:
                            if not is_scoped:
                                if cam: pm.write_uint(cam + OFFSETS['m_iFOV'], int(cfg.custom_fov))
                                if ctrl: pm.write_uint(ctrl + OFFSETS['m_iDesiredFOV'], int(cfg.custom_fov))
                        elif prev_fov_changer: 
                            if cam: pm.write_uint(cam + OFFSETS['m_iFOV'], 90)
                            if ctrl: pm.write_uint(ctrl + OFFSETS['m_iDesiredFOV'], 90)
                            
                        prev_fov_changer = cfg.fov_changer
            except: pass
        time.sleep(0.01) 

def aimbot_thread():
    AIM_KEYS = [0x01, 0x02, 0x04, 0x05, 0x06, 0x12, 0x14] 
    BONE_MAP = {0: 6, 1: 5, 2: 4, 3: 0} 
    
    while cfg.running:
        if cfg.aim_enabled and not cfg.menu_open:
            try:
                if win32gui.GetForegroundWindow() != win32gui.FindWindow(None, "Counter-Strike 2"):
                    time.sleep(0.1); continue
            except: pass
            
            key = AIM_KEYS[cfg.aim_key_idx] if cfg.aim_key_idx < len(AIM_KEYS) else 0x01
            
            if win32api.GetAsyncKeyState(key) < 0:
                best_val = float('inf')
                target = None
                with cfg.lock:
                    ents = list(cfg.entities)
                    vm = list(cfg.view_matrix)
                
                target_bone_id = BONE_MAP.get(cfg.aim_bone, 6)
                
                punch_x, punch_y = 0.0, 0.0
                if cfg.aim_recoil_comp and pm and client_base:
                    try:
                        local_p = pm.read_longlong(client_base + OFFSETS['dwLocalPlayerPawn'])
                        if local_p and pm.read_int(local_p + OFFSETS['m_iShotsFired']) > 0:
                            punch_x = pm.read_float(local_p + OFFSETS['m_aimPunchAngle'])
                            punch_y = pm.read_float(local_p + OFFSETS['m_aimPunchAngle'] + 4)
                    except: pass
                
                cross_x = CENTER_X - (punch_y * cfg.rcs_val_x)
                cross_y = CENTER_Y + (punch_x * cfg.rcs_val_y)
                
                for e in ents:
                    if cfg.aim_visible_only and not e['visible']: continue
                    if target_bone_id not in e['bones_3d']: continue
                    
                    s = w2s(*e['bones_3d'][target_bone_id], vm)
                    if s:
                        scr_x, scr_y = s[0] + cfg.fix_x, s[1] + cfg.fix_y
                        fov_dist = math.hypot(scr_x - cross_x, scr_y - cross_y)
                        
                        if fov_dist < cfg.aim_fov:
                            val = fov_dist 
                            if cfg.aim_priority == 1: val = s[2] 
                            elif cfg.aim_priority == 2: val = e['hp'] 
                            
                            if val < best_val:
                                best_val = val
                                target = (scr_x, scr_y, fov_dist, e['visible'])
                                
                if target:
                    dx, dy = (target[0] - cross_x) * cfg.aim_sens, (target[1] - cross_y) * cfg.aim_sens
                    mx, my = int(dx / cfg.aim_smooth), int(dy / cfg.aim_smooth)
                    
                    if mx != 0 or my != 0: win32api.mouse_event(win32con.MOUSEEVENTF_MOVE, mx, my, 0, 0)
                        
                    if cfg.aim_auto_shoot and key != 0x01 and target[2] < 15.0 and target[3]:
                        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTDOWN, 0, 0, 0, 0)
                        time.sleep(0.01)
                        win32api.mouse_event(win32con.MOUSEEVENTF_LEFTUP, 0, 0, 0, 0)
                        
        time.sleep(0.001)

def set_premium_style():
    style = imgui.get_style()
    style.window_rounding = 6.0
    style.colors[imgui.COLOR_WINDOW_BACKGROUND] = [0.05, 0.05, 0.05, 0.98]
    style.colors[imgui.COLOR_BORDER] = [0.12, 0.12, 0.12, 1.00]
    style.colors[imgui.COLOR_TEXT] = [0.90, 0.90, 0.90, 1.00]

def main():
    if not glfw.init(): return
    glfw.window_hint(glfw.TRANSPARENT_FRAMEBUFFER, glfw.TRUE)
    glfw.window_hint(glfw.DECORATED, glfw.FALSE)
    glfw.window_hint(glfw.FLOATING, glfw.TRUE)
    glfw.window_hint(glfw.RESIZABLE, glfw.FALSE)
    
    window = glfw.create_window(W_WIDTH, W_HEIGHT - 1, "CS2 Premium", None, None)
    glfw.set_window_pos(window, 0, 0)
    glfw.make_context_current(window)
    glfw.swap_interval(0) 
    
    hwnd = glfw.get_win32_window(window)
    ex_style = win32con.WS_EX_LAYERED | win32con.WS_EX_TOPMOST | win32con.WS_EX_TOOLWINDOW | win32con.WS_EX_TRANSPARENT
    win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, ex_style)
    
    imgui.create_context()
    impl = GlfwRenderer(window)
    set_premium_style()
    imgui.get_io().font_global_scale = 1.2
    
    initial_offset_check()
    
    for t in [matrix_thread, memory_thread, world_thread, combat_thread, extra_thread, aimbot_thread]:
        Thread(target=t, daemon=True).start()

    prev_ins = False

    while not glfw.window_should_close(window):
        if win32api.GetAsyncKeyState(win32con.VK_END) & 0x8000: 
            restore_on_exit()
            cfg.running = False
            break
        
        glfw.poll_events()
        impl.process_inputs()
        
        curr_ins = (win32api.GetAsyncKeyState(0x2D) & 0x8000) != 0
        if curr_ins and not prev_ins:
            cfg.menu_open = not cfg.menu_open
            st = win32gui.GetWindowLong(hwnd, win32con.GWL_EXSTYLE)
            if not cfg.menu_open: st |= win32con.WS_EX_TRANSPARENT 
            else: st &= ~win32con.WS_EX_TRANSPARENT 
            win32gui.SetWindowLong(hwnd, win32con.GWL_EXSTYLE, st)
            win32gui.SetWindowPos(hwnd, win32con.HWND_TOPMOST, 0, 0, 0, 0, win32con.SWP_NOMOVE | win32con.SWP_NOSIZE)
        prev_ins = curr_ins
            
        imgui.new_frame()
        dl = imgui.get_background_draw_list()
        
        if cfg.show_fps:
            fps_val = int(imgui.get_io().framerate)
            dl.add_text(15, 15, 0xFF00FF00, f"CS2 Premium | FPS: {fps_val}")
        
        if cfg.menu_open:
            imgui.set_next_window_size(700, 480) 
            imgui.begin("CS2 Premium", True, imgui.WINDOW_NO_COLLAPSE | imgui.WINDOW_NO_RESIZE)
            
            imgui.begin_child("Sidebar", 140, 0, True)
            imgui.dummy(0, 10)
            if imgui.button("  GORSEL  ", 120, 40): cfg.tab_index = 0
            imgui.dummy(0, 5)
            if imgui.button("  AIMBOT  ", 120, 40): cfg.tab_index = 1
            imgui.dummy(0, 5)
            if imgui.button("  EKSTRA  ", 120, 40): cfg.tab_index = 2
            imgui.dummy(0, 5)
            if imgui.button("  AYARLAR ", 120, 40): cfg.tab_index = 3
            imgui.end_child()
            imgui.same_line()
            imgui.begin_child("Content", 0, 0, True)
            
            if cfg.tab_index == 0:
                imgui.text_colored("ESP KONTROLLERİ", 0.8, 0.8, 0.8, 1.0)
                imgui.separator()
                imgui.columns(2, "esp_cols", False)
                _, cfg.esp_enabled = imgui.checkbox("ESP Master", cfg.esp_enabled)
                _, cfg.box = imgui.checkbox("2D Kutu", cfg.box)
                _, cfg.skeleton = imgui.checkbox("Iskelet (VisCheck)", cfg.skeleton)
                _, cfg.head = imgui.checkbox("Kafa Yuvarlagi", cfg.head)
                _, cfg.distance_esp = imgui.checkbox("Mesafe Gosterici", cfg.distance_esp)
                _, cfg.inventory_esp = imgui.checkbox("Dusman Cantasi (Bombalar)", cfg.inventory_esp)
                
                imgui.dummy(0, 5)
                imgui.text_colored("BİLGİ (INFO)", 0.5, 0.8, 1.0, 1.0)
                _, cfg.grenade_esp = imgui.checkbox("Bomba Isimleri", cfg.grenade_esp)
                _, cfg.grenade_tracer = imgui.checkbox("Bomba Ucus Izi (Tracer)", cfg.grenade_tracer)
                _, cfg.c4_esp = imgui.checkbox("C4 Gosterici (Red Dot)", cfg.c4_esp)
                _, cfg.c4_timer_ui = imgui.checkbox("C4 Patlama Sayaci (Timer)", cfg.c4_timer_ui)
                
                imgui.next_column()
                _, cfg.health = imgui.checkbox("Can Bari", cfg.health)
                _, cfg.armor = imgui.checkbox("Zirh Bari", cfg.armor)
                _, cfg.name = imgui.checkbox("Oyuncu Ismi", cfg.name)
                _, cfg.weapon = imgui.checkbox("Silah Ismi", cfg.weapon)
                _, cfg.ammo = imgui.checkbox("Mermi Sayisi", cfg.ammo)
                _, cfg.snaplines = imgui.checkbox("Cizgiler", cfg.snaplines)
                imgui.columns(1)

            elif cfg.tab_index == 1:
                imgui.text_colored("GELİŞMİŞ AIMBOT (COMPLETE AIM)", 0.8, 0.8, 0.8, 1.0)
                imgui.separator()
                _, cfg.aim_enabled = imgui.checkbox("Aimbot Master", cfg.aim_enabled)
                _, cfg.aim_key_idx = imgui.combo("Tetikleyici Tus", cfg.aim_key_idx, ["Sol Tik", "Sag Tik", "Orta Tik", "Fare Yan 1", "Fare Yan 2", "ALT Tusu", "Caps Lock"])
                
                imgui.dummy(0, 5)
                imgui.text_colored("HEDEFLEME ZEKASI", 0.5, 0.8, 1.0, 1.0)
                _, cfg.aim_bone = imgui.combo("Nereye Nisan Alsin?", cfg.aim_bone, ["Kafa (Head)", "Boyun (Neck)", "Govde (Chest)", "Karin (Stomach)"])
                _, cfg.aim_priority = imgui.combo("Hedef Onceligi", cfg.aim_priority, ["Crosshair'a En Yakin", "Bana En Yakin (Mesafe)", "En Az Cani Olan (HP)"])
                _, cfg.aim_visible_only = imgui.checkbox("Sadece Gorunen Dusmana Kilitlen", cfg.aim_visible_only)
                
                imgui.dummy(0, 5)
                imgui.text_colored("MEKANIK AYARLAR", 0.5, 0.8, 1.0, 1.0)
                _, cfg.draw_fov = imgui.checkbox("FOV Cemberini Goster", cfg.draw_fov)
                _, cfg.aim_fov = imgui.slider_float("Hedef Alani (FOV)", cfg.aim_fov, 10.0, 400.0)
                _, cfg.aim_smooth = imgui.slider_float("Yumusatma (Smooth)", cfg.aim_smooth, 1.0, 20.0)
                _, cfg.aim_auto_shoot = imgui.checkbox("Auto-Shoot (Sadece Görünürse Ateş Et)", cfg.aim_auto_shoot)
                
                imgui.dummy(0, 5)
                imgui.text_colored("MERMI ODAKLAMA", 0.2, 0.8, 0.2, 1.0)
                imgui.separator()
                _, cfg.aim_recoil_comp = imgui.checkbox("Mermi Hedeflemesi (0 Sekme)", cfg.aim_recoil_comp)
                if cfg.aim_recoil_comp:
                    _, cfg.rcs_val_x = imgui.slider_float("Geri Tepme Gucu (X)", cfg.rcs_val_x, 1.0, 40.0)
                    _, cfg.rcs_val_y = imgui.slider_float("Geri Tepme Gucu (Y)", cfg.rcs_val_y, 1.0, 40.0)

            elif cfg.tab_index == 2:
                imgui.text_colored("GIZLILIK & BILGI", 0.8, 0.8, 0.8, 1.0)
                imgui.separator()
                _, cfg.sniper_cross = imgui.checkbox("Sniper Noktasi", cfg.sniper_cross)
                _, cfg.show_fps = imgui.checkbox("Ekranda FPS Goster", cfg.show_fps) 
                
                imgui.dummy(0, 5)
                imgui.text_colored("TAKTİKSEL ISTIHBARAT", 1.0, 0.8, 0.0, 1.0)
                _, cfg.offscreen_arrows = imgui.checkbox("Ekran Disi Dusman Oklari", cfg.offscreen_arrows)
                if cfg.offscreen_arrows:
                    _, cfg.arrow_radius = imgui.slider_float("Ok Cember Genisligi", cfg.arrow_radius, 100.0, 500.0)
                    _, cfg.arrow_size = imgui.slider_float("Ok Boyutu", cfg.arrow_size, 5.0, 30.0)
                    
                _, cfg.proximity_alert = imgui.checkbox("Yakindaki Dusman Uyarisi (Alert)", cfg.proximity_alert)
                if cfg.proximity_alert:
                    _, cfg.proximity_radius = imgui.slider_float("Uyari Mesafesi (Metre)", cfg.proximity_radius, 5.0, 50.0)

                imgui.dummy(0, 5)
                imgui.text_colored("GORSEL MODIFIKASYONLAR", 0.8, 0.5, 1.0, 1.0)
                imgui.separator()
                _, cfg.no_flash = imgui.checkbox("No Flash (Korlugu Sil)", cfg.no_flash)
                _, cfg.skybox_tint = imgui.checkbox("Skybox Tint (Gokyuzu Rengi)", cfg.skybox_tint)
                if cfg.skybox_tint:
                    _, cfg.sky_color = imgui.color_edit3("Renk Secici", *cfg.sky_color)
                
                imgui.dummy(0, 5)
                _, cfg.fov_changer = imgui.checkbox("FOV Degistirici", cfg.fov_changer)
                if cfg.fov_changer: 
                    _, cfg.custom_fov = imgui.slider_int("Ozel FOV", cfg.custom_fov, 10, 300)

            elif cfg.tab_index == 3:
                imgui.text_colored("SISTEM & AYARLAR", 0.8, 0.8, 0.8, 1.0)
                imgui.separator()
                
                if imgui.button("OFSETLERI GUNCELLE (cs2-dumper.exe)", 300, 35):
                    Thread(target=run_dumper_thread, daemon=True).start()
                imgui.text_colored(update_status_msg, 1.0, 1.0, 0.0, 1.0)
                imgui.dummy(0, 10)
                
                if imgui.button("KAYDET", 200, 35): 
                    cfg.save()
                imgui.dummy(0, 10)
                
                _, cfg.box_width_scale = imgui.slider_float("Kutu Genisligi", cfg.box_width_scale, 0.2, 2.0)
                _, cfg.fix_x = imgui.slider_float("X Kaydir", cfg.fix_x, -300.0, 300.0)
                _, cfg.fix_y = imgui.slider_float("Y Kaydir", cfg.fix_y, -300.0, 300.0)
                
                imgui.separator()
                imgui.text("VISCHECK RENKLERI")
                _, cfg.color_skel_visible = imgui.color_edit4("Gorunur", *cfg.color_skel_visible)
                _, cfg.color_skel_invisible = imgui.color_edit4("Gorunmez", *cfg.color_skel_invisible)

            imgui.end_child()
            imgui.end()

        with cfg.lock: 
            ents = list(cfg.entities)
            grenades = list(cfg.grenades)
            trails = dict(cfg.grenade_trails)
            vm = list(cfg.view_matrix)
            c4s = list(cfg.c4_items) 
            
            ticking = cfg.bomb_is_ticking
            defused = cfg.bomb_is_defused
            being_defused = cfg.bomb_being_defused
            plant_time = cfg.bomb_planted_time

        if cfg.c4_timer_ui and ticking and not defused:
            time_passed = time.time() - plant_time
            time_left = max(0.0, 40.0 - time_passed)
            
            if time_left > 0:
                bar_width = 300
                bar_height = 15
                bar_x = CENTER_X - (bar_width / 2)
                bar_y = 50 
                
                dl.add_rect_filled(bar_x, bar_y, bar_x + bar_width, bar_y + bar_height, 0x99000000)
                fill_ratio = time_left / 40.0
                bar_color = imgui.get_color_u32_rgba(1.0 - fill_ratio, fill_ratio, 0.0, 1.0) 
                dl.add_rect_filled(bar_x, bar_y, bar_x + (bar_width * fill_ratio), bar_y + bar_height, bar_color)
                
                timer_text = f"C4 PATLAMASINA: {time_left:.1f}s"
                tw = imgui.calc_text_size(timer_text).x
                dl.add_text(CENTER_X - tw/2, bar_y - 20, 0xFFFFFFFF, timer_text)
                
                if being_defused:
                    defuse_txt = "DIKKAT: BOMBA COZULUYOR!"
                    dtw = imgui.calc_text_size(defuse_txt).x
                    txt_x = CENTER_X - dtw/2
                    txt_y = bar_y + 20
                    defuse_color = imgui.get_color_u32_rgba(0.0, 0.8, 1.0, 1.0)
                    
                    dl.add_text(txt_x - 1, txt_y, defuse_color, defuse_txt)
                    dl.add_text(txt_x + 1, txt_y, defuse_color, defuse_txt)
                    dl.add_text(txt_x, txt_y - 1, defuse_color, defuse_txt)
                    dl.add_text(txt_x, txt_y + 1, defuse_color, defuse_txt)
                    dl.add_text(txt_x, txt_y, imgui.get_color_u32_rgba(1.0, 1.0, 1.0, 1.0), defuse_txt)

        if cfg.proximity_alert:
            closest_dist = float('inf')
            for ent in ents:
                if ent['hp'] > 0 and ent['dist'] > 0 and ent['dist'] <= cfg.proximity_radius:
                    if ent['dist'] < closest_dist:
                        closest_dist = ent['dist']
            
            if closest_dist != float('inf'):
                warn_text = f"[ ! ] TEHLIKE: YAKINDA DUSMAN VAR ({closest_dist}m) [ ! ]"
                tw = imgui.calc_text_size(warn_text).x
                dl.add_rect_filled(CENTER_X - tw/2 - 10, CENTER_Y - 200, CENTER_X + tw/2 + 10, CENTER_Y - 170, imgui.get_color_u32_rgba(1.0, 0.0, 0.0, 0.6))
                dl.add_text(CENTER_X - tw/2, CENTER_Y - 192, 0xFFFFFFFF, warn_text)

        if cfg.offscreen_arrows and vm:
            for ent in ents:
                if ent['hp'] <= 0 or 0 not in ent['bones_3d']: continue
                x, y, z = ent['bones_3d'][0] 
                w = vm[12]*x + vm[13]*y + vm[14]*z + vm[15]
                inv_w = 1.0 / (w if w > 0.01 else -w)
                screen_x = CENTER_X * (1.0 + (vm[0]*x + vm[1]*y + vm[2]*z + vm[3]) * inv_w)
                screen_y = CENTER_Y * (1.0 - (vm[4]*x + vm[5]*y + vm[6]*z + vm[7]) * inv_w)
                
                if w < 0.01 or screen_x < 0 or screen_x > W_WIDTH or screen_y < 0 or screen_y > W_HEIGHT:
                    dx = screen_x - CENTER_X
                    dy = screen_y - CENTER_Y
                    if w < 0.01: 
                        dx = -dx
                        dy = -dy
                        
                    angle = math.atan2(dy, dx)
                    arrow_x = CENTER_X + math.cos(angle) * cfg.arrow_radius
                    arrow_y = CENTER_Y + math.sin(angle) * cfg.arrow_radius
                    size = cfg.arrow_size
                    p1_x = arrow_x + math.cos(angle) * size
                    p1_y = arrow_y + math.sin(angle) * size
                    p2_x = arrow_x + math.cos(angle + 2.5) * size
                    p2_y = arrow_y + math.sin(angle + 2.5) * size
                    p3_x = arrow_x + math.cos(angle - 2.5) * size
                    p3_y = arrow_y + math.sin(angle - 2.5) * size
                    
                    a_color = imgui.get_color_u32_rgba(0.0, 1.0, 0.0, 0.8) if ent['visible'] else imgui.get_color_u32_rgba(1.0, 0.0, 0.0, 0.8)
                    dl.add_triangle_filled(p1_x, p1_y, p2_x, p2_y, p3_x, p3_y, a_color)

        if cfg.sniper_cross: 
            dl.add_circle_filled(CENTER_X, CENTER_Y, 3, imgui.get_color_u32_rgba(1, 0, 0, 1))
        if cfg.draw_fov and cfg.aim_enabled: 
            dl.add_circle(CENTER_X, CENTER_Y, cfg.aim_fov, imgui.get_color_u32_rgba(1, 1, 1, 0.2), 64, 1.0)
             
        if cfg.c4_esp and vm:
            for c4 in c4s:
                p2d = w2s(*c4['pos'], vm)
                if p2d:
                    c_color = imgui.get_color_u32_rgba(1.0, 0.0, 0.0, 1.0) 
                    dl.add_circle_filled(p2d[0], p2d[1], 5, c_color)
                    txt = "[ C4 ]"
                    tw = imgui.calc_text_size(txt).x
                    dl.add_text(p2d[0] - tw/2, p2d[1] - 20, c_color, txt)

        if cfg.grenade_tracer and vm:
            for g in grenades:
                g_id = g['id']
                if g_id in trails and len(trails[g_id]) > 1:
                    g_col = g['color']
                    trail_col = imgui.get_color_u32_rgba(g_col[0], g_col[1], g_col[2], 0.7)
                    for i in range(len(trails[g_id]) - 1):
                        p1 = w2s(*trails[g_id][i], vm)
                        p2 = w2s(*trails[g_id][i+1], vm)
                        if p1 and p2: dl.add_line(p1[0], p1[1], p2[0], p2[1], trail_col, 2.0)

        if cfg.grenade_esp and vm:
            for g in grenades:
                if 'pos' in g:
                    pos_2d = w2s(*g['pos'], vm)
                    if pos_2d:
                        tw = imgui.calc_text_size(g['name']).x
                        c = imgui.get_color_u32_rgba(*g['color'])
                        dl.add_circle_filled(pos_2d[0], pos_2d[1], 4, c)
                        dl.add_text(pos_2d[0] - tw/2, pos_2d[1] - 15, c, g['name'])

        if cfg.esp_enabled and vm:
            for ent in ents:
                if 6 not in ent['bones_3d']: continue
                h_2d, f_2d = w2s(*ent['bones_3d'][6], vm), w2s(*ent['bones_3d'][0], vm)
                
                if not h_2d or not f_2d: continue
                
                h_2d[0] += cfg.fix_x; h_2d[1] += cfg.fix_y
                f_2d[0] += cfg.fix_x; f_2d[1] += cfg.fix_y
                
                h = f_2d[1] - h_2d[1]; w = h * cfg.box_width_scale
                x1, y1 = h_2d[0] - w/2, h_2d[1] - h*cfg.box_top_margin
                x2, y2 = h_2d[0] + w/2, f_2d[1] + h*cfg.box_bot_margin
                
                if cfg.box: dl.add_rect(x1, y1, x2, y2, imgui.get_color_u32_rgba(*cfg.color_box), 4.0, 1.5)

                if cfg.skeleton:
                    c_skel = imgui.get_color_u32_rgba(*cfg.color_skel_visible) if ent['visible'] else imgui.get_color_u32_rgba(*cfg.color_skel_invisible)
                    for s, e in SKEL_LINES:
                        if s in ent['bones_3d'] and e in ent['bones_3d']:
                            s2, e2 = w2s(*ent['bones_3d'][s], vm), w2s(*ent['bones_3d'][e], vm)
                            if s2 and e2: dl.add_line(s2[0]+cfg.fix_x, s2[1]+cfg.fix_y, e2[0]+cfg.fix_x, e2[1]+cfg.fix_y, c_skel, 1.2)
                
                if cfg.head: dl.add_circle(h_2d[0], h_2d[1], h * 0.08, imgui.get_color_u32_rgba(*cfg.color_head), 20, 1.5)
                
                if cfg.health:
                    hp_ratio = ent['hp'] / 100.0
                    dl.add_rect_filled(x1 - 6, y1, x1 - 2, y2, 0x99000000)
                    dl.add_rect_filled(x1 - 6, y2 - (y2-y1)*hp_ratio, x1 - 2, y2, imgui.get_color_u32_rgba(1-hp_ratio, hp_ratio, 0, 1))
                    
                if cfg.armor:
                    ar_pct = min(ent['ar'] / 100.0, 1.0)
                    dl.add_rect_filled(x2 + 2, y1, x2 + 6, y2, imgui.get_color_u32_rgba(0,0,0,0.6))
                    dl.add_rect_filled(x2 + 2, y2 - (y2-y1)*ar_pct, x2 + 6, y2, imgui.get_color_u32_rgba(0.0, 0.5, 1.0, 1.0))
                    
                y_alt = 2
                if (cfg.weapon and ent['w']) or (cfg.ammo and ent['ammo'] >= 0) or cfg.distance_esp:
                    w_text = ent['w'] if cfg.weapon else ""
                    if cfg.ammo and ent['ammo'] >= 0: w_text += f" [{ent['ammo']}]" if w_text else f"[{ent['ammo']}]"
                    if cfg.distance_esp and ent['dist'] > 0:
                        w_text += f" [{ent['dist']}m]" if w_text else f"[{ent['dist']}m]"
                        
                    tw = imgui.calc_text_size(w_text).x
                    dl.add_text(x1 + (w-tw)/2, y2 + y_alt, 0xFFFFFFFF, w_text)
                    y_alt += 15
                
                if cfg.inventory_esp and len(ent['bombs']) > 0:
                    b_text = " | ".join(ent['bombs'])
                    tw_b = imgui.calc_text_size(b_text).x
                    dl.add_text(x1 + (w-tw_b)/2, y2 + y_alt, imgui.get_color_u32_rgba(1.0, 0.5, 0.0, 1.0), b_text)
                    y_alt += 15

                if cfg.name and ent['n']:
                    ts = imgui.calc_text_size(ent['n']).x
                    dl.add_text(x1 + (w-ts)/2, y1 - 15, 0xFFFFFFFF, ent['n'])

        gl.glClearColor(0.0, 0.0, 0.0, 0.0)
        gl.glClear(gl.GL_COLOR_BUFFER_BIT)
        imgui.render()
        impl.render(imgui.get_draw_data())
        glfw.swap_buffers(window)
        
    glfw.terminate()
    sys.exit()

if __name__ == "__main__": 
    main()