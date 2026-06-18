# 🔍 代码审查助手 — Coze Plugin

## 功能
- AI驱动的代码审查（支持Python/JS/TS/Java/Go/Rust等15+语言）
- 代码质量评分（0-100）
- 安全漏洞扫描（SQL注入、XSS、CSRF等）
- 代码优化建议（性能、可读性、内存）

## 使用方式
在Coze Bot中粘贴代码，调用插件进行自动审查。

## 支持的请求
- POST /v1/review/analyze — 代码审查
- POST /v1/review/security — 安全扫描
- POST /v1/review/batch-review — 批量审查

## 版本
v1.0.0 | AgentSmith Lab
