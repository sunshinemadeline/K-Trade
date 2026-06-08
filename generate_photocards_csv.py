import csv

PLACEHOLDER = "static/images/placeholder.jpg"

groups = {
    "BTS": {
        "members": ["RM", "Jin", "SUGA", "j-hope", "Jimin", "V", "Jungkook"],
        "albums": {
            "Butter": ["Cream Ver", "Peaches Ver"],
            "Proof": ["Standard Ver", "Compact Ver"],
            "BE": ["Essential Ver", "Deluxe Ver"],
        },
    },

    "Stray Kids": {
        "members": ["Bang Chan", "Lee Know", "Changbin", "Hyunjin", "Han", "Felix", "Seungmin", "I.N"],
        "albums": {
            "In Life": ["Standard Ver", "Limited Ver", "Double-sided"],
            "NOEASY": ["A Ver", "B Ver", "Limited Ver"],
            "5-Star": ["A Ver", "B Ver", "C Ver"],
            "Rock-Star": ["Rock Ver", "Roll Ver", "Limited Star Ver"],
        },
    },

    "TWICE": {
        "members": ["Nayeon", "Jeongyeon", "Momo", "Sana", "Jihyo", "Mina", "Dahyun", "Chaeyoung", "Tzuyu"],
        "albums": {
            "Formula of Love": ["Study About Love Ver", "Break It Ver", "Explosion Ver", "Full of Love Ver"],
            "Ready To Be": ["Ready Ver", "To Ver", "Be Ver"],
            "With YOU-th": ["Forever Ver", "Glowing Ver", "Blast Ver"],
        },
    },

    "NewJeans": {
        "members": ["Minji", "Hanni", "Danielle", "Haerin", "Hyein"],
        "albums": {
            "Get Up": ["Bunny Beach Bag Ver", "Powerpuff Girls X NJ Box Ver", "Weverse Albums Ver"],
            "OMG": ["Message Card Ver", "Weverse Albums Ver"],
            "New Jeans": ["Bluebook Ver", "Bag Ver", "Weverse Albums Ver"],
        },
    },

    "IVE": {
        "members": ["Yujin", "Gaeul", "Rei", "Wonyoung", "Liz", "Leeseo"],
        "albums": {
            "I've IVE": ["I Have Ver", "I Am Ver", "Ive Ver", "Jewel Ver"],
            "After Like": ["Ver 1", "Ver 2", "Ver 3"],
            "I'VE MINE": ["Either Way Ver", "Off The Record Ver", "Baddie Ver"],
        },
    },

    "ATEEZ": {
        "members": ["Hongjoong", "Seonghwa", "Yunho", "Yeosang", "San", "Mingi", "Wooyoung", "Jongho"],
        "albums": {
            "GOLDEN HOUR : Part.1": ["Blue Ver", "Diary Ver", "Golden Hour Ver"],
            "THE WORLD EP.1 : MOVEMENT": ["A Ver", "Diary Ver", "Z Ver"],
            "THE WORLD EP.2 : OUTLAW": ["A Ver", "Diary Ver", "Z Ver"],
            "ZERO : FEVER Part.3": ["A Ver", "Diary Ver", "Z Ver"],
        },
    },

    "SEVENTEEN": {
        "members": [
            "S.Coups", "Jeonghan", "Joshua", "Jun", "Hoshi", "Wonwoo",
            "Woozi", "DK", "Mingyu", "The8", "Seungkwan", "Vernon", "Dino"
        ],
        "albums": {
            "FML": ["Fallen Misfit Lost Ver", "Fight For My Life Ver", "Carat Ver"],
            "SEVENTEENTH HEAVEN": ["AM 5:26 Ver", "PM 2:14 Ver", "PM 10:23 Ver", "Carat Ver"],
            "Face the Sun": ["Control Ver", "Shadow Ver", "Ray Ver", "Path Ver", "Pioneer Ver"],
        },
    },
}

rows = []

for group_name, info in groups.items():
    for album, versions in info["albums"].items():
        for version in versions:
            for member in info["members"]:
                rows.append({
                    "group_name": group_name,
                    "member_name": member,
                    "album": album,
                    "card_type": version,
                    "image_url": PLACEHOLDER
                })

with open("photocards.csv", "w", newline="", encoding="utf-8") as file:
    writer = csv.DictWriter(
        file,
        fieldnames=["group_name", "member_name", "album", "card_type", "image_url"]
    )
    writer.writeheader()
    writer.writerows(rows)

print(f"Created photocards.csv with {len(rows)} photocard records.")