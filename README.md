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
- [aipulse24](https://aipulse24.net/) - Free VRAM-fit, LLM/agent cost and GPU ROI calculators for local inference, with a zero-API-key [MCP server](https://github.com/hahachenchen58-web/aipulse24-mcp).

- My write-up on local LLM tooling: <https://vinlam.com/posts/local-llm-options/>
- Older exports, no longer updated: [Google Sheet](https://docs.google.com/spreadsheets/d/1Xv38p90V3GiJXjq0a3qc24056Vicn1I5MG6QiFE6nVE/edit?usp=sharing) and [Airtable](https://airtable.com/apparaKqezkq2LECD/shrE26kWFaVU1cvgb)

## Weekly Open-Source LLM & Agent Rankings

These generated rankings combine the 20 most-starred active projects, the 20 largest seven-day movers outside that group, and up to three more movers from each category. Each project appears once. For the complete daily index, search, filters, and longer growth windows, use [llmrepos.com](https://llmrepos.com/?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel).

*Last Updated: 21/12/2026*

<!-- BEGIN_TABLE -->
## Established leaders

The 20 most-starred active projects.

|  # | Repo  |  Stars | 7d growth  | Category  | About  |
|----------|----------|----------|----------|----------|----------|
|  1 | [rea](https://github.com/morluto/rea)  | 505,949 | +6,767 (+1.4%)  | AI Engineering | Reverse engineer anything, Reimagine everything. RE anything from app behavior down to native binaries. Discord: https://discord.gg/reatools  |
|  2 | [openclaw](https://github.com/openclaw/openclaw)  | 396,546 | +389 (+0.1%)  | Applications  | The AI that really does things. Any OS. Any Platform. The lobster way. 🦞  |
|  3 | [skills](https://github.com/mattpocock/skills)  | 354,070 | +7,094 (+2.0%)  | AI Engineering | Skills for Real Engineers. Straight from my .agents directory.  |
|  4 | [superpowers](https://github.com/obra/superpowers)  | 341,459 | +3,770 (+1.1%)  | AI Engineering | An agentic skills framework & software development methodology that works.  |
|  5 | [ECC](https://github.com/affaan-m/ECC)  | 325,874 | +3,113 (+1.0%)  | AI Engineering | The agent harness performance optimization system. Skills, instincts, memory, security, and research-first development for Claude Code, Codex, Opencode, Cursor and beyond.  |
|  6 | [deepseek-harness](https://github.com/deepseek-ai/deepseek-harness)  | 298,082 | +3,163 (+1.1%)  | AI Engineering | DeepSeek Harness: Everything is a Plugin.  |
|  7 | [hermes-agent](https://github.com/NousResearch/hermes-agent)  | 274,983 | +2,906 (+1.1%)  | AI Engineering | The agent that grows with you  |
|  8 | [opencode](https://github.com/anomalyco/opencode)  | 234,884 | +1,871 (+0.8%)  | Applications  | The open source coding agent.  |
|  9 | [firecrawl](https://github.com/firecrawl/firecrawl)  | 222,434 | +2,157 (+1.0%)  | AI Engineering | Firecrawl is the knowledge infrastructure to make your agents smarter. It connects your agents to the web, and to Alexandria, our library of everything else.  |
|  10 | [ponytail](https://github.com/DietrichGebert/ponytail)  | 217,372 | +4,407 (+2.1%)  | AI Engineering | Makes your AI agent think like the laziest senior dev in the room. The best code is the code you never wrote.  |
|  11 | [n8n](https://github.com/n8n-io/n8n)  | 214,813 | +682 (+0.3%)  | AI Engineering | Fair-code workflow automation platform with native AI capabilities. Combine visual building with custom code, self-host or cloud, 400+ integrations.  |
|  12 | [skills](https://github.com/anthropics/skills)  | 210,336 | +2,368 (+1.1%)  | AI Engineering | Public repository for Agent Skills  |
|  13 | [markitdown](https://github.com/microsoft/markitdown)  | 203,194 | +1,389 (+0.7%)  | AI Engineering | Python tool for converting files and office documents to Markdown.  |
|  14 | [orca](https://github.com/stablyai/orca)  | 200,181 | +17,873 (+9.8%) | AI Engineering | Orca lets you run a fleet of bots with your own subscription (e.g. Claude Code, Grok, Agy, Codex). Available on desktop, mobile and remote runtime.  |
|  15 | [ollama](https://github.com/ollama/ollama)  | 190,906 | +702 (+0.4%)  | Infrastructure | Get up and running with Inkling, Kimi, GLM, MiniMax, DeepSeek, gpt-oss, Qwen, Gemma and other models.  |
|  16 | [AutoGPT](https://github.com/Significant-Gravitas/AutoGPT)  | 188,654 | +141 (+0.1%)  | Applications  | AutoGPT gives you a team of AI experts for research, content, sales, and operations. Use the managed platform or self-host with your own infrastructure and model access.  |
|  17 | [prompts.chat](https://github.com/f/prompts.chat)  | 180,454 | +437 (+0.2%)  | AI Engineering | f.k.a. Awesome ChatGPT Prompts. Share, discover, and collect prompts from the community. Free and open source — self-host for your organization with complete privacy.  |
|  18 | [agency-agents](https://github.com/msitarzewski/agency-agents)  | 177,104 | +1,675 (+1.0%)  | AI Engineering | A complete AI agency at your fingertips - From frontend wizards to Reddit community ninjas, from whimsy injectors to reality checkers. Each agent is a specialized expert with personality, processes, and proven deliverables. |
|  19 | [transformers](https://github.com/huggingface/transformers)  | 170,074 | +263 (+0.2%)  | Infrastructure | 🤗 Transformers: the model-definition framework for state-of-the-art machine learning models in text, vision, audio, and multimodal models, for both inference and training.  |
|  20 | [ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | 166,179 | +2,540 (+1.6%)  | AI Engineering | An AI skill that provides design intelligence for building professional UI/UX across multiple platforms.  |

## Trending this week

The 20 largest seven-day star gains, excluding established leaders.

|  # | Repo  |  Stars | 7d growth  | Category  | About  |
|----------|----------|----------|----------|----------|----------|
|  1 | [dsh-Go](https://github.com/ccch1mneyyy/dsh-Go)  |  67,786 | +14,292 (+26.7%)  | Applications  | dsh-go — DeepSeek Harness 装进口袋：手机本机运行，也能遥控你的电脑。  |
|  2 | [sculta](https://github.com/wrong-nebula/sculta)  |  34,477 | +8,861 (+34.6%)  | AI Engineering | A 1.2 MB pure-Rust 3D modeling engine for AI agents, an independent alternative to headless Blender: B-rep modeling, CLI, and MCP server  |
|  3 | [Decepticon](https://github.com/BitterSecurity/Decepticon)  |  21,285 | +7,992 (+60.1%)  | Applications  | Autonomous Hacking Agent for Red Team  |
|  4 | [popost](https://github.com/PopostAI/popost)  |  7,454 | +7,168 (+2506.3%) | Applications  | Remake viral videos and image posts with AI agents. Turn links from 10+ platforms, including TikTok, Instagram, and YouTube, into editable projects. 200+ templates and support for 20+ agents including Codex and Claude Code. Free to run locally.  |
|  5 | [ARTEX](https://github.com/BaaRai/ARTEX)  |  48,006 | +6,825 (+16.6%)  | Applications  | ARTEX: AI autonomous penetration testing system. Self-hosted, model-agnostic, evidence-backed findings. Community continuation of Autumn-27/ARTEX, AGPL-3.0.  |
|  6 | [cinetic](https://github.com/Leonxlnx/cinetic)  |  7,460 | +5,593 (+299.6%)  | AI Engineering | Cinematic launch films and motion design from code, directed by your coding agent.  |
|  7 | [claude-code-best-practice](https://github.com/shanraisshan/claude-code-best-practice) |  74,560 | +4,678 (+6.7%)  | Applications  | from vibe coding to agentic engineering - practice makes claude perfect  |
|  8 | [VoiceStudio](https://github.com/debpalash/VoiceStudio)  | 131,960 | +4,312 (+3.4%)  | Applications  | VoiceStudio is the open-source, fully-local ElevenLabs alternative — voice cloning, voice design, video dubbing, dictation, transcription & audiobook creation in 646 languages.  |
|  9 | [magnitude](https://github.com/magnitudedev/magnitude)  |  23,524 | +4,092 (+21.1%)  | Infrastructure | Open source inference engine that spreads models across your GPU, RAM, and SSD so they run on everyday Macs and PCs. Works on Apple Silicon, NVIDIA, AMD, Intel, or just a CPU.  |
|  10 | [explainer-video](https://github.com/doorlessai/explainer-video)  |  4,593 | +4,044 (+736.6%)  | AI Engineering | Recreate the visual styles of 100+ viral YouTube 3D & animation channels (Vox, Kurzgesagt, Fern, 3Blue1Brown & more) in pure Three.js & Canvas code — $0 AI video cost. Skill for Claude Code, Codex, Antigravity & Cursor.  |
|  11 | [f-ck_data_brokers](https://github.com/gary23w/f-ck_data_brokers)  |  11,071 | +3,931 (+55.1%)  | Applications  | f*ck_data_brokers.py is a free, open-source Python script that sends opt-out and deletion requests to data brokers on your behalf.  |
|  12 | [context-mode](https://github.com/mksglu/context-mode)  |  43,416 | +3,372 (+8.4%)  | Applications  | Free, local plugin that keeps tool output out of your coding agent's context window. Sandbox and SQLite FTS5 search, 99% fewer bytes in context. Works with Claude Code, Codex, Pi, OMP, OpenCode, Gemini CLI, Copilot CLI and 4 more agents. Zero telemetry. |
|  13 | [awesome-design-md](https://github.com/VoltAgent/awesome-design-md)  | 143,441 | +2,988 (+2.1%)  | AI Engineering | A collection of DESIGN.md files analysis by popular brand design systems. Drop one into your project and let coding agents generate a matching UI.  |
|  14 | [OpenHack](https://github.com/openhackai/OpenHack)  |  3,278 | +2,776 (+553.0%)  | Applications  | The #1 Open Source Pentest Harness  |
|  15 | [archify](https://github.com/tt-a1i/archify)  | 112,814 | +2,708 (+2.5%)  | AI Engineering | Turn any idea, plan, or codebase into an interactive diagram or one-page answer: 10 diagram types, Architecture Diagnosis, Story video and PR walkthroughs. An Agent Skill for Claude Code, Codex, Cursor and more.  |
|  16 | [taste-skill](https://github.com/Leonxlnx/taste-skill)  | 131,792 | +2,592 (+2.0%)  | AI Engineering | Agent skills that give coding agents taste: art direction, reference images and a browser check instead of generic AI pages  |
|  17 | [impeccable](https://github.com/pbakaus/impeccable)  | 128,996 | +2,563 (+2.0%)  | AI Engineering | The design vocabulary for your coding agent. Steer with polish and bolder, review with critique and audit, catch AI slop before it ships.  |
|  18 | [OpenMontage](https://github.com/OpenMontageInc/OpenMontage)  |  90,081 | +2,532 (+2.9%)  | Applications  | Create and edit videos with AI agents. OpenMontage is an open-source video production system that turns plain-language prompts into complete videos, from scripting and animation to voiceovers, editing and final rendering.  |
|  19 | [graphify](https://github.com/Graphify-Labs/graphify)  | 163,318 | +2,471 (+1.5%)  | AI Engineering | Turn any codebase, with its docs, SQL schemas, configs, and PDFs, into a queryable knowledge graph. A /graphify skill for Claude Code, Cursor, Codex, and Gemini CLI: local deterministic AST parsing, every edge explained, no vector store.  |
|  20 | [hindsight](https://github.com/hindsightai/hindsight)  |  75,486 | +2,436 (+3.3%)  | AI Engineering | Hindsight: Agent Memory That Learns  |

## Trending by category

Up to three more weekly movers from each category. Projects already shown above are omitted.

### [AI Engineering](https://llmrepos.com/categories/ai-engineering?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [humanizer](https://github.com/blader/humanizer)  |  82,997 | +2,384 (+3.0%)  | Agent skill that removes signs of AI-generated writing from text  |
|  2 | [omega](https://github.com/future-agi/omega)  |  2,523 | +2,279 (+934.0%) | Next-generation open-source framework for long-running, self-improving autonomous AI agents and agent teams (Apache-2.0)  |
|  3 | [FreeHand](https://github.com/microsoft/FreeHand) |  13,913 | +2,249 (+19.3%)  | The bitter lesson, applied to agent harnesses: preset workflows help weaker models but hold frontier ones back. Freehand keeps only one bash tool, a ~200-word prompt, a context the model manages itself, and a meter for context, cost and time, and leaves the rest to the model. |

### [Applications](https://llmrepos.com/categories/applications?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [Agent-Reach](https://github.com/Panniantong/Agent-Reach)  | 122,560 | +2,311 (+1.9%)  | Give your AI agent eyes to see the entire internet. Read & search Twitter, Reddit, YouTube, GitHub, Bilibili, XiaoHongShu — one CLI, zero API fees.  |
|  2 | [magpie](https://github.com/yetone/magpie)  |  50,853 | +2,168 (+4.5%)  | Pool every plan you pay for — Claude, ChatGPT, Copilot, GLM Coding Plan, Kimi Code and more — and use them in any agent: Claude Code, Codex, Claude Desktop… When one runs out, the next takes over.  |
|  3 | [OpenUltron](https://github.com/codeWithNitish01/OpenUltron) |  2,402 | +2,142 (+823.8%) | Your own voice AI assistant ("Ultron") for your PC, for $0. It knows your voice and answers only you, not the TV or a stranger. Live neural-orb HUD, offline wake word, free NVIDIA Nemotron/OpenRouter brain, local Ollama fallback. Built on Stanford's OpenJarvis. |

### [Infrastructure](https://llmrepos.com/categories/infrastructure?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [all-uncensored-ai](https://github.com/51bodila/all-uncensored-ai) |  8,289 | +1,720 (+26.2%) | Your own uncensored AI on your computer or phone. One command checks your device, picks the best ranked model, installs and tunes it in Ollama. Free, offline, private.  |
|  2 | [OmniRoute](https://github.com/cheaper-inference/OmniRoute)  |  95,317 | +1,292 (+1.4%)  | ~11.8B free tokens a month. 541 providers, 78 with free access. 311 free models. One OpenAI-compatible endpoint. Smart routing, quota-aware fallback, caching, token compression, encrypted keys. Free and open source (MIT). Works with Claude Code, Codex, Cursor, Cline and Copilot. |
|  3 | [llmfit](https://github.com/AlexsJones/llmfit)  |  41,748 | +1,145 (+2.8%)  | Hundreds of models & providers. One command to find what runs on your hardware.  |

### [Model Development](https://llmrepos.com/categories/model-development?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [llm.asm](https://github.com/alesha-pro/llm.asm) |  9,258 | +1,278 (+16.0%) | Beyond Linux, CUDA, and the OS: bare-metal UEFI Ring-0 self-evolving AI OS running Qwen4-35B-A3B on a single RTX 3090 in pure x86-64 NASM & SM86 SASS (150 tok/s, 64K ctx in 22 GB VRAM, Tiny C + hot-reload).  |
|  2 | [unsloth](https://github.com/unslothai/unsloth)  |  84,832 | +853 (+1.0%)  | Run and train LLMs and diffusion models locally. Supports GGUF, MLX, Qwen4, DeepSeek-V4.1, Gemma 4, FLUX and more.  |
|  3 | [OTel](https://github.com/farbodtavakkoli/OTel)  |  1,871 | +512 (+37.7%)  | Open Telco (OTel) AI: an open ecosystem of telecom models, datasets, benchmarks, and reproducible training and inference recipes. A shared AI foundation that gives operators the freedom to choose their models, software, hardware, and infrastructure. |

### [Models](https://llmrepos.com/categories/models?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [GPT-SoVITS](https://github.com/bilibili/GPT-SoVITS)  |  65,012 | +404 (+0.6%)  | 1 min voice data can also be used to train a good TTS model! (few shot voice cloning)  |
|  2 | [AmphionLive](https://github.com/AmphionTeam/AmphionLive) |  435 | +141 (+48.0%) | AmphionLive: An open-source full-duplex voice interaction agent. Open models, data, and harness. Research preview for full-duplex voice features in SkyDive. |
|  3 | [VLX-Decide](https://github.com/om-ai-lab/VLX-Decide)  |  383 | +135 (+54.4%) | A robust decision model for multimodal agents with MoR  |

### [Lists](https://llmrepos.com/categories/lists?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) |  16,924 | +1,668 (+10.9%) | Game dev agent skills for Claude Code, Codex, Cursor and more. 82 game development skills for Godot, Unity, Unreal, Bevy, Phaser, three.js, Roblox and 5 more engines, with a router that picks what your project needs. Game Loop turns a rough idea into a playable game and refines it through playtests. |
|  2 | [Skills](https://github.com/MengTo/Skills)  |  11,814 | +1,374 (+13.2%) | Agent skills for designers and builders using Codex, Claude, Cursor, and other AI coding agents  |
|  3 | [awesome-remote-mcp-servers](https://github.com/punkpeye/awesome-remote-mcp-servers)  |  6,299 | +598 (+10.5%)  | A collection of remote MCP servers.  |

### [Tutorials](https://llmrepos.com/categories/tutorials?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [prompt-and-agent-engineering](https://github.com/O2eg/prompt-and-agent-engineering) |  1,218 | +592 (+94.6%) | A practical guide to prompt engineering and agentic software development, from writing and evaluating prompts to guiding coding agents with specs, project instructions, and code review. |
|  2 | [how-agentic](https://github.com/datawhalechina/how-agentic)  |  2,135 | +414 (+24.1%) | 📚 《从零开始设计智能体》  |
|  3 | [ai-agent-book](https://github.com/bojieli/ai-agent-book)  |  61,858 | +349 (+0.6%)  | 《深入理解 AI Agent：设计原理与工程实践》（李博杰 著）开源主仓库：全书正文、编译版 PDF 与按章配套代码  |

### [Misc](https://llmrepos.com/categories/misc?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [keyline-icons](https://github.com/keyline-icons/keyline-icons)  |  464 | +37 (+8.7%) | 2,702 free MIT icons in stroke, two-tone, duotone and fill, rounded or sharp: 21,616 SVGs on one 24×24 grid. Built for shadcn/ui.  |
|  2 | [PublicFreeSuffix](https://github.com/PublicFreeSuffix/PublicFreeSuffix) |  481 | +34 (+7.6%) | Free Domain Name For Everyone  |
|  3 | [OB1](https://github.com/NateBJones-Projects/OB1)  |  4,827 | +12 (+0.2%) | Open Brain — The infrastructure layer for your thinking. One database, one AI gateway, one chat channel — any AI plugs in. No middleware, no SaaS. |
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
