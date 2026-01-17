STORY_EVENTS = {
    #01-誰的藏匿處？
    "bandit_hideout": {
        "title": "誰的藏匿處？",

        # === 觸發條件 ===
        "trigger": {
            "clue": "誰的藏匿處？",
            "ap": 3,
            "maps": ["哨所外圍"],
            "completed": False,
        },

        # === 限定地圖 ===
        "maps": ["哨所外圍"],

        # === 起始節點 ===
        "start": "1",

        # === 節點資料 ===
        "nodes": {
            "1": {
                "text": (
                    "你循著線索，來到一處被灌木與殘木遮掩的凹地。\n"
                    "低矮的棚架下透出微弱的火光，幾名盜賊正在低聲交談。\n"
                    "這裡顯然是他們刻意避開視線的藏匿點。"
                ),
                "options": {
                    "observe": {
                        "text": "觀察",
                        "next": "1-1",
                        "ap": 0,
                    },
                    "attack": {
                        "text": "直接戰鬥",
                        "next": "end_attack",
                    }
                }
            },

            "1-1": {
                "text": (
                    "你躲進陰影，仔細聽他們的對話。\n"
                    "你聽見他們提到「老路石下面的藏物」，"
                    "也感覺得出他們對最近哨所巡查變得不安。"
                ),
                "options": {
                    "sneak": {
                        "text": "悄悄離開",
                        "check": {"stat": "DEX", "dc": 12},
                        "success": "end_loot",
                        "fail": "end_alert",
                        "ap": 0,
                    },

                    "disguise": {
                        "text": "假扮同道中人",
                        "job_only": ["遊蕩者"],
                        "next": "2-4",
                        "ap": -1,
                    }
                }
            },

            # === 結局節點 ===
            "end_attack": {
                "text": (
                    "你選擇正面迎戰，混亂中盜賊四散逃離。\n"
                    "雖然擊退了他們，但藏匿的情報也隨之消失。"
                ),
                "reward": {"gold": 100},
                "complete": True,
            },

            "end_loot": {
                "text": (
                    "你根據聽到的情報，在老路石下找到藏起來的物品。\n"
                    "這些東西顯然來自不法掠奪。"
                    "但既然是你「找到」的，自然是歸你了。"
                ),
                "reward": {"gold": 250},
                "complete": True,
            },

            "end_alert": {
                "text": (
                    "你不慎發出聲響，引起盜賊注意。\n"
                    "雖然你記下了藏物位置，但已經無法避免衝突。"
                ),
                "battle": True,
                "reward": {"gold": 250},
                "complete": True,
            },
        }
    }
}
