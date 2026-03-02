# offsets.py
# CS2 ULTIMATE MASTER OFFSET LISTESI

OFFSETS = {
    # ==========================================
    # 1. GLOBAL OFSETLER (offsets.json)
    # ==========================================
    'dwEntityList': 38449608,
    'dwLocalPlayerPawn': 33970928,
    'dwLocalPlayerController': 36635016, 
    'dwViewMatrix': 36749024,
    'dwGlobalVars': 0,               # Oyunun ana saat/zaman damgasi
    
    # Hareket ve Eylem (Movement & Actions)
    'dwForceJump': 36762304,
    'dwForceAttack': 0,              # Triggerbot / Aimbot Auto-Shoot icin
    'dwForceAttack2': 0,
    'dwForceBackward': 0,
    'dwForceForward': 0,
    'dwForceLeft': 0,
    'dwForceRight': 0,
    'dwForceCrouch': 0,
    
    # VIP Obje Taramalari
    'dwPlantedC4': 0,
    'dwGameRules': 0,

    # ==========================================
    # 2. OYUNCU (PLAYER) OFSETLERI (client_dll.json)
    # ==========================================
    'm_iTeamNum': 1011,
    'm_iHealth': 852,
    'm_ArmorValue': 10028,
    'm_lifeState': 856,              # Yasiyor mu, ölu mu?
    'm_fFlags': 1024,                # Yerde mi, havada mi? (Bhop)
    'm_vecVelocity': 1000,           # Hareket Yönü ve Hizi
    'm_pGameSceneNode': 824,         # 3D Pozisyon Verisi
    'm_vecAbsOrigin': 208,           # Ayak Koordinatlari
    'm_modelState': 352,             # Kemikler (Iskelet ESP)
    'm_hPlayerPawn': 2316,
    'm_sSanitizedPlayerName': 2144,
    
    # Gorus ve Aimbot Verileri
    'm_angEyeAngles': 5840,          # Bakis Yonu (ViewAngles - Lazer cizimi icin)
    'm_aimPunchAngle': 5836,         # Geri Tepme (Recoil/RCS)
    'm_iShotsFired': 9996,           # Ates Edilen Mermi Sayisi
    'm_pCameraServices': 5136,       # FOV Yonetimi
    'm_iFOV': 656, 
    'm_iDesiredFOV': 1932,
    
    # Gorunurluk ve Radar
    'm_entitySpottedState': 9952,    # VisCheck Ana Ofset
    'm_bSpottedByMask': 12,          # Kimler goruyor?
    'm_bSpotted': 8,                 # RADAR HACK (Oyunda gorundu mu?)

    # ==========================================
    # 3. SILAH VE ENVANTER (WEAPON & INVENTORY)
    # ==========================================
    'm_pWeaponServices': 4360,       # Canta/Envanter Ana Ofseti
    'm_hMyWeapons': 64,              # Sahip Olunan Tum Silahlar
    'm_pClippingWeapon': 15808,      # Elindeki Aktif Silah
    'm_AttributeManager': 4984,   
    'm_Item': 80,                 
    'm_iItemDefinitionIndex': 442,   # Silah ID'si (Orn: AWP = 9)
    'm_iClip1': 6352,                # Sarjordeki Mermi
    'm_bIsScoped': 9976,             # Durbun Acik mi? (Sniper Hilesi Icin)
    
    # ==========================================
    # 4. TAKTIKSEL ISTIHBARAT (SPECTATOR & TRIGGER)
    # ==========================================
    'm_hObserverTarget': 10000,      # IZLEYICI GORME (Kimi izliyor?)
    'm_iObserverMode': 9980,         # Nasil izliyor? (1st person, 3rd person vs.)
    'm_iIDEntIndex': 5876,           # TRIGGERBOT (Crosshair'in ustundeki adamin ID'si)

    # ==========================================
    # 5. DUNYA VE OBJELER (WORLD & EFFECTS)
    # ==========================================
    # Bomba (C4) Sayaci
    'm_bBombTicking': 12928,         
    'm_bBeingDefused': 12948,        
    'm_bBombDefused': 12964,         
    'm_flC4Blow': 0,                 # Patlama Saniyesi (Tam sayac icin)
    'm_flDefuseCountDown': 0,        # Cozulme Saniyesi
    'm_flTimerLength': 0,            # Sayac Uzunlugu
    
    # Gorsel Efektler
    'm_flFlashDuration': 5624,       # No-Flash
    'm_vSmokeDetonationPos': 5224,   # Rekabetci Smoke Silici (Banishment)
    'm_vTintColorLightingOnly': 3741,# Gokyuzu Rengi
    'm_tintColor': 0                 # Gokyuzu Rengi Yedek
}