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

*Last Updated: 28/12/2026*

<!-- BEGIN_TABLE -->
## Established leaders

The 20 most-starred active projects.

|  # | Repo  |  Stars | 7d growth  | Category  | About  |
|----------|----------|----------|----------|----------|----------|
|  1 | [rea](https://github.com/morluto/rea)  | 513,153 | +7,204 (+1.4%)  | AI Engineering | Reverse engineer anything, Reimagine everything. RE anything from app behavior down to native binaries. Discord: https://discord.gg/reatools  |
|  2 | [openclaw](https://github.com/openclaw/openclaw)  | 396,946 | +400 (+0.1%)  | Applications  | The AI that really does things. Any OS. Any Platform. The lobster way. 🦞  |
|  3 | [skills](https://github.com/mattpocock/skills)  | 358,840 | +4,770 (+1.3%)  | AI Engineering | Skills for Real Engineers. Straight from my .agents directory.  |
|  4 | [superpowers](https://github.com/obra/superpowers)  | 344,695 | +3,236 (+0.9%)  | AI Engineering | An agentic skills framework & software development methodology that works.  |
|  5 | [ECC](https://github.com/affaan-m/ECC)  | 330,606 | +4,732 (+1.5%)  | AI Engineering | The agent harness performance optimization system. Skills, instincts, memory, security, and research-first development for Claude Code, Codex, Opencode, Cursor and beyond.  |
|  6 | [deepseek-harness](https://github.com/deepseek-ai/deepseek-harness)  | 301,409 | +3,327 (+1.1%)  | AI Engineering | DeepSeek Harness: Everything is a Plugin.  |
|  7 | [hermes-agent](https://github.com/NousResearch/hermes-agent)  | 276,762 | +1,779 (+0.6%)  | AI Engineering | The agent that grows with you  |
|  8 | [opencode](https://github.com/anomalyco/opencode)  | 237,016 | +2,132 (+0.9%)  | Applications  | The open source coding agent.  |
|  9 | [firecrawl](https://github.com/firecrawl/firecrawl)  | 224,719 | +2,285 (+1.0%)  | AI Engineering | Firecrawl is the knowledge infrastructure to make your agents smarter. It connects your agents to the web, and to Alexandria, our library of everything else.  |
|  10 | [ponytail](https://github.com/DietrichGebert/ponytail)  | 220,733 | +3,361 (+1.5%)  | AI Engineering | Makes your AI agent think like the laziest senior dev in the room. The best code is the code you never wrote.  |
|  11 | [orca](https://github.com/stablyai/orca)  | 218,337 | +18,156 (+9.1%) | AI Engineering | Orca lets you run a fleet of bots with your own subscription (e.g. Claude Code, Grok, Agy, Codex). Available on desktop, mobile and remote runtime.  |
|  12 | [n8n](https://github.com/n8n-io/n8n)  | 215,793 | +980 (+0.5%)  | AI Engineering | Fair-code workflow automation platform with native AI capabilities. Combine visual building with custom code, self-host or cloud, 400+ integrations.  |
|  13 | [skills](https://github.com/anthropics/skills)  | 212,920 | +2,584 (+1.2%)  | AI Engineering | Public repository for Agent Skills  |
|  14 | [markitdown](https://github.com/microsoft/markitdown)  | 204,944 | +1,750 (+0.9%)  | AI Engineering | Python tool for converting files and office documents to Markdown.  |
|  15 | [ollama](https://github.com/ollama/ollama)  | 191,669 | +763 (+0.4%)  | Infrastructure | Get up and running with Inkling, Kimi, GLM, MiniMax, DeepSeek, gpt-oss, Qwen, Gemma and other models.  |
|  16 | [AutoGPT](https://github.com/Significant-Gravitas/AutoGPT)  | 188,789 | +135 (+0.1%)  | Applications  | AutoGPT gives you a team of AI experts for research, content, sales, and operations. Use the managed platform or self-host with your own infrastructure and model access.  |
|  17 | [prompts.chat](https://github.com/f/prompts.chat)  | 181,691 | +1,237 (+0.7%)  | AI Engineering | f.k.a. Awesome ChatGPT Prompts. Share, discover, and collect prompts from the community. Free and open source — self-host for your organization with complete privacy.  |
|  18 | [agency-agents](https://github.com/msitarzewski/agency-agents)  | 178,511 | +1,407 (+0.8%)  | AI Engineering | A complete AI agency at your fingertips - From frontend wizards to Reddit community ninjas, from whimsy injectors to reality checkers. Each agent is a specialized expert with personality, processes, and proven deliverables. |
|  19 | [ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | 174,129 | +7,950 (+4.8%)  | AI Engineering | An AI skill that provides design intelligence for building professional UI/UX across multiple platforms.  |
|  20 | [transformers](https://github.com/huggingface/transformers)  | 170,440 | +366 (+0.2%)  | Infrastructure | 🤗 Transformers: the model-definition framework for state-of-the-art machine learning models in text, vision, audio, and multimodal models, for both inference and training.  |

## Trending this week

The 20 largest seven-day star gains, excluding established leaders.

|  # | Repo  |  Stars | 7d growth  | Category  | About  |
|----------|----------|----------|----------|----------|----------|
|  1 | [dsh-Go](https://github.com/ccch1mneyyy/dsh-Go)  |  82,424 | +14,638 (+21.6%)  | Applications  | dsh-go — DeepSeek Harness Claude Code Codex Antigravity等Agent装进口袋：手机本机运行，也能遥控你的电脑。  |
|  2 | [NOCA](https://github.com/NVIDIA/NOCA)  |  13,782 | +10,005 (+264.9%) | AI Engineering | NVIDIA Open Computer Agent (NOCA): a computer-use agent and CLI for desktop, browser, and terminal workflows on isolated target machines.  |
|  3 | [freefall](https://github.com/walidboulanouar/freefall)  |  45,700 | +8,747 (+23.7%)  | Applications  | The #1 open-source alternative to OpenAI Skydive. Talk, it clicks. Voice + screen agent for macOS that works with any model.  |
|  4 | [reverse-api-engineer](https://github.com/kalil0321/reverse-api-engineer) |  14,210 | +7,696 (+118.1%)  | AI Engineering | Reverse engineer any website into a typed API client. Works with Claude Code, Codex, Cursor and OpenCode.  |
|  5 | [ARTEX](https://github.com/BaaRai/ARTEX)  |  55,485 | +7,479 (+15.6%)  | Applications  | ARTEX: AI autonomous penetration testing system. Self-hosted, model-agnostic, evidence-backed findings. Community continuation of Autumn-27/ARTEX, AGPL-3.0.  |
|  6 | [cinetic](https://github.com/Leonxlnx/cinetic)  |  14,750 | +7,290 (+97.7%)  | AI Engineering | Cinematic launch films and motion design from code, directed by your coding agent.  |
|  7 | [sculta](https://github.com/wrong-nebula/sculta)  |  40,755 | +6,278 (+18.2%)  | AI Engineering | A 1.2 MB pure-Rust 3D modeling engine for AI agents, an independent alternative to headless Blender: B-rep modeling, CLI, and MCP server  |
|  8 | [Horizon](https://github.com/Thysrael/Horizon)  |  21,764 | +5,664 (+35.2%)  | AI Engineering | 📡 Your personal AI news radar. Less noise, more signal. \| 用 AI 构建你专属的新闻雷达  |
|  9 | [Decepticon](https://github.com/BitterSecurity/Decepticon)  |  26,570 | +5,285 (+24.8%)  | Applications  | Autonomous Hacking Agent for Red Team  |
|  10 | [Agent-Reach](https://github.com/Panniantong/Agent-Reach)  | 127,598 | +5,038 (+4.1%)  | Applications  | Give your AI agent eyes to see the entire internet. Read & search Twitter, Reddit, YouTube, GitHub, Bilibili, XiaoHongShu — one CLI, zero API fees.  |
|  11 | [VoiceStudio](https://github.com/debpalash/VoiceStudio)  | 136,745 | +4,785 (+3.6%)  | Applications  | VoiceStudio is the open-source, fully-local ElevenLabs alternative — voice cloning, voice design, video dubbing, dictation, transcription & audiobook creation in 646 languages.  |
|  12 | [popost](https://github.com/PopostAI/popost)  |  12,233 | +4,779 (+64.1%)  | Applications  | Remake viral videos and image posts with AI agents. Turn links from 10+ platforms, including TikTok, Instagram, and YouTube, into editable projects. 200+ templates and support for 20+ agents including Codex and Claude Code. Free to run locally. |
|  13 | [omega](https://github.com/future-agi/omega)  |  6,881 | +4,358 (+172.7%)  | AI Engineering | Next-generation open-source framework for long-running, self-improving autonomous AI agents and agent teams (Apache-2.0)  |
|  14 | [awesome-design-md](https://github.com/VoltAgent/awesome-design-md)  | 147,454 | +4,013 (+2.8%)  | AI Engineering | A collection of DESIGN.md files analysis by popular brand design systems. Drop one into your project and let coding agents generate a matching UI.  |
|  15 | [future-agi](https://github.com/future-agi/future-agi)  |  7,108 | +3,407 (+92.1%)  | AI Engineering | Open-source, end-to-end platform for evaluating, observing, and improving LLM and AI agent applications. Tracing · Evals · Simulations · Datasets · Gateway · Guardrails. Self-hostable. Apache 2.0.  |
|  16 | [Vibe-Trading](https://github.com/HKUDS/Vibe-Trading)  |  44,412 | +3,270 (+7.9%)  | AI Engineering | "Vibe-Trading: Your Personal Trading Agent"  |
|  17 | [OpenUltron](https://github.com/codeWithNitish01/OpenUltron)  |  5,577 | +3,175 (+132.2%)  | Applications  | Your own voice AI assistant for Windows and Android, for $0. Talk to it, or let Pilot use your PC or phone for you. Asks before anything risky. Free AI keys or fully offline. Open source, built on Stanford's OpenJarvis.  |
|  18 | [OpenHack](https://github.com/openhackai/OpenHack)  |  6,332 | +3,054 (+93.2%)  | Applications  | The #1 Open Source Pentest Harness  |
|  19 | [anarlog](https://github.com/fastrepl/anarlog)  |  15,011 | +3,004 (+25.0%)  | Applications  | Open-source, local-first AI notepad for private meetings. Bot-free, local SQLite, BYOK & native Rust/GPUI alternative to Granola.  |
|  20 | [openui](https://github.com/thesysdev/openui)  |  27,604 | +2,923 (+11.8%)  | AI Engineering | The Open Standard for Generative UI  |

## Trending by category

Up to three more weekly movers from each category. Projects already shown above are omitted.

### [AI Engineering](https://llmrepos.com/categories/ai-engineering?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [impeccable](https://github.com/pbakaus/impeccable)  | 131,870 | +2,874 (+2.2%)  | The design vocabulary for your coding agent. Steer with polish and bolder, review with critique and audit, catch AI slop before it ships.  |
|  2 | [RuView](https://github.com/ruvnet/RuView)  | 110,642 | +2,749 (+2.5%)  | π RuView turns commodity WiFi signals into real-time spatial intelligence, vital sign monitoring, and presence detection — all without a single pixel of video.  |
|  3 | [explainer-video](https://github.com/doorlessai/explainer-video) |  7,235 | +2,642 (+57.5%) | Recreate the visual styles of 100+ viral YouTube 3D & animation channels (Vox, Kurzgesagt, Fern, 3Blue1Brown & more) in pure Three.js & Canvas code — $0 AI video cost. Skill for Claude Code, Codex, Antigravity & Cursor. |

### [Applications](https://llmrepos.com/categories/applications?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [opensky](https://github.com/saadkamal/opensky)  |  9,293 | +2,538 (+37.6%) | The best open-source alternative to OpenAI Skydive for macOS, Windows and Linux. Control your desktop by voice or text with ChatGPT or Gemini Live, or run offline with Ollama and Whisper.  |
|  2 | [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar)  |  33,972 | +2,533 (+8.1%)  | A toolbox of film styles made in code for Claude Code: 99 ready to use, and your own. Each style is a style prompt plus a demo film made entirely in code by Claude Opus 5.5, with no video model. By Lemomo. · 一套用代码做片的风格工具箱：99 种现成风格，也能做出你自己的  |
|  3 | [open-code-review](https://github.com/alibaba/open-code-review) |  62,184 | +2,462 (+4.1%)  | Secure, fast, efficient, battle-tested at Alibaba's scale. Hybrid architecture code review tool: deterministic pipelines + LLM Agent, precise line-level comments, built-in multi-language ruleset (NPE, thread-safety, XSS, SQL injection), OpenAI & Anthropic compatible. |

### [Infrastructure](https://llmrepos.com/categories/infrastructure?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [magnitude](https://github.com/magnitudedev/magnitude)  |  25,781 | +2,257 (+9.6%)  | Open source inference engine that spreads models across your GPU, RAM, and SSD so they run on everyday Macs and PCs. Works on Apple Silicon, NVIDIA, AMD, Intel, or just a CPU.  |
|  2 | [OmniRoute](https://github.com/cheaper-inference/OmniRoute) |  97,105 | +1,788 (+1.9%)  | ~11.8B free tokens a month. 541 providers, 78 with free access. 311 free models. One OpenAI-compatible endpoint. Smart routing, quota-aware fallback, caching, token compression, encrypted keys. Free and open source (MIT). Works with Claude Code, Codex, Cursor, Cline and Copilot. |
|  3 | [basalt](https://github.com/jesdga95/basalt)  |  10,586 | +1,636 (+18.3%) | Local inference engine optimized for NVIDIA Blackwell  |

### [Model Development](https://llmrepos.com/categories/model-development?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [BioSignal-Guided-LLM-Reinforcement-Learning](https://github.com/brainintelli/BioSignal-Guided-LLM-Reinforcement-Learning) |  1,839 | +819 (+80.3%) | Biosignal-guided reinforcement learning for LLM agents: offline organoid neural recordings as policy inputs in a Godot survival game, with paired evaluation.  |
|  2 | [unsloth](https://github.com/unslothai/unsloth)  |  85,497 | +665 (+0.8%)  | Run and train LLMs and diffusion models locally. Supports GGUF, MLX, Qwen4, DeepSeek-V4.1, Gemma 4, FLUX and more.  |
|  3 | [llm.asm](https://github.com/alesha-pro/llm.asm)  |  9,763 | +505 (+5.5%)  | Beyond Linux, CUDA, and the OS: bare-metal UEFI Ring-0 self-evolving AI OS running Qwen4-35B-A3B on a single RTX 3090 in pure x86-64 NASM & SM86 SASS (150 tok/s, 64K ctx in 22 GB VRAM, Tiny C + hot-reload). |

### [Models](https://llmrepos.com/categories/models?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [GPT-SoVITS](https://github.com/bilibili/GPT-SoVITS) |  65,544 | +532 (+0.8%)  | 1 min voice data can also be used to train a good TTS model! (few shot voice cloning)  |
|  2 | [sanoTTS](https://github.com/Ampixa/sanoTTS)  |  1,246 | +255 (+25.7%) | sanoTTS (सानो = 'small' in Nepali): 8k-110k parameter neural TTS that runs anywhere, in the browser, or in Python with low-latency streaming. |
|  3 | [CosyVoice](https://github.com/QwenAudio/CosyVoice)  |  25,024 | +203 (+0.8%)  | Multi-lingual large voice generation model, providing inference, training and deployment full-stack ability.  |

### [Lists](https://llmrepos.com/categories/lists?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [Skills](https://github.com/MengTo/Skills)  |  14,407 | +2,593 (+21.9%) | Agent skills for designers and builders using Codex, Claude, Cursor, and other AI coding agents. At DesignCode, I teach courses on using AI tools to build apps and games.  |
|  2 | [awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) |  18,747 | +1,823 (+10.8%) | Game dev agent skills for Claude Code, Codex, Cursor and more. 82 game development skills for Godot, Unity, Unreal, Bevy, Phaser, three.js, Roblox and 5 more engines, with a router that picks what your project needs. Game Loop turns a rough idea into a playable game and refines it through playtests. |
|  3 | [awesome-remote-mcp-servers](https://github.com/punkpeye/awesome-remote-mcp-servers)  |  6,924 | +625 (+9.9%)  | A collection of remote MCP servers.  |

### [Tutorials](https://llmrepos.com/categories/tutorials?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [ai-agent-book](https://github.com/bojieli/ai-agent-book)  |  62,393 | +535 (+0.9%)  | 《深入理解 AI Agent：设计原理与工程实践》（李博杰 著）开源主仓库：全书正文、编译版 PDF 与按章配套代码  |
|  2 | [prompt-and-agent-engineering](https://github.com/O2eg/prompt-and-agent-engineering) |  1,653 | +435 (+35.7%) | A practical guide to prompt engineering and agentic software development, from writing and evaluating prompts to guiding coding agents with specs, project instructions, and code review. |
|  3 | [how-agentic](https://github.com/datawhalechina/how-agentic)  |  2,535 | +400 (+18.7%) | 📚 《从零开始设计智能体》  |

### [Misc](https://llmrepos.com/categories/misc?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [runs-on.dev](https://github.com/zordhalo/runs-on.dev)  |  683 | +61 (+9.8%) | Grab your own cool 'runs-on.dev' subdomain to use for free forever.  |
|  2 | [gogs](https://github.com/gogs/gogs)  |  48,078 | +23 (+0.0%) | The painless way to host your own Git service  |
|  3 | [keyline-icons](https://github.com/keyline-icons/keyline-icons) |  480 | +16 (+3.4%) | 2,819 free MIT icons in stroke, two-tone, duotone and fill, rounded or sharp: 22,552 SVGs on one 24×24 grid. Built for shadcn/ui. |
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
