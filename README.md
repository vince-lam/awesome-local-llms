<div align="center">

# 👋 Awesome Local LLMs

### 10,000+ open-source LLM, agent, and local inference repos, tracked daily

[**llmrepos.com**](https://llmrepos.com) sorts them by how fast they are gaining stars, not by how many they have.

[![Browse llmrepos.com](https://img.shields.io/badge/browse-llmrepos.com-2ea44f?style=for-the-badge)](https://llmrepos.com)
[![Stars](https://img.shields.io/github/stars/vince-lam/awesome-local-llms?style=for-the-badge)](https://github.com/vince-lam/awesome-local-llms/stargazers)
[![Daily refresh](https://img.shields.io/github/actions/workflow/status/vince-lam/awesome-local-llms/update-stats.yml?style=for-the-badge&label=daily%20refresh)](https://github.com/vince-lam/awesome-local-llms/actions/workflows/update-stats.yml)
[![License: MIT](https://img.shields.io/badge/license-MIT-blue?style=for-the-badge)](LICENSE)

<a href="https://llmrepos.com"><img src="assets/llmrepos-demo.gif" alt="Animated demo of llmrepos.com filtering trending AI repos, browsing Skills and MCP, and searching repositories" width="100%"></a>

</div>

---

## What this is

A curated list of open-source projects for building with LLMs, covering the whole stack: model weights, training code, inference runtimes, agent frameworks, end-user apps, and the lists and tutorials that help you learn.

Each repo is checked once a day for stars, 1d/7d/30d star growth, forks, contributors, open issues, language, license, creation date, and time since last commit.

Two ways to use it:

- [**llmrepos.com**](https://llmrepos.com) has all 11,000+ repos, with search, growth sorting, and filters by category, subcategory, language, and license.
- **This README** mixes established leaders with projects gaining stars this week, regenerated every Monday.

Projects are organised into eight categories:

- **AI Engineering**: agent SDKs, orchestration, prompting & scaffolding, memory/RAG, tools & integrations, MCP, evaluation, and guardrails
- **Applications**: coding assistants, personal agents, productivity, content creation, research, data analytics, and automation
- **Infrastructure**: local runtimes, production serving, distributed & edge inference, optimisation, gateways, observability, and vector search
- **Model Development**: fine-tuning, training, RLHF, deep learning frameworks, dataset engineering, and interpretability
- **Models**: foundation, vision, audio/speech, embedding, on-device, and domain-specific model releases
- **Lists**: curated collections of prompts, tools, models, papers, and datasets
- **Tutorials**: getting-started guides, courses, roadmaps, and interview prep
- **Misc**: everything else

Each repo is tagged with one **category**, one or more **subcategories**, and a set of cross-cutting **keywords** (techniques, integrations, modalities, and domains such as `RAG`, `MCP`, or `Context engineering`).

**Contributions are welcome!** [Open an issue](https://github.com/vince-lam/awesome-local-llms/issues/new/choose) to suggest a missing repo, correct a listing, or improve the site.

## How the project has changed

This started in 2024 as a markdown list of local LLM tools that I edited by hand and kept in sync with a Google Sheet. It went out of date faster than I could edit it, so it became a pipeline instead.

| | 2024 | 2026 |
|---|---|---|
| Repos tracked | ~40, picked by hand | 8,600+, found via the GitHub API and classified automatically |
| Refresh | Manual, later weekly | Daily, via GitHub Actions into a [Turso](https://turso.tech) (libSQL) database |
| Ranking | Total stars | 1d/7d/30d star growth, so a repo shows up within days of taking off |
| Scope | Local inference and chat UIs | Agents, RAG, coding assistants, serving, model development, evals |
| Surface | This README | [llmrepos.com](https://llmrepos.com), plus this README |

## Elsewhere

- My write-up on local LLM tooling: <https://vinlam.com/posts/local-llm-options/>
- Older exports, no longer updated: [Google Sheet](https://docs.google.com/spreadsheets/d/1Xv38p90V3GiJXjq0a3qc24056Vicn1I5MG6QiFE6nVE/edit?usp=sharing) and [Airtable](https://airtable.com/apparaKqezkq2LECD/shrE26kWFaVU1cvgb)

## Weekly Open-Source LLM & Agent Rankings

These generated rankings combine the 20 most-starred active projects, the 20 largest seven-day movers outside that group, and up to three more movers from each category. Each project appears once. For the complete daily index, search, filters, and longer growth windows, use [llmrepos.com](https://llmrepos.com/?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel).

*Last Updated: 14/12/2026*

<!-- BEGIN_TABLE -->
## Established leaders

The 20 most-starred active projects.

|  # | Repo  |  Stars | 7d growth  | Category  | About  |
|----------|----------|----------|----------|----------|----------|
|  1 | [rea](https://github.com/morluto/rea)  | 499,182 | +7,287 (+1.5%)  | AI Engineering | Reverse engineer anything, Reimagine everything. RE anything from app behavior down to native binaries. Discord: https://discord.gg/reatools  |
|  2 | [openclaw](https://github.com/openclaw/openclaw)  | 396,157 | +401 (+0.1%)  | Applications  | The AI that really does things. Any OS. Any Platform. The lobster way. 🦞  |
|  3 | [skills](https://github.com/mattpocock/skills)  | 346,976 | +5,397 (+1.6%)  | AI Engineering | Skills for Real Engineers. Straight from my .agents directory.  |
|  4 | [superpowers](https://github.com/obra/superpowers)  | 337,689 | +3,532 (+1.1%)  | AI Engineering | An agentic skills framework & software development methodology that works.  |
|  5 | [ECC](https://github.com/affaan-m/ECC)  | 322,761 | +4,849 (+1.5%)  | AI Engineering | The agent harness performance optimization system. Skills, instincts, memory, security, and research-first development for Claude Code, Codex, Opencode, Cursor and beyond.  |
|  6 | [deepseek-harness](https://github.com/deepseek-ai/deepseek-harness)  | 294,919 | +3,157 (+1.1%)  | AI Engineering | DeepSeek Harness: Everything is a Plugin.  |
|  7 | [hermes-agent](https://github.com/NousResearch/hermes-agent)  | 272,077 | +3,202 (+1.2%)  | AI Engineering | The agent that grows with you  |
|  8 | [opencode](https://github.com/anomalyco/opencode)  | 233,013 | +1,501 (+0.6%)  | Applications  | The open source coding agent.  |
|  9 | [firecrawl](https://github.com/firecrawl/firecrawl)  | 220,277 | +2,516 (+1.2%)  | AI Engineering | Firecrawl is the knowledge infrastructure to make your agents smarter. It connects your agents to the web, and to Alexandria, our library of everything else.  |
|  10 | [n8n](https://github.com/n8n-io/n8n)  | 214,131 | +747 (+0.4%)  | AI Engineering | Fair-code workflow automation platform with native AI capabilities. Combine visual building with custom code, self-host or cloud, 400+ integrations.  |
|  11 | [ponytail](https://github.com/DietrichGebert/ponytail)  | 212,965 | +6,745 (+3.3%)  | AI Engineering | Makes your AI agent think like the laziest senior dev in the room. The best code is the code you never wrote.  |
|  12 | [skills](https://github.com/anthropics/skills)  | 207,968 | +2,654 (+1.3%)  | AI Engineering | Public repository for Agent Skills  |
|  13 | [markitdown](https://github.com/microsoft/markitdown)  | 201,805 | +1,630 (+0.8%)  | AI Engineering | Python tool for converting files and office documents to Markdown.  |
|  14 | [ollama](https://github.com/ollama/ollama)  | 190,204 | +771 (+0.4%)  | Infrastructure | Get up and running with Inkling, Kimi, GLM, MiniMax, DeepSeek, gpt-oss, Qwen, Gemma and other models.  |
|  15 | [AutoGPT](https://github.com/Significant-Gravitas/AutoGPT)  | 188,513 | +186 (+0.1%)  | Applications  | AutoGPT gives you a team of AI experts for research, content, sales, and operations. Use the managed platform or self-host with your own infrastructure and model access.  |
|  16 | [orca](https://github.com/stablyai/orca)  | 182,308 | +20,524 (+12.7%) | AI Engineering | Orca lets you run a fleet of bots with your own subscription (e.g. Claude Code, Grok, Agy, Codex). Available on desktop, mobile and remote runtime.  |
|  17 | [prompts.chat](https://github.com/f/prompts.chat)  | 180,017 | +621 (+0.3%)  | AI Engineering | f.k.a. Awesome ChatGPT Prompts. Share, discover, and collect prompts from the community. Free and open source — self-host for your organization with complete privacy.  |
|  18 | [agency-agents](https://github.com/msitarzewski/agency-agents)  | 175,429 | +1,978 (+1.1%)  | AI Engineering | A complete AI agency at your fingertips - From frontend wizards to Reddit community ninjas, from whimsy injectors to reality checkers. Each agent is a specialized expert with personality, processes, and proven deliverables. |
|  19 | [transformers](https://github.com/huggingface/transformers)  | 169,811 | +88 (+0.1%)  | Infrastructure | 🤗 Transformers: the model-definition framework for state-of-the-art machine learning models in text, vision, audio, and multimodal models, for both inference and training.  |
|  20 | [ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | 163,639 | +3,518 (+2.2%)  | AI Engineering | An AI skill that provides design intelligence for building professional UI/UX across multiple platforms.  |

## Trending this week

The 20 largest seven-day star gains, excluding established leaders.

|  # | Repo  |  Stars | 7d growth  | Category  | About  |
|----------|----------|----------|----------|----------|----------|
|  1 | [sculta](https://github.com/wrong-nebula/sculta)  |  25,616 | +13,710 (+115.2%) | AI Engineering | A 1.2 MB pure-Rust 3D modeling engine for AI agents, an independent alternative to headless Blender: B-rep modeling, CLI, and MCP server  |
|  2 | [dsh-Go](https://github.com/ccch1mneyyy/dsh-Go)  |  53,494 | +13,604 (+34.1%)  | Applications  | dsh-go — DeepSeek Harness 装进口袋：手机本机运行，也能遥控你的电脑。  |
|  3 | [magnitude](https://github.com/magnitudedev/magnitude)  |  19,432 | +8,514 (+78.0%)  | Infrastructure | Open source inference engine that spreads models across your GPU, RAM, and SSD so they run on everyday Macs and PCs. Works on Apple Silicon, NVIDIA, AMD, Intel, or just a CPU.  |
|  4 | [hindsight](https://github.com/hindsightai/hindsight)  |  73,050 | +7,742 (+11.9%)  | AI Engineering | Hindsight: Agent Memory That Learns  |
|  5 | [ARTEX](https://github.com/BaaRai/ARTEX)  |  41,181 | +7,469 (+22.2%)  | Applications  | ARTEX: AI autonomous penetration testing system. Self-hosted, model-agnostic, evidence-backed findings. Community continuation of Autumn-27/ARTEX, AGPL-3.0.  |
|  6 | [FreeHand](https://github.com/microsoft/FreeHand)  |  11,664 | +7,435 (+175.8%)  | AI Engineering | The bitter lesson, applied to agent harnesses: preset workflows help weaker models but hold frontier ones back. Freehand keeps only one bash tool, a ~200-word prompt, a context the model manages itself, and a meter for context, cost and time, and leaves the rest to the model.  |
|  7 | [archify](https://github.com/tt-a1i/archify)  | 110,106 | +5,310 (+5.1%)  | AI Engineering | Turn any idea, plan, or codebase into an interactive diagram or one-page answer: 10 diagram types, Architecture Diagnosis, Story video and PR walkthroughs. An Agent Skill for Claude Code, Codex, Cursor and more.  |
|  8 | [Decepticon](https://github.com/BitterSecurity/Decepticon)  |  13,293 | +5,154 (+63.3%)  | Applications  | Autonomous Hacking Agent for Red Team  |
|  9 | [LangBot](https://github.com/langbot-app/LangBot)  |  24,691 | +5,094 (+26.0%)  | AI Engineering | AI agents that work in your chats - 让 AI 在对话里干活 / Workflow、Agent、Knowledge、Plugins / Bots for Discord / Slack / LINE / Telegram / WeChat(企业微信, 企微智能机器人, 公众号) / 飞书 / 钉钉 / QQ / WhatsApp / Matrix e.g. Integrated with ChatGPT(GPT), DeepSeek, Dify, n8n, Langflow, Coze, Claude, Gemini, GLM, Ollama, SiliconFlow, Kimi, openclaw / hermes agent, Multica |
|  10 | [context-mode](https://github.com/mksglu/context-mode)  |  40,044 | +5,072 (+14.5%)  | Applications  | Free, local plugin that keeps tool output out of your coding agent's context window. Sandbox and SQLite FTS5 search, 99% fewer bytes in context. Works with Claude Code, Codex, Pi, OMP, OpenCode, Gemini CLI, Copilot CLI and 4 more agents. Zero telemetry.  |
|  11 | [moss](https://github.com/usemoss/moss)  |  5,831 | +4,637 (+388.4%)  | Infrastructure | Low-latency LLM inference with built-in retrieval for voice, web, and long-running agents. Python, TypeScript, and an OpenAI-compatible API.  |
|  12 | [security-audit-skill](https://github.com/cloudflare/security-audit-skill) |  87,522 | +4,613 (+5.6%)  | AI Engineering | A coding-agent skill for multi-phase security audits with independently verified, machine-readable findings  |
|  13 | [icm-architect](https://github.com/RinDig/icm-architect)  |  12,227 | +4,438 (+57.0%)  | AI Engineering | Agent skill: design any process, idea, or problem into an ICM workspace (folder structure as agent architecture), or restructure an existing folder into one  |
|  14 | [awesome-design-md](https://github.com/VoltAgent/awesome-design-md)  | 140,453 | +4,167 (+3.1%)  | AI Engineering | A collection of DESIGN.md files analysis by popular brand design systems. Drop one into your project and let coding agents generate a matching UI.  |
|  15 | [VoiceStudio](https://github.com/debpalash/VoiceStudio)  | 127,648 | +3,950 (+3.2%)  | Applications  | VoiceStudio is the open-source, fully-local ElevenLabs alternative — voice cloning, voice design, video dubbing, dictation, transcription & audiobook creation in 646 languages.  |
|  16 | [locally-uncensored](https://github.com/PurpleDoubleD/locally-uncensored)  |  8,940 | +3,768 (+72.9%)  | AI Engineering | The all-in-one local AI studio for your desktop: chat, image and video generation and a coding agent in one free, open source app. Windows and Linux. No Docker, no terminal, no cloud required.  |
|  17 | [openui](https://github.com/thesysdev/openui)  |  23,611 | +3,717 (+18.7%)  | AI Engineering | The Open Standard for Generative UI  |
|  18 | [impeccable](https://github.com/pbakaus/impeccable)  | 126,433 | +3,205 (+2.6%)  | AI Engineering | The design vocabulary for your coding agent. Steer with polish and bolder, review with critique and audit, catch AI slop before it ships.  |
|  19 | [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar)  |  29,663 | +3,123 (+11.8%)  | Applications  | A toolbox of film styles made in code for Claude Code: 99 ready to use, and your own. Each style is a style prompt plus a demo film made entirely in code by Claude Opus 5.5, with no video model. By Lemomo. · 一套用代码做片的风格工具箱：99 种现成风格，也能做出你自己的  |
|  20 | [worldmonitor](https://github.com/koala73/worldmonitor)  |  94,685 | +3,112 (+3.4%)  | Applications  | Open-source real-time global intelligence dashboard, REST API, and MCP server — live geopolitics, conflicts, shipping chokepoints, markets, and country risk.  |

## Trending by category

Up to three more weekly movers from each category. Projects already shown above are omitted.

### [AI Engineering](https://llmrepos.com/categories/ai-engineering?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [graphify](https://github.com/Graphify-Labs/graphify)  | 160,847 | +2,875 (+1.8%) | Turn any codebase, with its docs, SQL schemas, configs, and PDFs, into a queryable knowledge graph. A /graphify skill for Claude Code, Cursor, Codex, and Gemini CLI: local deterministic AST parsing, every edge explained, no vector store.  |
|  2 | [dsh-our-free-model](https://github.com/Ebony-Vinyl/dsh-our-free-model) |  98,254 | +2,767 (+2.9%) | 在 dsh 里装上这个插件即可，无需登录、注册或填 API Key，就能使用包括 DeepSeek V4.1 Flash、Kimi K3 在内的前沿模型——完全免费，不限量。 All you do is install this plugin in dsh: no login, no sign-up, no API key — the frontier models are just there, DeepSeek V4.1 Flash and Kimi K3 among them. Completely free, with no usage cap. |
|  3 | [humanizer](https://github.com/blader/humanizer)  |  80,613 | +2,764 (+3.6%) | Agent skill that removes signs of AI-generated writing from text  |

### [Applications](https://llmrepos.com/categories/applications?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [Agent-Reach](https://github.com/Panniantong/Agent-Reach)  | 120,249 | +2,505 (+2.1%)  | Give your AI agent eyes to see the entire internet. Read & search Twitter, Reddit, YouTube, GitHub, Bilibili, XiaoHongShu — one CLI, zero API fees.  |
|  2 | [sellbird](https://github.com/ethanplusai/sellbird)  |  11,140 | +2,306 (+26.1%) | Sellbird (formerly Harvey): the open-source outreach platform that runs on your Claude or ChatGPT plan. Finds companies and decision makers, verifies emails, writes personal cold email, sends it and handles the replies. |
|  3 | [f-ck_data_brokers](https://github.com/gary23w/f-ck_data_brokers) |  7,140 | +2,268 (+46.6%) | f*ck_data_brokers.py is a free, open-source Python script that sends opt-out and deletion requests to data brokers on your behalf.  |

### [Infrastructure](https://llmrepos.com/categories/infrastructure?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [xerj](https://github.com/xerj-org/xerj)  |  27,247 | +2,050 (+8.1%) | AI search engine and MCP server for bots and agents. One Rust binary indexes code, docs, logs, JSONL/CSV and PDFs for BM25 full-text, vector and hybrid search, code search without grep, agent memory and RAG. Elasticsearch-compatible API; Corpus Hub serves hundreds of reference memory corpora. |
|  2 | [OmniRoute](https://github.com/cheaper-inference/OmniRoute) |  94,025 | +1,335 (+1.4%) | ~11.8B free tokens a month. 505 providers, 76 with free access. 297 free models. One OpenAI-compatible endpoint. Smart routing, quota-aware fallback, caching, token compression, encrypted keys. Free and open source (MIT). Works with Claude Code, Codex, Cursor, Cline and Copilot.  |
|  3 | [llama.cpp](https://github.com/ggml-org/llama.cpp)  | 139,238 | +1,235 (+0.9%) | LLM inference in C/C++  |

### [Model Development](https://llmrepos.com/categories/model-development?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [unsloth](https://github.com/unslothai/unsloth)  |  83,979 | +2,116 (+2.6%)  | Local UI to run and train LLMs and diffusion models. Supports GGUF, MLX, Qwen4, DeepSeek-V4.1, MiniMax-H3, Gemma 4, FLUX and more.  |
|  2 | [llm.asm](https://github.com/alesha-pro/llm.asm)  |  7,980 | +1,496 (+23.1%) | Beyond Linux, CUDA, and the OS: bare-metal UEFI Ring-0 self-evolving AI OS running Qwen4-35B-A3B on a single RTX 3090 in pure x86-64 NASM & SM86 SASS (150 tok/s, 64K ctx in 22 GB VRAM, Tiny C + hot-reload). |
|  3 | [LoongSage](https://github.com/baidu-baige/LoongSage) |  1,906 | +445 (+30.5%)  | A production-grade, high-efficiency Agentic RL framework for frontier LLMs with validated recipes.  |

### [Models](https://llmrepos.com/categories/models?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [GPT-SoVITS](https://github.com/bilibili/GPT-SoVITS)  |  64,608 | +162 (+0.3%)  | 1 min voice data can also be used to train a good TTS model! (few shot voice cloning)  |
|  2 | [pocket-tank](https://github.com/mediacutlet/pocket-tank) |  459 | +138 (+43.0%) | A 14M-parameter LLM keeps a virtual fish tank alive on an $8 ESP32-S3 — distilled from a 26B teacher into 7.56 MB, no network.  |
|  3 | [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx)  |  16,618 | +137 (+0.8%)  | Speech-to-text, text-to-speech, speaker diarization, speech enhancement, source separation, and VAD using next-gen Kaldi with onnxruntime without Internet connection. Support embedded systems, Android, iOS, HarmonyOS, Raspberry Pi, RISC-V, RK NPU, Axera NPU, Ascend NPU, x86_64 servers, websocket server/client, support 12 programming languages |

### [Lists](https://llmrepos.com/categories/lists?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) |  15,256 | +1,526 (+11.1%) | Make games with your AI coding agent: 79 game-dev skills and a router for Godot, Unity, Unreal, Roblox, three.js, Phaser and 6 more engines. Checked on the real engines. |
|  2 | [Skills](https://github.com/MengTo/Skills)  |  10,440 | +924 (+9.7%)  | Agent skills for designers and builders using Codex, Claude, Cursor, and other AI coding agents  |
|  3 | [awesome-remote-mcp-servers](https://github.com/punkpeye/awesome-remote-mcp-servers)  |  5,701 | +610 (+12.0%)  | A collection of remote MCP servers.  |

### [Tutorials](https://llmrepos.com/categories/tutorials?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [ai-agent-book](https://github.com/bojieli/ai-agent-book)  |  61,509 | +548 (+0.9%)  | 《深入理解 AI Agent：设计原理与工程实践》（李博杰 著）开源主仓库：全书正文、编译版 PDF 与按章配套代码  |
|  2 | [how-to-train-your-gpt-zh](https://github.com/l0K1ngg/how-to-train-your-gpt-zh)  |  743 | +220 (+42.1%) | How to Train Your GPT 中文版：从零手写一个 GPT（分词、注意力、训练、推理、LoRA/QLoRA/DPO 微调），每行代码都有中文注释 |
|  3 | [An-Illustrated-Guide-To-AI-Agents](https://github.com/HandsOnLLM/An-Illustrated-Guide-To-AI-Agents) |  1,147 | +194 (+20.4%) | Official code repo for the O'Reilly Book - "An Illustrated Guide to AI Agents"  |

### [Misc](https://llmrepos.com/categories/misc?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [keyline-icons](https://github.com/keyline-icons/keyline-icons)  |  427 | +134 (+45.7%) | 2,609 free MIT icons in stroke, two-tone, duotone and fill, rounded or sharp: 20,872 SVGs on one 24×24 grid. Built for shadcn/ui. |
|  2 | [PublicFreeSuffix](https://github.com/PublicFreeSuffix/PublicFreeSuffix) |  447 | +39 (+9.6%)  | Free Domain Name For Everyone  |
|  3 | [gogs](https://github.com/gogs/gogs)  |  48,050 | +19 (+0.0%)  | The painless way to host your own Git service  |
<!-- END_TABLE -->

The rankings above require more than 100 stars and a commit within the last 60 days. Weekly movers need a complete seven-day history. [llmrepos.com](https://llmrepos.com/?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel) has the full index, refreshed daily.

## Inspired By

* <https://github.com/janhq/awesome-local-ai>
* <https://huyenchip.com/2024/03/14/ai-oss.html>
* <https://github.com/mahseema/awesome-ai-tools>
* <https://github.com/steven2358/awesome-generative-ai>
* <https://github.com/e2b-dev/awesome-ai-agents>
* <https://github.com/aimerou/awesome-ai-papers>
* <https://github.com/DefTruth/Awesome-LLM-Inference>
* <https://github.com/youssefHosni/Awesome-AI-Data-GitHub-Repos>
