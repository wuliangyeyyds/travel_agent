# travel_agent

本项目是综合实习课程的实验项目，主题为“轻旅规划 · 智能体增强版”。项目使用 Streamlit 构建网页界面，结合 LangChain Agent、RAG 本地知识检索、Memory 会话记忆和 Skill 规划技能，为用户生成结构化的旅行行程规划。

## 项目功能

- 出行需求填写：支持选择目的地、天数、人数、预算、旅行偏好和补充说明。
- 智能行程生成：根据用户需求输出按天组织的旅行方案。
- RAG 本地知识检索：从内置旅行知识库中检索与城市、偏好和需求相关的规划依据。
- Memory 会话记忆：保存近期规划记录，在后续生成中延续用户偏好。
- Skill 规划技能：根据预算、天气、拍照、美食、少走路等场景选择规划规则。
- 工具调用展示：在页面中展示 Agent 调用天气、景点、预算、路线优化等工具的过程。

## 技术栈

- Python
- Streamlit
- LangChain
- langchain-openai
- python-dotenv
- Kimi / Moonshot API

## 项目结构

```text
main.py            主程序，包含 Streamlit 页面、Agent、工具函数、RAG/Memory/Skill 逻辑
requirements.txt   Python 依赖列表
.gitignore         Git 忽略规则，排除 .env、缓存、虚拟环境和 IDE 文件
```

## 环境准备

建议使用虚拟环境运行：

```powershell
python -m venv .venv
.\.venv\Scripts\activate
pip install -r requirements.txt
```

## 配置 API Key

项目通过 `.env` 读取 Kimi API 配置。请在项目根目录新建 `.env` 文件：

```text
KIMI_API_KEY=你的Kimi API Key
KIMI_BASE_URL=https://api.moonshot.cn/v1
KIMI_MODEL=kimi-k2.6
```

`.env` 已经写入 `.gitignore`，不要上传到 GitHub。

## 运行方式

方式一：直接运行 Python 文件，程序会自动启动 Streamlit：

```powershell
python main.py
```

方式二：使用 Streamlit 命令启动：

```powershell
streamlit run main.py
```

启动后浏览器会打开本地页面，填写出行需求后点击“生成行程规划”即可查看结果。

## 实验说明

本实验主要展示智能体应用中的几类增强能力：

- RAG：通过本地旅行知识库补充规划依据。
- Memory：保存用户历史偏好，并在下一轮规划中继续使用。
- Skill：把可复用的旅行规划规则应用到不同场景。
- Tool Calling：让 Agent 按步骤调用天气查询、景点推荐、预算估算、路线优化和约束检查工具。

项目重点不只是生成旅行文案，而是展示一个带有工具调用链、知识检索、会话记忆和规则增强能力的旅行规划智能体。
