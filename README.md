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

*Last Updated: 07/12/2026*

<!-- BEGIN_TABLE -->
## Established leaders

The 20 most-starred active projects.

|  # | Repo  |  Stars | 7d growth  | Category  | About  |
|----------|----------|----------|----------|----------|----------|
|  1 | [rea](https://github.com/morluto/rea)  | 491,895 | +7,895 (+1.6%)  | AI Engineering | Reverse engineer anything, Reimagine everything. RE anything from app behavior down to native binaries. Discord: https://discord.gg/reatools  |
|  2 | [openclaw](https://github.com/openclaw/openclaw)  | 395,756 | +298 (+0.1%)  | Applications  | The AI that really does things. Any OS. Any Platform. The lobster way. 🦞  |
|  3 | [skills](https://github.com/mattpocock/skills)  | 341,579 | +5,596 (+1.7%)  | AI Engineering | Skills for Real Engineers. Straight from my .agents directory.  |
|  4 | [superpowers](https://github.com/obra/superpowers)  | 334,157 | +3,873 (+1.2%)  | AI Engineering | An agentic skills framework & software development methodology that works.  |
|  5 | [ECC](https://github.com/affaan-m/ECC)  | 317,912 | +4,623 (+1.5%)  | AI Engineering | The agent harness performance optimization system. Skills, instincts, memory, security, and research-first development for Claude Code, Codex, Opencode, Cursor and beyond.  |
|  6 | [deepseek-harness](https://github.com/deepseek-ai/deepseek-harness) | 291,762 | +2,712 (+0.9%)  | AI Engineering | DeepSeek Harness: Everything is a Plugin.  |
|  7 | [hermes-agent](https://github.com/NousResearch/hermes-agent)  | 268,875 | +1,722 (+0.6%)  | AI Engineering | The agent that grows with you  |
|  8 | [opencode](https://github.com/anomalyco/opencode)  | 231,512 | +1,385 (+0.6%)  | Applications  | The open source coding agent.  |
|  9 | [firecrawl](https://github.com/firecrawl/firecrawl)  | 217,761 | +4,405 (+2.1%)  | AI Engineering | Firecrawl is the knowledge infrastructure to make your agents smarter. It connects your agents to the web, and to Alexandria, our library of everything else.  |
|  10 | [n8n](https://github.com/n8n-io/n8n)  | 213,384 | +832 (+0.4%)  | AI Engineering | Fair-code workflow automation platform with native AI capabilities. Combine visual building with custom code, self-host or cloud, 400+ integrations.  |
|  11 | [ponytail](https://github.com/DietrichGebert/ponytail)  | 206,220 | +4,358 (+2.2%)  | AI Engineering | Makes your AI agent think like the laziest senior dev in the room. The best code is the code you never wrote.  |
|  12 | [skills](https://github.com/anthropics/skills)  | 205,314 | +2,761 (+1.4%)  | AI Engineering | Public repository for Agent Skills  |
|  13 | [markitdown](https://github.com/microsoft/markitdown)  | 200,175 | +1,102 (+0.6%)  | AI Engineering | Python tool for converting files and office documents to Markdown.  |
|  14 | [ollama](https://github.com/ollama/ollama)  | 189,433 | +856 (+0.5%)  | Infrastructure | Get up and running with Inkling, Kimi, GLM, MiniMax, DeepSeek, gpt-oss, Qwen, Gemma and other models.  |
|  15 | [AutoGPT](https://github.com/Significant-Gravitas/AutoGPT)  | 188,327 | +97 (+0.1%)  | Applications  | AutoGPT gives you a team of AI experts for research, content, sales, and operations. Use the managed platform or self-host with your own infrastructure and model access.  |
|  16 | [prompts.chat](https://github.com/f/prompts.chat)  | 179,396 | +467 (+0.3%)  | AI Engineering | f.k.a. Awesome ChatGPT Prompts. Share, discover, and collect prompts from the community. Free and open source — self-host for your organization with complete privacy.  |
|  17 | [agency-agents](https://github.com/msitarzewski/agency-agents)  | 173,451 | +1,389 (+0.8%)  | AI Engineering | A complete AI agency at your fingertips - From frontend wizards to Reddit community ninjas, from whimsy injectors to reality checkers. Each agent is a specialized expert with personality, processes, and proven deliverables. |
|  18 | [transformers](https://github.com/huggingface/transformers)  | 169,723 | +302 (+0.2%)  | Infrastructure | 🤗 Transformers: the model-definition framework for state-of-the-art machine learning models in text, vision, audio, and multimodal models, for both inference and training.  |
|  19 | [dify](https://github.com/langgenius/dify)  | 162,563 | +410 (+0.3%)  | AI Engineering | Build Agentic workflows, RAG pipelines, with rich AI model and tool support on one collaborative workspace. Deploy on cloud, VPC, or self-hosted, so teams move from prototype to production without rebuilding the stack.  |
|  20 | [orca](https://github.com/stablyai/orca)  | 161,784 | +15,315 (+10.5%) | AI Engineering | Orca lets you run a fleet of bots with your own subscription (e.g. Claude Code, Grok, Agy, Codex). Available on desktop, mobile and remote runtime.  |

## Trending this week

The 20 largest seven-day star gains, excluding established leaders.

|  # | Repo  |  Stars | 7d growth  | Category  | About  |
|----------|----------|----------|----------|----------|----------|
|  1 | [ARTEX](https://github.com/BaaRai/ARTEX)  |  33,712 | +7,504 (+28.6%)  | Applications  | ARTEX: AI autonomous penetration testing system. Self-hosted, model-agnostic, evidence-backed findings. Community continuation of Autumn-27/ARTEX, AGPL-3.0.  |
|  2 | [awesome-design-md](https://github.com/VoltAgent/awesome-design-md)  | 136,286 | +6,401 (+4.9%)  | AI Engineering | A collection of DESIGN.md files analysis by popular brand design systems. Drop one into your project and let coding agents generate a matching UI.  |
|  3 | [icm-architect](https://github.com/RinDig/icm-architect)  |  7,789 | +5,382 (+223.6%) | AI Engineering | Agent skill: design any process, idea, or problem into an ICM workspace (folder structure as agent architecture), or restructure an existing folder into one  |
|  4 | [agent_skills](https://github.com/janestreet/agent_skills)  |  17,418 | +5,033 (+40.6%)  | AI Engineering | Agent skills  |
|  5 | [dsh-Go](https://github.com/ccch1mneyyy/dsh-Go)  |  39,890 | +5,018 (+14.4%)  | Applications  | dsh-go — DeepSeek Harness 装进口袋：手机本机运行，也能遥控你的电脑。  |
|  6 | [dsh-our-free-model](https://github.com/Ebony-Vinyl/dsh-our-free-model)  |  95,487 | +4,402 (+4.8%)  | AI Engineering | 在 dsh 里装上这个插件即可，无需登录、注册或填 API Key，就能使用包括 DeepSeek V4.1 Flash、Kimi K3 在内的前沿模型——完全免费，不限量。 All you do is install this plugin in dsh: no login, no sign-up, no API key — the frontier models are just there, DeepSeek V4.1 Flash and Kimi K3 among them. Completely free, with no usage cap.  |
|  7 | [openui](https://github.com/thesysdev/openui)  |  19,894 | +4,289 (+27.5%)  | AI Engineering | The Open Standard for Generative UI  |
|  8 | [impeccable](https://github.com/pbakaus/impeccable)  | 123,228 | +4,027 (+3.4%)  | AI Engineering | The design vocabulary for your coding agent. Steer with polish and bolder, review with critique and audit, catch AI slop before it ships.  |
|  9 | [ui-ux-pro-max-skill](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) | 160,121 | +3,981 (+2.5%)  | AI Engineering | An AI skill that provides design intelligence for building professional UI/UX across multiple platforms.  |
|  10 | [last30days-skill](https://github.com/mvanhorn/last30days-skill)  |  81,653 | +3,808 (+4.9%)  | AI Engineering | The #1 agentic social search engine. AI agent skill that researches any topic across Reddit, X, YouTube, TikTok, HN, Polymarket & 15+ sources.  |
|  11 | [autoclip](https://github.com/zhouxiaoka/autoclip)  |  22,852 | +3,788 (+19.9%)  | Applications  | AutoClip｜The open-source OpusClip alternative — local-first AI clipping & MCP server, zero subscriptions. 一个链接，一键出片。开源 AI 视频剪辑桌面工具，将播客、访谈、课程等长视频自动剪成短视频，生成字幕、封面和发布文案，适配抖音、小红书、TikTok、Reels 与 YouTube Shorts。  |
|  12 | [lemo-opuscar](https://github.com/lemomo-ai/lemo-opuscar)  |  26,540 | +3,531 (+15.3%)  | Applications  | A toolbox of film styles made in code for Claude Code: 99 ready to use, and your own. Each style is a style prompt plus a demo film made entirely in code by Claude Opus 5.5, with no video model. By Lemomo. · 一套用代码做片的风格工具箱：99 种现成风格，也能做出你自己的  |
|  13 | [free-claude-code](https://github.com/Alishahryar1/free-claude-code)  |  77,883 | +3,338 (+4.5%)  | Applications  | Use Claude Code, Codex, Antigravity, VSCode, Pi, and OpenCode (and 6 other harnesses) for free (1.3B+ free tokens) from your terminal, app, IDE, or phone, and now from the browser with native browser sessions (multi-harness + multi-model) like OpenClaw (voice supported + ToS friendly) |
|  14 | [taste-skill](https://github.com/Leonxlnx/taste-skill)  | 126,554 | +3,208 (+2.6%)  | AI Engineering | Agent skills that give coding agents taste: art direction, reference images and a browser check instead of generic AI pages  |
|  15 | [archify](https://github.com/tt-a1i/archify)  | 104,796 | +3,183 (+3.1%)  | AI Engineering | Turn any idea, plan, or codebase into an interactive diagram or one-page answer: 10 diagram types, Architecture Diagnosis, Story video and PR walkthroughs. An Agent Skill for Claude Code, Codex, Cursor and more.  |
|  16 | [rust-anything](https://github.com/erkamyaman/rust-anything)  |  14,802 | +3,038 (+25.8%)  | AI Engineering | Rewrite your app in Rust, piece by piece, checked against the original at every step. Works with TypeScript, JavaScript, Python, Go, Ruby, Java, C, PHP, C#, Kotlin, PowerShell and Swift.  |
|  17 | [fframes](https://github.com/dmtrKovalenko/fframes)  |  6,184 | +3,006 (+94.6%)  | Infrastructure | programmatic video rendering framework that is actually fast  |
|  18 | [magpie](https://github.com/yetone/magpie)  |  46,457 | +2,963 (+6.8%)  | Applications  | Pool every plan you pay for — Claude, ChatGPT, Copilot, GLM Coding Plan, Kimi Code and more — and use them in any agent: Claude Code, Codex, Claude Desktop… When one runs out, the next takes over.  |
|  19 | [graphify](https://github.com/Graphify-Labs/graphify)  | 157,972 | +2,785 (+1.8%)  | AI Engineering | Turn any codebase, with its docs, SQL schemas, configs, and PDFs, into a queryable knowledge graph. A /graphify skill for Claude Code, Cursor, Codex, and Gemini CLI: local deterministic AST parsing, every edge explained, no vector store.  |
|  20 | [crossdesk](https://github.com/kunkundi/crossdesk)  |  12,239 | +2,681 (+28.0%)  | Applications  | A lightweight, cross-platform remote desktop software with support for Web Client access \| 一款支持 Web 客户端访问的轻量级跨平台远程桌面软件。  |

## Trending by category

Up to three more weekly movers from each category. Projects already shown above are omitted.

### [AI Engineering](https://llmrepos.com/categories/ai-engineering?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [freellmapi](https://github.com/tashfeenahmed/freellmapi)  |  63,099 | +2,663 (+4.4%)  | 10.1 billion tokens per month. 87 free LLM providers. 1,313 free model endpoints. All behind one /v1 endpoint, plus any custom OpenAI-compatible endpoint. Smart routing, automatic failover, encrypted keys. Personal experimentation only. |
|  2 | [humanizer](https://github.com/blader/humanizer)  |  77,849 | +2,635 (+3.5%)  | Agent skill that removes signs of AI-generated writing from text  |
|  3 | [unslop-anything](https://github.com/erkamyaman/unslop-anything) |  3,232 | +2,557 (+378.8%) | Your app looks AI-generated. Vincent Van Gogh noticed. An agent skill that finds and fixes AI-looking UI and UX in mobile apps, web apps, and websites.  |

### [Applications](https://llmrepos.com/categories/applications?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [f-ck_data_brokers](https://github.com/gary23w/f-ck_data_brokers) |  4,872 | +2,248 (+85.7%) | f*ck_data_brokers.py is a free, open-source Python script that sends opt-out and deletion requests to data brokers on your behalf.  |
|  2 | [learnharness](https://github.com/amosblomqvist/learnharness)  |  15,916 | +2,159 (+15.7%) | Agent harness for learning difficult things.  |
|  3 | [opengame](https://github.com/nexu-io/opengame)  |  5,947 | +2,044 (+52.4%) | The Super Game Agent — ship your first $100K game with AI. Unity & Unreal for 20+ coding agents (Claude Code, Codex, DeepSeek) with 100+ viral games to remix. Publish 3D & mini-games to TapTap, WeChat, Douyin, Telegram & itch.io, and playable ads to 9 networks (AppLovin, Meta, TikTok & more). |

### [Infrastructure](https://llmrepos.com/categories/infrastructure?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [xerj](https://github.com/xerj-org/xerj)  |  25,197 | +2,361 (+10.3%) | AI search engine and MCP server for bots and agents. One Rust binary indexes code, docs, logs, JSONL/CSV and PDFs for BM25 full-text, vector and hybrid search, code search without grep, agent memory and RAG. Elasticsearch-compatible API; Corpus Hub serves hundreds of reference memory corpora. |
|  2 | [folkbench](https://github.com/Folkbench/folkbench)  |  6,592 | +1,865 (+39.5%) | Folkbench（https://folkbench.com）AI API 中转站评测与排行榜：可用率、稳定性、延迟与成本对比，以及 Folkbench Switch（Claude Code / Codex / Gemini CLI）。  |
|  3 | [magnitude](https://github.com/magnitudedev/magnitude) |  10,918 | +1,636 (+17.6%) | Open source inference engine that spreads models across your GPU, RAM, and SSD so they run on everyday Macs and PCs. Works on Apple Silicon, NVIDIA, AMD, Intel, or just a CPU.  |

### [Model Development](https://llmrepos.com/categories/model-development?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [llm.asm](https://github.com/alesha-pro/llm.asm) |  6,484 | +2,601 (+67.0%) | Beyond Linux, CUDA, and the OS: bare-metal UEFI Ring-0 self-evolving AI OS running Qwen4-35B-A3B on a single RTX 3090 in pure x86-64 NASM & SM86 SASS (150 tok/s, 64K ctx in 22 GB VRAM, Tiny C + hot-reload). |
|  2 | [unsloth](https://github.com/unslothai/unsloth)  |  81,863 | +1,327 (+1.6%)  | Local UI to run and train LLMs and diffusion models. Supports GGUF, MLX, Qwen4, DeepSeek-V4.1, MiniMax-H3, Gemma 4, FLUX and more.  |
|  3 | [halo](https://github.com/whitecircle/halo)  |  2,440 | +1,093 (+81.1%) | Halo is an open-source framework built by White Circle for training large language and multimodal models  |

### [Models](https://llmrepos.com/categories/models?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [sherpa-onnx](https://github.com/k2-fsa/sherpa-onnx)  |  16,481 | +147 (+0.9%) | Speech-to-text, text-to-speech, speaker diarization, speech enhancement, source separation, and VAD using next-gen Kaldi with onnxruntime without Internet connection. Support embedded systems, Android, iOS, HarmonyOS, Raspberry Pi, RISC-V, RK NPU, Axera NPU, Ascend NPU, x86_64 servers, websocket server/client, support 12 programming languages |
|  2 | [GPT-SoVITS](https://github.com/bilibili/GPT-SoVITS)  |  64,446 | +121 (+0.2%) | 1 min voice data can also be used to train a good TTS model! (few shot voice cloning)  |
|  3 | [humanizer-local-model](https://github.com/sgaofen/humanizer-local-model) |  1,305 | +116 (+9.8%) | Rewrites AI drafts so they read like a person wrote them — runs locally, keeps the facts  |

### [Lists](https://llmrepos.com/categories/lists?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [awesome-gamedev-agent-skills](https://github.com/gamedev-skills/awesome-gamedev-agent-skills) |  13,730 | +1,327 (+10.7%) | Make games with your AI coding agent: 79 game-dev skills and a router for Godot, Unity, Unreal, Roblox, three.js, Phaser and 6 more engines. Checked on the real engines. |
|  2 | [Skills](https://github.com/MengTo/Skills)  |  9,516 | +791 (+9.1%)  | Agent skills for designers and builders using Codex, Claude, Cursor, and other AI coding agents  |
|  3 | [skills](https://github.com/jakubkrehel/skills)  |  13,716 | +623 (+4.8%)  | A collection of agent skills that help you build great interfaces.  |

### [Tutorials](https://llmrepos.com/categories/tutorials?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [ai-agent-book](https://github.com/bojieli/ai-agent-book)  |  60,961 | +593 (+1.0%)  | 《深入理解 AI Agent：设计原理与工程实践》（李博杰 著）开源主仓库：全书正文、编译版 PDF 与按章配套代码  |
|  2 | [An-Illustrated-Guide-To-AI-Agents](https://github.com/HandsOnLLM/An-Illustrated-Guide-To-AI-Agents) |  953 | +385 (+67.8%) | Official code repo for the O'Reilly Book - "An Illustrated Guide to AI Agents"  |
|  3 | [figures4papers](https://github.com/ChenLiu-1996/figures4papers)  |  12,908 | +214 (+1.7%)  | My Python scripts to make high-quality figures for publications in top AI conferences and journals. |

### [Misc](https://llmrepos.com/categories/misc?utm_source=github&utm_medium=readme&utm_campaign=readme_funnel)

|  # | Repo  |  Stars | 7d growth  | About  |
|----------|----------|----------|----------|----------|
|  1 | [PublicFreeSuffix](https://github.com/PublicFreeSuffix/PublicFreeSuffix) |  408 | +62 (+17.9%) | Free Domain Name For Everyone  |
|  2 | [runs-on.dev](https://github.com/zordhalo/runs-on.dev)  |  594 | +25 (+4.4%)  | Grab your own cool 'runs-on.dev' subdomain to use for free forever.  |
|  3 | [keyline-icons](https://github.com/keyline-icons/keyline-icons)  |  293 | +16 (+5.8%)  | 2,429 free MIT icons in stroke, two-tone, duotone and fill, rounded or sharp: 19,432 SVGs on one 24×24 grid. Built for shadcn/ui. |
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
