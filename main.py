import os
import sys
import subprocess
import json
import html
from typing import Any, List

from dotenv import load_dotenv


# =========================
# 依赖检查
# =========================

_MISSING_DEPS: list[str] = []

try:
    import streamlit as st
except ImportError:
    _MISSING_DEPS.append("streamlit")

try:
    from langchain_openai import ChatOpenAI
except ImportError:
    _MISSING_DEPS.append("langchain-openai")

try:
    from langchain_core.tools import tool
except ImportError:
    _MISSING_DEPS.append("langchain-core")

try:
    from langchain.agents import create_agent
except ImportError:
    _MISSING_DEPS.append("langchain")

if _MISSING_DEPS:
    print("缺少必要的依赖包，请运行以下命令安装：")
    print(f"  pip install {' '.join(_MISSING_DEPS)}")
    print("或者一键安装全部依赖：")
    print("  pip install -r requirements.txt")
    sys.exit(1)


# =========================
# 直接 python main.py 启动网页
# =========================

BOOTSTRAP_ENV = "TRAVEL_AGENT_STREAMLIT_BOOTSTRAPPED"

if __name__ == "__main__" and os.environ.get(BOOTSTRAP_ENV) != "1":
    env = os.environ.copy()
    env[BOOTSTRAP_ENV] = "1"
    subprocess.run(
        [sys.executable, "-m", "streamlit", "run", os.path.abspath(__file__)],
        env=env,
    )
    sys.exit(0)



load_dotenv()


# =========================
# 工具定义
# =========================

@tool
def get_weather(city: str) -> str:
    """查询目的地的模拟天气信息，用于出行规划。"""
    weather_data = {
        "杭州": "多云，18-26℃，空气湿润，适合西湖、湿地、公园等户外游览。",
        "上海": "小雨，17-22℃，建议准备雨伞，适合安排室内展馆与城市步行路线。",
        "南京": "晴，16-25℃，适合中山陵、玄武湖、夫子庙等路线。",
        "苏州": "多云，17-24℃，适合园林游览和古城慢行。",
        "北京": "晴，12-23℃，早晚温差较大，适合故宫、颐和园、胡同路线。",
        "成都": "阴，18-25℃，适合宽窄巷子、熊猫基地、锦里等轻松路线。",
        "重庆": "多云，20-28℃，坡路较多，建议减少步行强度。",
        "广州": "阵雨，23-30℃，建议携带雨具，适合城市休闲和美食路线。",
    }
    return weather_data.get(city, "暂无该城市天气数据，建议出行前查看实时天气。")


@tool
def search_attractions(city: str, preference: str) -> str:
    """根据城市和用户偏好推荐景点。"""
    attraction_data = {
        "杭州": {
            "自然": ["西湖", "九溪十八涧", "西溪湿地", "太子湾公园"],
            "人文": ["灵隐寺", "河坊街", "南宋御街", "良渚博物院"],
            "轻松": ["西湖环线", "湖滨步行街", "太子湾公园", "龙翔桥周边"],
            "美食": ["河坊街", "湖滨银泰", "胜利河美食街"],
        },
        "上海": {
            "自然": ["世纪公园", "滨江步道", "共青森林公园"],
            "人文": ["外滩", "豫园", "上海博物馆", "武康路"],
            "轻松": ["外滩散步", "陆家嘴观景", "田子坊", "新天地"],
            "美食": ["南京东路", "城隍庙", "淮海路"],
        },
        "南京": {
            "自然": ["玄武湖", "钟山风景区", "老门东周边"],
            "人文": ["中山陵", "南京博物院", "夫子庙", "总统府"],
            "轻松": ["玄武湖环湖", "老门东", "秦淮河夜景"],
            "美食": ["夫子庙", "老门东", "新街口"],
        },
        "苏州": {
            "自然": ["金鸡湖", "虎丘", "太湖"],
            "人文": ["拙政园", "苏州博物馆", "平江路", "山塘街"],
            "轻松": ["平江路慢行", "金鸡湖夜景", "山塘街"],
            "美食": ["观前街", "平江路", "山塘街"],
        },
        "北京": {
            "自然": ["颐和园", "北海公园", "奥林匹克森林公园"],
            "人文": ["故宫", "天坛", "国家博物馆", "南锣鼓巷"],
            "轻松": ["什刹海", "前门大街", "三里屯"],
            "美食": ["牛街", "簋街", "前门"],
        },
        "成都": {
            "自然": ["青城山", "人民公园", "浣花溪公园"],
            "人文": ["武侯祠", "杜甫草堂", "宽窄巷子", "锦里"],
            "轻松": ["人民公园", "宽窄巷子", "太古里"],
            "美食": ["建设路", "玉林路", "奎星楼街"],
        },
        "重庆": {
            "自然": ["南山一棵树", "鹅岭公园", "长江索道"],
            "人文": ["洪崖洞", "磁器口", "解放碑", "三峡博物馆"],
            "轻松": ["解放碑", "洪崖洞夜景", "山城步道"],
            "美食": ["八一路好吃街", "较场口", "观音桥"],
        },
        "广州": {
            "自然": ["白云山", "海珠湖", "越秀公园"],
            "人文": ["陈家祠", "广东省博物馆", "沙面", "永庆坊"],
            "轻松": ["珠江夜游", "北京路", "沙面"],
            "美食": ["上下九", "北京路", "西华路"],
        },
    }

    city_data = attraction_data.get(city)
    if not city_data:
        return "暂无该城市内置景点数据，可根据用户偏好给出通用规划建议。"

    result = []
    for key, attractions in city_data.items():
        if key in preference:
            result.extend(attractions)

    if not result:
        result = city_data.get("轻松", []) + city_data.get("人文", [])

    result = list(dict.fromkeys(result))
    return "推荐景点：" + "、".join(result[:8])


@tool
def calculate_budget(days: int, people: int, budget: int) -> str:
    """根据出行天数、人数和总预算，估算住宿、餐饮、交通和门票费用，并给出预算健康度评估。"""
    hotel = max(days - 1, 1) * people * 180
    food = days * people * 100
    transport = days * people * 70
    tickets = days * people * 100
    total = hotel + food + transport + tickets

    per_person = total // max(people, 1)
    per_day = total // max(days, 1)

    if total <= budget:
        status = "预算基本充足，可以保留部分机动费用。"
    elif total <= budget * 1.2:
        status = "预算略紧，建议减少收费景点或选择更经济的住宿。"
    else:
        status = "预算压力较大，建议压缩住宿、门票或交通成本。"

    return (
        f"费用明细：住宿 {hotel} 元（{max(days-1,1)}晚）、餐饮 {food} 元（{days}天）、"
        f"交通 {transport} 元、门票 {tickets} 元。"
        f"合计约 {total} 元（人均 {per_person} 元，日均 {per_day} 元）。{status}"
    )


@tool
def optimize_route(city: str, days: int, preference: str) -> str:
    """根据城市、天数和偏好生成路线安排原则。偏好会影响景点顺序和每日主题。"""
    preference_tips = {
        "自然风景": "优先安排户外自然景点，避开正午高温时段，早晨和傍晚更适合拍照。",
        "人文历史": "上午安排博物馆和历史遗迹，下午安排文化街区，注意场馆闭馆时间。",
        "轻松路线": "每天控制2个核心地点，预留充足休息和自由活动时间，减少步行强度。",
        "美食": "每餐安排在热门美食街区附近，路线以「逛吃」为主，景点穿插在餐饮之间。",
        "拍照": "优先安排出片率高的景点，黄金时段（日出日落）安排在核心拍摄点。",
        "少走路": "选择景点集中区域，优先地铁+打车出行，减少步行中转。",
    }

    matched_tips = []
    for key, tip in preference_tips.items():
        if key in preference:
            matched_tips.append(tip)

    if not matched_tips:
        matched_tips.append("兼顾自然与人文，保持合理节奏。")

    preference_advice = " ".join(matched_tips)

    if days <= 1:
        route = f"{city}一日游建议集中在核心城区，避免景点跨度过大。"
    elif days == 2:
        route = f"{city}两日游建议第一天安排城市核心景区，第二天安排自然风景或特色街区，节奏更稳。"
    else:
        route = f"{city}{days}日游建议按区域分天规划，每天控制2-3个主要地点，避免来回折返。"

    return f"{route} {preference_advice}"


@tool
def check_plan_requirements(days: int, people: int, budget: int, preference: str) -> str:
    """检查规划是否覆盖天数、人数、预算和偏好等核心约束，并给出校验结论。"""
    issues = []
    ok_items = []

    if days <= 0:
        issues.append("出行天数未正确设置（≤0天）")
    elif days > 7:
        ok_items.append(f"出行天数 {days} 天（偏长行程，建议预留弹性）")
    else:
        ok_items.append(f"出行天数 {days} 天 ✓")

    if people <= 0:
        issues.append("出行人数未正确设置（≤0人）")
    else:
        ok_items.append(f"出行人数 {people} 人 ✓")

    per_person_per_day = budget / max(people, 1) / max(days, 1)
    if budget < 200:
        issues.append(f"预算 {budget} 元偏低，难以覆盖基本开销")
    elif per_person_per_day < 100:
        issues.append(f"人均每日预算 {per_person_per_day:.0f} 元偏紧，建议优先免费景点")
    else:
        ok_items.append(f"总预算 {budget} 元（人均 {per_person_per_day:.0f} 元/天）✓")

    if not preference or preference == "无特别偏好":
        ok_items.append("偏好未指定，将采用通用方案")
    else:
        ok_items.append(f"偏好「{preference}」已纳入规划 ✓")

    parts = ok_items + issues
    if issues:
        parts.append("⚠ 存在约束冲突，请关注上述问题并调整规划。")
    else:
        parts.append("全部核心约束均已覆盖，规划可行。")

    return "；".join(parts)


# =========================
# RAG / Memory / Skill 增强
# =========================

TRAVEL_KNOWLEDGE_BASE: list[dict[str, Any]] = [
    {
        "title": "杭州轻松两日游知识",
        "cities": ["杭州"],
        "tags": ["自然风景", "轻松路线", "少走路", "拍照"],
        "keywords": ["西湖", "西溪", "九溪", "太子湾", "河坊街"],
        "content": "杭州行程适合按西湖湖滨、灵隐九溪、西溪湿地分区规划。轻松路线不要环湖全程步行，可选择湖滨-断桥-孤山的小段慢行，九溪和西溪适合留半天。节假日西湖周边打车慢，建议地铁到龙翔桥或凤起路后步行接驳。",
    },
    {
        "title": "上海雨天与城市步行知识",
        "cities": ["上海"],
        "tags": ["人文历史", "轻松路线", "美食", "少走路"],
        "keywords": ["外滩", "陆家嘴", "上海博物馆", "武康路", "豫园"],
        "content": "上海适合把外滩、南京东路、陆家嘴放在同一天，减少跨区移动。雨天可把上海博物馆、城市规划展示馆、商圈餐饮作为备选。武康路、安福路适合慢行拍照，但周末人流较大。",
    },
    {
        "title": "南京人文路线知识",
        "cities": ["南京"],
        "tags": ["人文历史", "自然风景", "轻松路线"],
        "keywords": ["中山陵", "南京博物院", "夫子庙", "玄武湖", "总统府"],
        "content": "南京人文景点密度高，南京博物院、总统府、夫子庙秦淮河适合串联；钟山风景区范围较大，建议单独留半天。热门博物馆和景区要关注预约与闭馆安排，夜间可安排秦淮河或老门东。",
    },
    {
        "title": "苏州园林古城知识",
        "cities": ["苏州"],
        "tags": ["人文历史", "轻松路线", "拍照", "美食"],
        "keywords": ["拙政园", "苏州博物馆", "平江路", "山塘街", "金鸡湖"],
        "content": "苏州古城路线适合把拙政园、苏州博物馆、平江路放在同一区域，下午或傍晚再去山塘街。园林和博物馆建议提前预约，周末古城停车和打车压力较大，优先地铁加步行。",
    },
    {
        "title": "北京预约与低强度知识",
        "cities": ["北京"],
        "tags": ["人文历史", "少走路", "轻松路线"],
        "keywords": ["故宫", "天坛", "颐和园", "国家博物馆", "胡同"],
        "content": "北京核心景点预约要求高，故宫、国家博物馆、热门展馆要提前确认。故宫、天坛、颐和园步行量都不小，低强度行程每天安排一个大景点即可，搭配附近餐饮或胡同短线。",
    },
    {
        "title": "成都慢旅行知识",
        "cities": ["成都"],
        "tags": ["美食", "轻松路线", "人文历史", "少走路"],
        "keywords": ["熊猫基地", "人民公园", "宽窄巷子", "锦里", "建设路"],
        "content": "成都适合慢节奏，熊猫基地建议上午尽早去，下午安排人民公园、宽窄巷子、太古里等轻松点位。美食路线要给排队留时间，火锅或小吃街不宜和强步行景点排得太紧。",
    },
    {
        "title": "重庆山城动线知识",
        "cities": ["重庆"],
        "tags": ["美食", "拍照", "少走路", "轻松路线"],
        "keywords": ["洪崖洞", "解放碑", "长江索道", "山城步道", "磁器口"],
        "content": "重庆坡多、台阶多，少走路路线应把解放碑、洪崖洞、长江索道等近距离点位组合。夜景拍照要避开洪崖洞最拥挤时段，磁器口和山城步道更适合单独半天。",
    },
    {
        "title": "广州城市休闲知识",
        "cities": ["广州"],
        "tags": ["美食", "人文历史", "轻松路线", "自然风景"],
        "keywords": ["陈家祠", "沙面", "永庆坊", "珠江夜游", "白云山"],
        "content": "广州适合美食和城市休闲结合，陈家祠、永庆坊、沙面可组成一条人文慢行线，晚上安排珠江夜游。白云山步行强度较高，若偏轻松可改为越秀公园或海珠湖。",
    },
    {
        "title": "预算控制通用知识",
        "cities": ["通用"],
        "tags": ["预算", "轻松路线"],
        "keywords": ["预算", "省钱", "免费", "学生"],
        "content": "预算偏紧时，优先选择免费城市公园、历史街区、博物馆和夜景步道；住宿选地铁沿线而不是景区门口；收费景点每天控制一个，餐饮安排本地小吃和简餐组合。",
    },
    {
        "title": "多人同行通用知识",
        "cities": ["通用"],
        "tags": ["多人", "家庭", "少走路", "轻松路线"],
        "keywords": ["老人", "小孩", "亲子", "多人", "同学"],
        "content": "多人同行要降低换乘次数，上午安排确定性强的核心景点，下午保留弹性。每半天控制一个主目标，餐饮地点尽量靠近地铁或景区出口，避免所有人反复折返。",
    },
]

SKILL_LIBRARY: list[dict[str, Any]] = [
    {
        "name": "轻松低强度规划技能",
        "triggers": ["轻松路线", "少走路", "老人", "小孩", "亲子"],
        "rules": ["每天最多安排2个核心点", "优先选择同一区域景点", "每半天预留30-60分钟休息"],
    },
    {
        "name": "预算控制技能",
        "triggers": ["预算", "省钱", "学生", "性价比"],
        "rules": ["收费景点每天不超过1个", "住宿优先地铁沿线", "餐饮采用本地小吃+简餐组合"],
    },
    {
        "name": "雨天备选技能",
        "triggers": ["雨", "下雨", "室内", "博物馆"],
        "rules": ["每一天都给出室内备选", "户外景点避开强降雨时段", "优先安排展馆、商圈和餐饮"],
    },
    {
        "name": "拍照节奏技能",
        "triggers": ["拍照", "摄影", "出片"],
        "rules": ["把拍照点放在上午或傍晚", "减少正午强光下的户外拍摄", "夜景点安排在晚餐后附近"],
    },
    {
        "name": "美食动线技能",
        "triggers": ["美食", "小吃", "火锅", "夜市"],
        "rules": ["午餐和晚餐靠近景点出口", "热门餐厅预留排队时间", "路线以景点-餐饮-休息交替组织"],
    },
    {
        "name": "长行程分区技能",
        "triggers": ["三天", "4天", "5天", "多日"],
        "rules": ["按城市区域分天", "避免连续两天高强度步行", "中间一天安排低强度恢复"],
    },
]

MEMORY_MAX_ITEMS = 5

DEFAULT_FORM_DATA = {
    "city": "杭州",
    "days": 2,
    "people": 1,
    "budget": 800,
    "preference": "自然风景、轻松路线",
    "extra": "希望路线不要太赶，交通尽量方便。",
}

CITY_OPTIONS = ["杭州", "上海", "南京", "苏州", "北京", "成都", "重庆", "广州", "其他"]

PREFERENCE_OPTIONS = ["自然风景", "人文历史", "轻松路线", "美食", "拍照", "少走路"]


def _knowledge_score(item: dict[str, Any], query: str, city: str, preference: str) -> int:
    """根据城市、偏好和用户输入给本地知识条目打分。"""
    combined = f"{query} {city} {preference}"
    score = 0

    for item_city in item["cities"]:
        if item_city == "通用":
            score += 1
        elif item_city and item_city in combined:
            score += 8

    for tag in item["tags"]:
        if tag in combined:
            score += 4

    for keyword in item["keywords"]:
        if keyword in combined:
            score += 3

    return score


def _retrieve_travel_knowledge_text(query: str, city: str, preference: str) -> str:
    scored_items = sorted(
        (
            (_knowledge_score(item, query, city, preference), item)
            for item in TRAVEL_KNOWLEDGE_BASE
        ),
        key=lambda pair: pair[0],
        reverse=True,
    )

    if city and city != "其他":
        scoped_items = [
            (score, item)
            for score, item in scored_items
            if city in item["cities"] or "通用" in item["cities"]
        ]
    else:
        scoped_items = scored_items

    selected_items = [item for score, item in scoped_items if score > 0][:4]

    if not selected_items:
        selected_items = TRAVEL_KNOWLEDGE_BASE[-2:]

    lines = []
    for index, item in enumerate(selected_items, start=1):
        tags = "、".join(item["tags"])
        cities = "、".join(item["cities"])
        lines.append(
            f"{index}. {item['title']}（适用城市：{cities}；标签：{tags}）：{item['content']}"
        )

    return "\n".join(lines)


@tool
def retrieve_travel_knowledge(query: str, city: str, preference: str) -> str:
    """RAG检索工具：从本地旅行知识库中找出与目的地、偏好和需求最相关的规划知识。"""
    return _retrieve_travel_knowledge_text(query, city, preference)


def _apply_travel_skill_text(city: str, days: int, people: int, budget: int, preference: str) -> str:
    combined = f"{city} {days}天 {people}人 {budget}元 {preference}"
    selected_skills = []

    for skill in SKILL_LIBRARY:
        matched = any(trigger in combined for trigger in skill["triggers"])
        if skill["name"] == "预算控制技能":
            per_person_per_day = budget / max(days, 1) / max(people, 1)
            matched = matched or per_person_per_day < 180
        if skill["name"] == "长行程分区技能":
            matched = matched or days >= 3
        if matched:
            selected_skills.append(skill)

    if not selected_skills:
        selected_skills.append(
            {
                "name": "基础行程编排技能",
                "rules": ["先确定核心区域", "再安排交通和餐饮", "最后补充备选方案和风险提示"],
            }
        )

    lines = []
    for index, skill in enumerate(selected_skills[:4], start=1):
        rules = "；".join(skill["rules"])
        lines.append(f"{index}. {skill['name']}：{rules}")

    return "\n".join(lines)


@tool
def apply_travel_skill(city: str, days: int, people: int, budget: int, preference: str) -> str:
    """Skill工具：根据目的地、天数、人数、预算和偏好选择可复用的旅行规划技能。"""
    return _apply_travel_skill_text(city, days, people, budget, preference)


def build_memory_context(memory_items: list[dict[str, Any]], profile: dict[str, Any]) -> str:
    """把 Streamlit 会话记忆整理成可交给智能体使用的文本。"""
    if not memory_items:
        return "暂无历史记忆。这是当前会话的第一轮规划，生成后会记录目的地、偏好、预算和补充说明。"

    lines = ["用户长期偏好画像："]
    preferences = profile.get("preferences") or []
    if preferences:
        lines.append(f"- 常见偏好：{'、'.join(preferences)}")
    if profile.get("last_city"):
        lines.append(
            f"- 上次规划：{profile['last_city']}，{profile.get('last_days', '-')}天，"
            f"{profile.get('last_people', '-')}人，预算{profile.get('last_budget', '-')}元"
        )

    lines.append("最近规划记录：")
    for item in memory_items[-3:]:
        lines.append(
            f"- {item['city']}，{item['days']}天，{item['people']}人，预算{item['budget']}元；"
            f"偏好：{item['preference']}；补充：{item['extra']}"
        )

    return "\n".join(lines)


def update_travel_memory(user_input: str, assistant_answer: str, form_data: dict[str, Any]) -> None:
    """保存当前轮规划，供下一次生成时作为 Memory 使用。"""
    summary = " ".join(str(assistant_answer).split())[:120]
    item = {
        "city": form_data["city"],
        "days": form_data["days"],
        "people": form_data["people"],
        "budget": form_data["budget"],
        "preference": form_data["preference"],
        "extra": form_data["extra"],
        "user_input": user_input,
        "answer_summary": summary,
    }

    history = list(st.session_state.get("travel_memory", []))
    history.append(item)
    st.session_state.travel_memory = history[-MEMORY_MAX_ITEMS:]

    profile = dict(st.session_state.get("user_profile", {}))
    profile["last_city"] = form_data["city"]
    profile["last_days"] = form_data["days"]
    profile["last_people"] = form_data["people"]
    profile["last_budget"] = form_data["budget"]

    preferences = set(profile.get("preferences", []))
    for preference in str(form_data["preference"]).split("、"):
        preference = preference.strip()
        if preference and preference != "无特别偏好":
            preferences.add(preference)
    profile["preferences"] = sorted(preferences)

    st.session_state.user_profile = profile


# =========================
# Agent 创建
# =========================

def build_agent(memory_context: str = ""):
    api_key = os.getenv("KIMI_API_KEY")
    base_url = os.getenv("KIMI_BASE_URL", "https://api.moonshot.cn/v1")
    model = os.getenv("KIMI_MODEL", "kimi-k2.6")

    if not api_key:
        raise ValueError(
            "没有检测到 KIMI_API_KEY，请先在 .env 文件中填写你的 Kimi API Key。\n"
            "获取方式：访问 https://platform.moonshot.cn 注册并创建 API Key。\n"
            "在 .env 文件中写入：KIMI_API_KEY=你的密钥"
        )

    if not base_url:
        raise ValueError("KIMI_BASE_URL 未配置，请在 .env 中设置 API 地址。")

    llm = ChatOpenAI(
        model=model,
        api_key=api_key,
        base_url=base_url,
        temperature=0.6,
        timeout=60,
        max_retries=2,
        model_kwargs={"extra_body": {"thinking": {"type": "disabled"}}},
    )

    tools = [
        retrieve_travel_knowledge,
        get_weather,
        search_attractions,
        calculate_budget,
        optimize_route,
        apply_travel_skill,
        check_plan_requirements,
    ]

    memory_block = memory_context.strip() or "暂无历史记忆。"

    system_prompt = f"""\
你是一个出行规划助手，需要基于用户需求完成旅行方案设计。

你现在是实验十二的增强版智能体，必须体现 RAG、Memory 和 Skill 三类能力：
- RAG：调用 retrieve_travel_knowledge 检索本地旅行知识，并把检索依据用于规划。
- Memory：阅读下面的会话记忆，延续用户之前的偏好；如果没有历史记忆，需要明确说明暂无历史记忆。
- Skill：调用 apply_travel_skill 选择可复用的规划技能，并把技能规则落实到行程中。

【Memory 会话记忆】
{memory_block}

你必须严格遵守以下工作流程，逐步执行：

1. **需求理解**：解析用户的目的地、天数、人数、预算和偏好。
2. **调用工具**：必须依次调用以下工具（不可跳过）：
   - retrieve_travel_knowledge：RAG 检索本地旅行知识
   - get_weather：查询目的地天气
   - search_attractions：根据偏好推荐景点
   - calculate_budget：估算费用
   - optimize_route：生成路线优化建议
   - apply_travel_skill：选择并应用旅行规划技能
   - check_plan_requirements：校验约束是否全部满足
3. **整合结果**：将工具返回的信息整合为完整的旅行方案。

重要约束：
- 必须调用全部7个工具，缺一不可。
- 每次只调用一个工具，等拿到返回结果后再调用下一个。
- 最终回答要结构化、可执行，不要写夸张的营销文案。
- 最终回答必须能看出 RAG 检索结果、Memory 记忆和 Skill 规则确实被使用。

最终输出格式：

## 需求理解
简要说明你识别到的需求。

## RAG 检索依据
概括本次检索到的关键知识，不要照抄长段原文。

## Memory 使用情况
说明本次是否使用了历史偏好；没有历史记忆时说明暂无历史记忆。

## Skill 增强策略
列出本次采用的1-3个规划技能。

## 行程安排
按 Day 1、Day 2 等结构输出具体行程。

## 预算估算
列出费用明细。

## 出行建议
给出2-4条实用建议。

## 结果检查
说明规划是否覆盖了天数、预算、人数和偏好。
"""

    return create_agent(
        model=llm,
        tools=tools,
        system_prompt=system_prompt,
    )


def run_agent(user_input: str, memory_context: str = ""):
    """创建 Agent 并执行用户需求，返回完整的消息列表。"""
    agent = build_agent(memory_context=memory_context)
    result = agent.invoke(
        {
            "messages": [
                {"role": "user", "content": user_input}
            ]
        },
        config={"recursion_limit": 30},
    )
    return result


def get_final_answer(messages: List) -> str:
    """从消息列表中提取最终的 AI 回复文本。"""
    ai_messages = []

    for msg in messages:
        if msg.__class__.__name__ == "AIMessage":
            content = getattr(msg, "content", "")
            if isinstance(content, list):
                content = " ".join(
                    block.get("text", "") if isinstance(block, dict) else str(block)
                    for block in content
                )
            if content and str(content).strip():
                ai_messages.append(str(content))

    if ai_messages:
        return ai_messages[-1]

    return "没有获得有效输出，请检查模型名称、API Key 或接口地址是否配置正确。"


# =========================
# 工具调用过程美化
# =========================

TOOL_NAME_MAP = {
    "retrieve_travel_knowledge": "RAG知识检索工具",
    "get_weather": "天气查询工具",
    "search_attractions": "景点推荐工具",
    "calculate_budget": "预算估算工具",
    "optimize_route": "路线优化工具",
    "apply_travel_skill": "Skill规划技能工具",
    "check_plan_requirements": "约束检查工具",
}

ARG_NAME_MAP = {
    "query": "检索问题",
    "city": "目的地",
    "days": "出行天数",
    "people": "出行人数",
    "budget": "总预算",
    "preference": "出行偏好",
    "attractions": "景点信息",
    "plan": "规划内容",
}


def safe_text(value: Any) -> str:
    """防止工具返回内容中包含特殊符号导致 HTML 显示异常。"""
    return html.escape(str(value))


def format_value(value: Any) -> str:
    """把工具参数值转换成更适合页面展示的形式。"""
    if isinstance(value, list):
        return "、".join(str(v) for v in value)

    if isinstance(value, dict):
        return json.dumps(value, ensure_ascii=False, indent=2)

    return str(value)


def format_args(args: Any) -> str:
    """把 {'city': '杭州', 'days': 2} 转成中文条目。"""
    if not args:
        return '<div class="arg-empty">无参数</div>'

    if isinstance(args, str):
        try:
            args = json.loads(args)
        except Exception:
            return f'<div class="arg-row"><span class="arg-key">参数</span><span class="arg-value">{safe_text(args)}</span></div>'

    if not isinstance(args, dict):
        return f'<div class="arg-row"><span class="arg-key">参数</span><span class="arg-value">{safe_text(args)}</span></div>'

    rows = []
    for key, value in args.items():
        cn_key = ARG_NAME_MAP.get(key, key)
        value_text = format_value(value)
        rows.append(
            f"""
            <div class="arg-row">
                <span class="arg-key">{safe_text(cn_key)}</span>
                <span class="arg-value">{safe_text(value_text)}</span>
            </div>
            """
        )

    return "\n".join(rows)


def format_tool_result(content: Any) -> str:
    """把工具返回内容整理成更适合展示的卡片内容。"""
    text = str(content).strip()

    if not text:
        return "工具已返回结果，但内容为空。"

    return safe_text(text)


def extract_tool_steps(messages: List):
    """从 LangChain 返回消息中提取工具调用和工具返回。"""
    steps = []

    for msg in messages:
        msg_type = msg.__class__.__name__

        if msg_type == "AIMessage":
            tool_calls = getattr(msg, "tool_calls", None)
            if tool_calls:
                for call in tool_calls:
                    raw_name = call.get("name", "unknown_tool")
                    show_name = TOOL_NAME_MAP.get(raw_name, raw_name)
                    args = call.get("args", {})

                    steps.append(
                        {
                            "type": "call",
                            "raw_name": raw_name,
                            "show_name": show_name,
                            "args": args,
                        }
                    )

        elif msg_type == "ToolMessage":
            raw_name = getattr(msg, "name", "tool_result")
            show_name = TOOL_NAME_MAP.get(raw_name, raw_name)
            content = getattr(msg, "content", "")

            steps.append(
                {
                    "type": "result",
                    "raw_name": raw_name,
                    "show_name": show_name,
                    "content": content,
                }
            )

    return steps


def normalize_tool_args(args: Any) -> dict[str, Any]:
    """把工具调用参数转换为 Streamlit 原生组件可展示的字典。"""
    if not args:
        return {}

    if isinstance(args, str):
        try:
            args = json.loads(args)
        except Exception:
            return {"参数": args}

    if not isinstance(args, dict):
        return {"参数": args}

    return {
        ARG_NAME_MAP.get(key, key): value
        for key, value in args.items()
    }


def render_tool_steps(tool_steps: List):
    """渲染美化后的工具调用过程。"""
    if not tool_steps:
        st.info("本次没有捕获到明显的工具调用记录，可以检查模型是否支持 Tool Calling，或加强提示词中的「必须调用工具」。")
        return

    call_index = 0

    for step in tool_steps:
        if step["type"] == "call":
            call_index += 1
            with st.container(border=True):
                st.markdown(f"**调用｜步骤 {call_index}：{step['show_name']}**")
                st.caption("输入参数")
                normalized_args = normalize_tool_args(step.get("args", {}))
                if normalized_args:
                    st.json(normalized_args, expanded=True)
                else:
                    st.write("无参数")

        elif step["type"] == "result":
            with st.container(border=True):
                st.markdown(f"**返回｜{step['show_name']}结果**")
                st.caption("工具输出")
                st.write(str(step.get("content", "")).strip() or "工具已返回结果，但内容为空。")


def render_metric_box(label: str, value: Any, value_class: str = "metric-value-small") -> None:
    """渲染统一风格的指标卡片，减少页面代码中的重复 HTML。"""
    st.markdown(
        f"""
        <div class="metric-box">
            <div class="metric-label">{safe_text(label)}</div>
            <div class="{safe_text(value_class)}">{safe_text(value)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def clear_travel_memory() -> None:
    """清空当前 Streamlit 会话中的 Memory 数据。"""
    st.session_state.travel_memory = []
    st.session_state.user_profile = {}
    st.session_state.last_memory_context = build_memory_context([], {})
    st.session_state.show_history = False


def render_history_records() -> None:
    """展示 Memory 中保存的历史规划记录。"""
    history = st.session_state.travel_memory

    st.markdown("**历史记录详情**")
    if not history:
        st.info("暂无历史记录。生成一次行程后，这里会显示 Memory 保存的内容。")
        return

    st.caption(f"当前会话已保存最近 {len(history)} 轮规划，最多保留 {MEMORY_MAX_ITEMS} 轮。")
    for index, item in enumerate(reversed(history), start=1):
        title = (
            f"{index}. {item['city']}｜{item['days']}天｜{item['people']}人｜"
            f"预算{item['budget']}元"
        )
        with st.expander(title, expanded=index == 1):
            cols = st.columns(4)
            cols[0].metric("目的地", item["city"])
            cols[1].metric("天数", f"{item['days']} 天")
            cols[2].metric("人数", f"{item['people']} 人")
            cols[3].metric("预算", f"{item['budget']} 元")

            st.markdown("**偏好**")
            st.write(item["preference"])

            st.markdown("**补充说明**")
            st.write(item["extra"] or "无")

            st.markdown("**用户原始需求**")
            st.write(item["user_input"])

            if item.get("answer_summary"):
                st.markdown("**回答摘要**")
                st.write(item["answer_summary"])


# =========================
# 页面状态
# =========================

if "final_answer" not in st.session_state:
    st.session_state.final_answer = ""

if "tool_steps" not in st.session_state:
    st.session_state.tool_steps = []

if "last_form_data" not in st.session_state:
    st.session_state.last_form_data = DEFAULT_FORM_DATA.copy()

if "travel_memory" not in st.session_state:
    st.session_state.travel_memory = []

if "user_profile" not in st.session_state:
    st.session_state.user_profile = {}

if "last_memory_context" not in st.session_state:
    st.session_state.last_memory_context = build_memory_context([], {})

if "last_rag_context" not in st.session_state:
    st.session_state.last_rag_context = ""

if "last_skill_context" not in st.session_state:
    st.session_state.last_skill_context = ""

if "show_history" not in st.session_state:
    st.session_state.show_history = False


# =========================
# 页面配置与样式
# =========================

st.set_page_config(
    page_title="轻旅规划增强版",
    page_icon="🧳",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown(
    """
    <style>
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        header {visibility: hidden;}

        .stApp {
            background: linear-gradient(180deg, #f6f8fc 0%, #eef3f8 100%);
        }

        .block-container {
            max-width: 1320px;
            padding-top: 1.6rem;
            padding-bottom: 2rem;
        }

        .hero-card {
            background: linear-gradient(135deg, #ffffff 0%, #f7fbff 100%);
            border: 1px solid #e8edf5;
            border-radius: 20px;
            padding: 24px 28px;
            box-shadow: 0 10px 30px rgba(30, 41, 59, 0.06);
            margin-bottom: 16px;
        }

        .hero-title {
            font-size: 32px;
            font-weight: 800;
            color: #1f2937;
            margin-bottom: 8px;
            letter-spacing: -0.5px;
        }

        .hero-subtitle {
            font-size: 15px;
            color: #6b7280;
            line-height: 1.8;
        }

        div[data-testid="stForm"] {
            background: #ffffff;
            border: 1px solid #e7edf4;
            border-radius: 20px;
            padding: 22px 24px 20px 24px;
            box-shadow: 0 10px 28px rgba(15, 23, 42, 0.05);
            margin-bottom: 16px;
        }

        .panel-box {
            background: #ffffff;
            border: 1px solid #e7edf4;
            border-radius: 22px;
            padding: 22px;
            box-shadow: 0 10px 28px rgba(15, 23, 42, 0.05);
            margin-bottom: 18px;
        }

        .panel-title {
            font-size: 24px;
            font-weight: 800;
            color: #1f2937;
            margin-bottom: 14px;
        }

        .compact-title {
            margin-bottom: 0;
        }

        .sub-title {
            font-size: 18px;
            font-weight: 700;
            color: #1f2937;
            margin-bottom: 12px;
        }

        .metric-box {
            background: #f8fafc;
            border: 1px solid #e7edf4;
            border-radius: 14px;
            padding: 12px 14px;
            min-height: 82px;
            box-sizing: border-box;
        }

        .metric-label {
            font-size: 13px;
            color: #6b7280;
            margin-bottom: 4px;
        }

        .metric-value {
            font-size: 22px;
            font-weight: 800;
            color: #111827;
        }

        .metric-value-small {
            font-size: 22px;
            font-weight: 800;
            color: #111827;
        }

        div.stButton > button,
        div.stFormSubmitButton > button {
            width: 100%;
            height: 48px;
            border: none;
            border-radius: 14px;
            background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%);
            color: white;
            font-size: 16px;
            font-weight: 700;
            box-shadow: 0 8px 20px rgba(37, 99, 235, 0.25);
        }

        div.stButton > button:hover,
        div.stFormSubmitButton > button:hover {
            background: linear-gradient(135deg, #1d4ed8 0%, #1e40af 100%);
            color: white;
        }

        .st-key-enhance_panel {
            margin-bottom: 18px;
            background: rgba(255, 255, 255, 0.46);
            border: 1px solid #cfd8e3 !important;
            border-radius: 12px !important;
            padding: 18px 20px 20px 20px !important;
            overflow: hidden;
            box-sizing: border-box;
        }

        .st-key-enhance_panel [data-testid="stVerticalBlockBorderWrapper"] {
            background: rgba(255, 255, 255, 0.46);
            border: 1px solid #cfd8e3;
            border-radius: 12px;
            padding: 18px 20px 20px 20px;
            overflow: hidden;
        }

        .st-key-enhance_panel [data-testid="stHorizontalBlock"] {
            align-items: stretch;
            gap: 1rem;
        }

        .st-key-enhance_panel .metric-box {
            width: 100%;
            min-height: 88px;
        }

        .st-key-enhance_panel div.stButton {
            height: 88px;
            display: flex;
            align-items: center;
        }

        .st-key-enhance_panel div.stButton > button {
            height: 46px;
            border-radius: 12px;
            box-shadow: 0 8px 18px rgba(37, 99, 235, 0.18);
        }

        .hint-item {
            font-size: 14px;
            color: #475569;
            line-height: 1.9;
            padding-left: 2px;
        }

        .empty-state {
            background: #ffffff;
            border: 1px dashed #cfd8e3;
            border-radius: 22px;
            padding: 40px 28px;
            width: 100%;
            max-width: 100%;
            box-sizing: border-box;
            text-align: center;
            color: #64748b;
            box-shadow: 0 10px 28px rgba(15, 23, 42, 0.04);
        }

        .empty-title {
            font-size: 28px;
            font-weight: 800;
            color: #1f2937;
            margin-bottom: 10px;
        }

        .empty-desc {
            font-size: 15px;
            color: #6b7280;
            line-height: 1.8;
        }

        .result-box {
            background: #f8fafc;
            border: 1px solid #e7edf4;
            border-radius: 16px;
            padding: 16px 18px;
            margin-bottom: 14px;
        }

        .result-panel-head {
            display: flex;
            align-items: center;
            justify-content: space-between;
            flex-wrap: wrap;
            gap: 16px;
            margin-bottom: 18px;
        }

        .summary-strip {
            display: grid;
            grid-template-columns: repeat(3, minmax(0, 1fr));
            gap: 10px;
            width: min(680px, 100%);
            min-width: 0;
        }

        .st-key-result_panel {
            margin-bottom: 24px;
            background: #ffffff;
            border: 1px solid #e7edf4 !important;
            border-radius: 20px !important;
            padding: 20px 20px 32px 20px !important;
            overflow: hidden;
            box-sizing: border-box;
            box-shadow: 0 10px 28px rgba(15, 23, 42, 0.05);
        }

        .st-key-result_panel [data-testid="stVerticalBlockBorderWrapper"] {
            background: #ffffff;
            border: 1px solid #e7edf4;
            border-radius: 20px;
            padding: 18px 20px 20px 20px;
            overflow: hidden;
            box-shadow: 0 10px 28px rgba(15, 23, 42, 0.05);
        }

        .st-key-result_panel [data-testid="stVerticalBlock"] {
            gap: 0.75rem;
        }

        .st-key-result_panel .metric-box {
            width: 100%;
            min-height: 88px;
        }

        .tool-card {
            border-radius: 18px;
            padding: 16px 18px;
            margin-bottom: 14px;
            box-shadow: 0 8px 22px rgba(15, 23, 42, 0.04);
        }

        .call-card {
            background: #f8fbff;
            border: 1px solid #dbeafe;
        }

        .result-card {
            background: #fbfdf9;
            border: 1px solid #dcfce7;
        }

        .tool-head {
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 12px;
        }

        .tool-badge {
            display: inline-flex;
            align-items: center;
            justify-content: center;
            min-width: 44px;
            height: 26px;
            border-radius: 999px;
            background: #dbeafe;
            color: #1d4ed8;
            font-size: 13px;
            font-weight: 700;
        }

        .result-badge {
            background: #dcfce7;
            color: #15803d;
        }

        .tool-title {
            font-size: 16px;
            font-weight: 800;
            color: #1f2937;
        }

        .tool-section-title {
            font-size: 13px;
            font-weight: 700;
            color: #64748b;
            margin-bottom: 8px;
        }

        .arg-table {
            background: #ffffff;
            border: 1px solid #e5e7eb;
            border-radius: 14px;
            overflow: hidden;
        }

        .arg-row {
            display: flex;
            border-bottom: 1px solid #eef2f7;
        }

        .arg-row:last-child {
            border-bottom: none;
        }

        .arg-key {
            width: 110px;
            flex-shrink: 0;
            padding: 10px 12px;
            background: #f8fafc;
            color: #475569;
            font-weight: 700;
            font-size: 14px;
        }

        .arg-value {
            flex: 1;
            padding: 10px 12px;
            color: #1f2937;
            font-size: 14px;
            line-height: 1.7;
            word-break: break-word;
            white-space: pre-wrap;
        }

        .arg-empty {
            padding: 10px 12px;
            color: #64748b;
            font-size: 14px;
        }

        .tool-result-text {
            background: #ffffff;
            border: 1px solid #e5e7eb;
            border-radius: 14px;
            padding: 12px 14px;
            color: #334155;
            font-size: 14px;
            line-height: 1.8;
            word-break: break-word;
            white-space: pre-wrap;
        }

        textarea,
        .stTextInput input {
            border-radius: 12px !important;
        }

        div[data-testid="stMultiSelect"] [data-baseweb="select"],
        div[data-testid="stTextInput"] input {
            min-height: 48px;
        }

        .stTabs [data-baseweb="tab-list"] {
            gap: 8px;
        }

        .stTabs [data-baseweb="tab"] {
            height: 42px;
            border-radius: 12px;
            padding: 0 16px;
            background: #f4f7fb;
        }

        .stTabs [aria-selected="true"] {
            background: #e8f0ff !important;
            color: #1d4ed8 !important;
        }

        @media (max-width: 900px) {
            .result-panel-head {
                display: block;
            }

            .summary-strip {
                grid-template-columns: 1fr;
                margin-top: 12px;
            }

            .st-key-enhance_panel [data-testid="stHorizontalBlock"] {
                gap: 0.75rem;
            }
        }
    </style>
    """,
    unsafe_allow_html=True,
)


# =========================
# 顶部标题
# =========================

st.markdown(
    """
    <div class="hero-card">
        <div class="hero-title">轻旅规划 · 智能体增强版</div>
    </div>
    """,
    unsafe_allow_html=True,
)


# =========================
# 主体布局
# =========================

with st.form("travel_plan_form"):
    st.markdown('<div class="panel-title">出行需求</div>', unsafe_allow_html=True)

    first_row = st.columns([1.25, 0.72, 0.72, 1], gap="medium")

    with first_row[0]:
        city = st.selectbox(
            "目的地",
            CITY_OPTIONS,
            index=0,
        )

        if city == "其他":
            city = st.text_input("请输入城市", "厦门")

    with first_row[1]:
        days = st.number_input("天数", min_value=1, max_value=10, value=2, step=1)

    with first_row[2]:
        people = st.number_input("人数", min_value=1, max_value=10, value=1, step=1)

    with first_row[3]:
        budget = st.number_input("总预算 / 元", min_value=100, max_value=50000, value=800, step=100)

    second_row = st.columns([1.2, 1.6], gap="medium")

    with second_row[0]:
        preference_options = st.multiselect(
            "偏好",
            PREFERENCE_OPTIONS,
            default=["自然风景", "轻松路线"],
        )

    with second_row[1]:
        extra = st.text_input(
            "补充说明",
            DEFAULT_FORM_DATA["extra"],
        )

    preference_text = "、".join(preference_options) if preference_options else "无特别偏好"

    default_prompt = (
        f"我想去{city}玩{days}天，{people}个人，总预算{budget}元，"
        f"偏好是{preference_text}。{extra}"
    )

    third_row = st.columns([2.8, 0.85], gap="medium")

    with third_row[0]:
        user_input = st.text_area(
            "最终提交给智能体的需求",
            default_prompt,
            height=92,
        )

    with third_row[1]:
        st.write("")
        st.write("")
        submitted = st.form_submit_button("生成行程规划", use_container_width=True)

with st.container(border=True, key="enhance_panel"):
    st.markdown('<div class="sub-title">增强能力状态</div>', unsafe_allow_html=True)
    enhance_cols = st.columns([1.05, 1.05, 1.05, 0.9, 0.9], gap="small")
    with enhance_cols[0]:
        render_metric_box("RAG 本地知识库", f"{len(TRAVEL_KNOWLEDGE_BASE)} 条")
    with enhance_cols[1]:
        render_metric_box("Memory 已记住规划", f"{len(st.session_state.travel_memory)} 轮")
    with enhance_cols[2]:
        render_metric_box("Skill 可用技能", f"{len(SKILL_LIBRARY)} 个")
    with enhance_cols[3]:
        history_label = "隐藏历史记录" if st.session_state.show_history else "查看历史记录"
        if st.button(history_label, use_container_width=True):
            st.session_state.show_history = not st.session_state.show_history
            st.rerun()
    with enhance_cols[4]:
        if st.button("清空记忆", use_container_width=True):
            clear_travel_memory()
            st.rerun()

    if st.session_state.show_history:
        st.divider()
        render_history_records()

# =========================
# 提交后运行 Agent
# =========================

if submitted:
    form_data = {
        "city": city,
        "days": days,
        "people": people,
        "budget": budget,
        "preference": preference_text,
        "extra": extra,
    }
    memory_context = build_memory_context(
        st.session_state.travel_memory,
        st.session_state.user_profile,
    )

    st.session_state.last_form_data = {
        **form_data,
    }
    st.session_state.last_memory_context = memory_context
    st.session_state.last_rag_context = _retrieve_travel_knowledge_text(
        user_input,
        city,
        preference_text,
    )
    st.session_state.last_skill_context = _apply_travel_skill_text(
        city,
        days,
        people,
        budget,
        preference_text,
    )

    try:
        with st.spinner("正在结合 RAG、Memory 和 Skill 生成规划..."):
            result = run_agent(user_input, memory_context=memory_context)

        messages = result.get("messages", [])
        st.session_state.final_answer = get_final_answer(messages)
        st.session_state.tool_steps = extract_tool_steps(messages)
        update_travel_memory(user_input, st.session_state.final_answer, form_data)

    except Exception as e:
        st.session_state.final_answer = ""
        st.session_state.tool_steps = []
        st.error("运行失败，请检查 API Key、模型名称、接口地址或依赖版本。")
        st.exception(e)


# =========================
# 生成结果区
# =========================

with st.container(border=True, key="result_panel"):
    current_data = st.session_state.last_form_data

    st.markdown(
        f"""
        <div class="result-panel-head">
            <div class="panel-title compact-title">生成结果</div>
            <div class="summary-strip">
                <div class="metric-box">
                    <div class="metric-label">目的地</div>
                    <div class="metric-value-small">{safe_text(current_data["city"])}</div>
                </div>
                <div class="metric-box">
                    <div class="metric-label">出行天数</div>
                    <div class="metric-value">{safe_text(current_data["days"])} 天</div>
                </div>
                <div class="metric-box">
                    <div class="metric-label">预算</div>
                    <div class="metric-value-small">{safe_text(current_data["budget"])} 元</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    if not st.session_state.final_answer:
        st.markdown(
            """
            <div class="empty-state">
                <div class="empty-title">等待生成</div>
                <div class="empty-desc">
                    点击上方按钮后，这里会显示行程规划结果和工具调用过程。
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    else:
        tab1, tab2, tab3 = st.tabs(["规划结果", "执行过程", "增强信息"])

        with tab1:
            st.markdown(
                """
                <div class="result-box">
                    <div class="sub-title">行程规划结果</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            st.markdown(st.session_state.final_answer)

        with tab2:
            st.markdown(
                """
                <div class="result-box">
                    <div class="sub-title">工具调用过程</div>
                </div>
                """,
                unsafe_allow_html=True,
            )
            render_tool_steps(st.session_state.tool_steps)

        with tab3:
            st.markdown(
                """
                <div class="result-box">
                    <div class="sub-title">RAG / Memory / Skill 增强信息</div>
                </div>
                """,
                unsafe_allow_html=True,
            )

            st.markdown("**Memory 会话记忆**")
            st.info(st.session_state.last_memory_context)

            st.markdown("**RAG 检索预览**")
            st.markdown(st.session_state.last_rag_context)

            st.markdown("**Skill 技能选择预览**")
            st.markdown(st.session_state.last_skill_context)
