# Research Materials

This file expands the skill beyond the original video. It groups additional material from basic to advanced and extracts the operational lesson from each source.

Use this file when:

- you want stronger justification for a security recommendation
- you are building org-wide rules for vibe coding or coding agents
- you need additional sources to explain why review, scanning, isolation, and testing are mandatory

## Basic Layer: What Every Vibe Coder Needs to Internalize

### 1. OWASP Citizen Development Risks

Source:

- OWASP CD-SEC-07 Security Misconfiguration: [owasp.org/.../CD-SEC-07-Security-Misconfiguration](https://owasp.org/www-project-citizen-development-top10-security-risks/content/2022/en/CD-SEC-07-Security-Misconfiguration)

Why it matters:

- AI-assisted or low-code builders often leave anonymous access, exposed secrets, or weak defaults in place.
- This maps closely to the most common vibe-coded failure mode: the app works, but the defaults are too open.

What to operationalize:

- Always inspect public endpoints, public storage, guest-visible data, and insecure defaults before checking deeper bugs.

### 2. GitHub on AI Code Generation Security

Source:

- GitHub Blog, "How AI code generation works": [github.blog/.../how-ai-code-generation-works](https://github.blog/ai-and-ml/generative-ai/how-ai-code-generation-works/)

Why it matters:

- GitHub explicitly frames AI-generated code as something that still needs scanning, manual review, testing, and monitoring.

What to operationalize:

- Never describe AI-generated code as safe merely because it passes local smoke tests.
- Security tooling is not optional just because the code came from a strong model.

### 3. Semgrep on Using AI to Write Secure Code

Source:

- Semgrep Blog, "Using AI to write secure code with Semgrep": [semgrep.dev/blog/2023/using-ai-to-write-secure-code-with-semgrep](https://semgrep.dev/blog/2023/using-ai-to-write-secure-code-with-semgrep)

Why it matters:

- The key pattern is tight prompt constraints plus scanning and feedback loops.

What to operationalize:

- Secure prompting must be paired with machine-verifiable scanning.
- AI should not be the only reviewer of its own output.

## Intermediate Layer: Patterns for Teams and Real Products

### 4. Veracode 2025 GenAI Code Security Report

Sources:

- Report PDF: [veracode.com/.../2025_GenAI_Code_Security_Report_Final.pdf](https://www.veracode.com/wp-content/uploads/2025_GenAI_Code_Security_Report_Final.pdf)
- Summary article: [veracode.com/blog/genai-code-security-report](https://www.veracode.com/blog/genai-code-security-report/)
- Practice article: [veracode.com/blog/secure-ai-code-generation-in-practice](https://www.veracode.com/blog/secure-ai-code-generation-in-practice/)

Why it matters:

- Their 2025 research found AI-generated code still contains vulnerabilities at a high rate, even as general coding quality improved.
- Bigger or newer models did not automatically solve the security gap.

What to operationalize:

- Treat AI-generated code as a source of security debt unless guarded by review and tests.
- Focus especially on context-heavy flaws such as XSS, log injection, auth mistakes, and business-logic errors.

### 5. GitHub Code Scanning and Autofix

Sources:

- Code scanning autofix docs: [docs.github.com/.../about-autofix-for-codeql-code-scanning](https://docs.github.com/en/code-security/code-scanning/managing-code-scanning-alerts/about-autofix-for-codeql-code-scanning)
- CodeQL AI-powered autofixes changelog: [github.blog/.../codeql-2-16-4-ai-powered-autofixes](https://github.blog/changelog/2024-03-12-codeql-2-16-4-ai-powered-autofixes-for-java-support-for-c-12-go-1-22-new-queries/)
- GitHub on CodeQL variant analysis: [github.blog/.../codeql-team-uses-ai-to-power-vulnerability-detection-in-code](https://github.blog/security/vulnerability-research/codeql-team-uses-ai-to-power-vulnerability-detection-in-code/)

Why it matters:

- AI can help find and even fix some security issues, but the scanning substrate still matters.
- The security value comes from structured detection, not just model confidence.

What to operationalize:

- Use static analysis and security scanning as part of the AI workflow.
- Let AI propose fixes, but gate them through alert context and review.

### 6. OWASP Cheat Code Series

Source:

- [owasp.org/www-project-cheat-code-series](https://owasp.org/www-project-cheat-code-series/)

Why it matters:

- This project emphasizes verifiable secure and insecure examples with pass/fail attack payloads.
- That fits perfectly with repair work on vibe-coded systems.

What to operationalize:

- When fixing a vulnerability, compare against secure patterns that have already been attack-tested.
- Do not settle for "looks secure"; prefer "demonstrably resists known payloads."

## Advanced Layer: Agentic Systems and Prompt Injection

### 7. Anthropic on Sandboxing and Prompt Injection

Sources:

- Engineering blog, "Beyond permission prompts: making Claude Code more secure and autonomous": [anthropic.com/engineering/claude-code-sandboxing](https://www.anthropic.com/engineering/claude-code-sandboxing)
- Claude Code security docs: [docs.anthropic.com/en/docs/claude-code/security](https://docs.anthropic.com/en/docs/claude-code/security)

Why it matters:

- Once an AI can run code, browse, or modify files, prompt injection and data exfiltration become part of the threat model.
- Sandboxing, network isolation, and permission boundaries are not UX details; they are core security controls.

What to operationalize:

- Treat coding agents like semi-trusted workers.
- Limit filesystem access, network destinations, and secret exposure.
- Never assume repo content is safe input for the agent.

### 8. GitHub Agentic Security Principles

Sources:

- GitHub blog, "How GitHub's agentic security principles make our AI agents as secure as possible": [github.blog/.../how-githubs-agentic-security-principles-make-our-ai-agents-as-secure-as-possible](https://github.blog/ai-and-ml/github-copilot/how-githubs-agentic-security-principles-make-our-ai-agents-as-secure-as-possible/)
- GitHub blog, "Under the hood: Security architecture of GitHub Agentic Workflows": [github.blog/.../under-the-hood-security-architecture-of-github-agentic-workflows](https://github.blog/ai-and-ml/generative-ai/under-the-hood-security-architecture-of-github-agentic-workflows/)
- Responsible use docs for Copilot coding agent: [docs.github.com/.../copilot-coding-agent](https://docs.github.com/en/enterprise-cloud%40latest/copilot/responsible-use/copilot-coding-agent)

Why it matters:

- GitHub's published approach lines up with strong operator discipline: least privilege, revocable credentials, staged writes, no unnecessary secrets, and explicit authorization boundaries for gathered context.

What to operationalize:

- Do not let agents gather arbitrary context from untrusted users or untrusted comments.
- Stage and review writes before release.
- Revoke short-lived credentials after the task when possible.

### 9. OWASP GenAI Materials on Prompt Injection

Sources:

- Promptfoo from OWASP GenAI Project: [genai.owasp.org/solution/promptfoo](https://genai.owasp.org/solution/promptfoo/)
- OWASP HACTU8 project: [owasp.org/www-project-hactu8](https://owasp.org/www-project-hactu8/)
- OWASP Gen AI Incident round-up: [genai.owasp.org/2025/03/06/owasp-gen-ai-incident-exploit-round-up-jan-feb-2025](https://genai.owasp.org/2025/03/06/owasp-gen-ai-incident-exploit-round-up-jan-feb-2025/)

Why it matters:

- These materials focus on prompt injection, adversarial input, and agent misuse.
- They are especially relevant once vibe coding becomes agentic coding.

What to operationalize:

- Include prompt injection in your threat model for code generation workflows.
- Evaluate what happens if the agent reads malicious issue text, documentation, HTML, or copied logs.

## Academic Layer: Evidence Beyond Blog Posts

### 10. Early Warning on Copilot Security

Source:

- "Asleep at the Keyboard? Assessing the Security of GitHub Copilot's Code Contributions": [copilot-sp22.pdf](https://gangw.cs.illinois.edu/class/cs562/papers/copilot-sp22.pdf)

Why it matters:

- This is one of the early studies showing that AI suggestions can produce insecure code patterns at non-trivial rates.

What to operationalize:

- Never confuse fluency of generated code with correctness or safety.

### 11. User-Centered and Empirical Studies

Sources:

- "A User-centered Security Evaluation of Copilot": [arxiv.org/abs/2308.06587](https://arxiv.org/abs/2308.06587)
- "Security Weaknesses of Copilot-Generated Code in GitHub Projects": [arxiv.org/abs/2310.02059](https://arxiv.org/abs/2310.02059)
- "A Comprehensive Study of LLM Secure Code Generation": [arxiv.org/abs/2503.15554](https://arxiv.org/abs/2503.15554)
- "DeVAIC: A Tool for Security Assessment of AI-generated Code": [arxiv.org/abs/2404.07548](https://arxiv.org/abs/2404.07548)

Why it matters:

- These papers reinforce a repeated theme: secure generation is uneven, context-sensitive, and difficult to evaluate with a single tool or a single task.

What to operationalize:

- Use multiple evaluation angles: static analysis, abuse testing, manual review, and business-logic review.
- Do not overfit your confidence to one benchmark or one scanner.

## How to Use This Reading in Practice

Use the material in this order:

1. Read OWASP and GitHub basics to understand why AI code still needs standard security controls.
2. Read Veracode and Semgrep to justify workflow requirements like scanning and review.
3. Read the agentic and prompt-injection sources when the AI has tools, shell, repo writes, or autonomous workflows.
4. Use academic studies when you need evidence for policy, governance, or skeptical stakeholders.

## Recommended Skill Upgrades Based on This Research

If you extend this skill further, good next additions would be:

- a dedicated agentic threat-model template
- framework-specific checklists for Supabase, Next.js, Rails, and Flask
- scripts for replaying common race-condition and public-surface probes
- a secure CI template that fails when abuse tests or scanning are missing

