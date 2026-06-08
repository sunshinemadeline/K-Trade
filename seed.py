import sqlite3

conn = sqlite3.connect("database.db")
c = conn.cursor()

cards = [
    ("Stray Kids", "Hyunjin", "In Life", "Double-sided", "images/skz_hyunjin_inlife_double-sided.jpg"),
    ("Stray Kids", "Felix", "Noeasy", "Limited", "images/skz_felix_noeasy_limited.jpg"),
    ("BTS", "Jungkook", "Butter", "Cream Ver", "images/bts_jungkook_butter_creamver.jpg"),
    ("BTS", "V", "Proof", "Standard", "images/bts_v_proof_standard.jpg"),
    ("Twice", "Nayeon", "Formula of Love", "Result File Ver", "images/twice_nayeon_formulaoflove_resultfilever.jpg"),
    ("Twice", "Sana", "Ready To Be", "Digipack", "images/twice_sana_readytobe_digipack.jpg"),
    ("NewJeans", "Haerin", "Get Up", "Beach Bag Ver", "images/newjeans_haerin_getup_beachbagver.jpg"),
    ("IVE", "Wonyoung", "I've IVE", "Jewel Case", "images/ive_wonyoung_iveive_jewelcase.jpg"),
    ("Ateez", "San", "The World EP.1", "Platform", "images/ateez_san_theworldep1_Aver.jpg"),
    ("Seventeen", "Mingyu", "FML", "Carat Ver", "images/seventeen_mingyu_fml_caratver.jpg")
]

c.executemany("""
    INSERT INTO photocards (group_name, member_name, album, card_type, image_url)
    VALUES (?, ?, ?, ?, ?)
""", cards)

conn.commit()
conn.close()

print("Seeded 10 member-specific photocards.")