import discord
import datetime as dt

from life_jobs.tools import ensure_tools, TOOL_DEFS
from data.data import now_utc, parse_dt_utc, load_data, save_data


LIFE_JOBS = {
    "採集者": {
        "emoji": "🌿",
        "tool": "採集剪"
    },
    "伐木工": {
        "emoji": "🪓",
        "tool": "斧頭"
    },
    "礦工": {
        "emoji": "⛏",
        "tool": "十字鎬"
    },
    "農夫": {
        "emoji": "🌾",
        "tool": "鋤頭"
    },
    "漁夫": {
        "emoji": "🎣",
        "tool": "釣竿"
    },
    "廚師": {
        "emoji": "🍳",
        "tool": None
    },
    "藥師": {
        "emoji": "🧪",
        "tool": None
    },
    "工匠": {
        "emoji": "🛠",
        "tool": None
    },
}

# 改生活職業冷卻：7 天
LIFE_JOB_CD_DAYS = 7

class LifeJobView(discord.ui.View):
    def __init__(self, owner_id: int, allow_cd_check: bool = True):
        super().__init__(timeout=60)
        self.user_id = int(owner_id)
        self.allow_cd_check = allow_cd_check
        self.add_item(LifeJobSelect(owner_id))

    async def _set_life_job(self, interaction: discord.Interaction, job_name: str):
        if interaction.user.id != self.user_id:
            return await interaction.response.send_message("❌ 這不是你的選單喔。", ephemeral=True)

        data = load_data()
        p = data.get(str(interaction.user.id))
        if not p:
            return await interaction.response.send_message("❌ 找不到角色資料，請先 `!create`。", ephemeral=True)

        # 冷卻檢查（創角後第一次選也會寫入 cd_until；但若你希望第一次不檢查可把 allow_cd_check=False）
        if self.allow_cd_check:
            ok, remain_min = can_change_life_job(p)
            if not ok and p.get("life_job"):  # 已有志向才限制；沒志向就讓他選
                return await interaction.response.send_message(
                    f"⏳ 生活職業剛更改過，距離下次可更改還需 **{remain_min} 分鐘**。",
                    ephemeral=True
                )

        # 寫入
        p["life_job"] = job_name
        p["life_job_cd_until"] = (now_utc() + dt.timedelta(days=LIFE_JOB_CD_DAYS)).isoformat()
        save_data(data)

        emoji = LIFE_JOBS[job_name]["emoji"]
        tool = LIFE_JOBS[job_name]["tool"]
        tool_text = f"📌 對應工具：**{tool}**" if tool else "📌 此職業不需要採集工具"

        await interaction.response.edit_message(
            content=f"✅ 生活志向已選擇：{emoji} **{job_name}**\n{tool_text}\n"
                    f"若要更改，請使用 `!改志向`（{LIFE_JOB_CD_DAYS} 天冷卻）。",
            view=None
        )

class LifeJobSelect(discord.ui.Select):
    def __init__(self, owner_id: int):
        self.owner_id = str(owner_id)

        options = [
            discord.SelectOption(
                label=k,
                description=f"起始工具：{v['tool']}"
            )
            for k, v in LIFE_JOBS.items()
        ]

        super().__init__(
            placeholder="選擇你的生活志向（生活職業）",
            options=options,
            min_values=1,
            max_values=1
        )

    async def callback(self, interaction: discord.Interaction):
        # 0️ 一定要先 defer
        await interaction.response.defer()

        # 1️ 驗證本人
        if str(interaction.user.id) != self.owner_id:
            return await interaction.followup.send("這不是你的選單。", ephemeral=True)

        # 2️ 取得選擇
        choice = self.values[0]
        data = load_data()
        p = data.get(str(interaction.user.id))
        if not p:
            return await interaction.followup.send("找不到角色資料。", ephemeral=True)

        # 3️ 設定生活志向 + 發工具
        p["life_job"] = choice
        tool = LIFE_JOBS[choice]["tool"]
        if tool:
            tools = ensure_tools(p)
            base = TOOL_DEFS[tool]["base_dur"]
            tools[tool] = {"cur": base, "max": base}
        save_data(data)

        # 4 關閉選單
        await interaction.edit_original_response(
            content="🧭 生活志向已設定完成。",
            view=None
            )

        # 5 新訊息提示完成
        await interaction.followup.send(
            "✅ 恭喜你完成了所有準備！請到地圖頻道開始你的旅程。"
        )



def can_change_life_job(p: dict) -> tuple[bool, int]:
    """
    回傳 (可否更改, 剩餘分鐘)
    """
    cd_until = parse_dt_utc(p.get("life_job_cd_until"))
    if not cd_until:
        return True, 0
    if now_utc() >= cd_until:
        return True, 0
    remain_min = int((cd_until - now_utc()).total_seconds() // 60) + 1
    return False, remain_min



