# Hey, I'm Lucas 👋

I'm a **Back-End Software Engineer** focused on building reliable, scalable systems and understanding the engineering principles behind them.

My primary technologies are **Python, Go, and Java**. I've worked across backend architecture, API development, distributed systems, databases, messaging, cloud infrastructure, and AI-powered applications.

My main interests include **system design, distributed systems, performance engineering, cloud infrastructure, and LLM-based systems**.

I also write about things I learn and build, particularly around AI agents and LLM-powered architectures, on my [personal website](https://ptfl.lcb936.com/).

<!-- CUSTOM_CONTENT_START -->
---
**☕ Daily Engineering Digest - 2026-11-30** · `Hacker News`

### Hacker News Digest: 2026-11-30

| Topic | Item | Context |
| :--- | :--- | :--- |
| **AI Infrastructure** | [Google Antigravity ACP Quota Issue](https://github.com/google-antigravity/antigravity-cli/issues/1890) | Developers report the `custom-agent` mode consumes 4x the standard token quota, impacting cost efficiency. |
| **Security** | [Shared 2FA for Families](https://shkspr.mobi/blog/2026/11/your-family-should-have-a-shared-two-factor-authentication-code/) | A proposal for household-level shared 2FA codes to simplify access management for non-technical members. |
| **Language Design** | [Formally Verifiable Languages](https://danilafe.com/blog/verifiable_language/) | An exploration of the trade-offs required to build a mainstream language with formal verification capabilities. |

**Technical Takeaway:**
The Antigravity issue highlights a critical aspect of AI agent engineering: **token overhead in custom execution contexts**. When building or deploying AI agents, standard LLM token limits do not account for the internal reasoning loops or tool-calling overhead of custom agents. Always profile your specific agent architecture against provider quotas to avoid unexpected cost spikes, as "per token" billing may not reflect the true computational cost of complex agent workflows.
<!-- CUSTOM_CONTENT_END -->
