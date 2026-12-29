# Visual Craft v3.0 内联矢量图标库（SVG Icon Sheet）

> **统一视觉规格**：所有图标严格遵守 `viewBox="0 0 24 24"`、`width="20"`、`height="20"`、`fill="none"`、`stroke="currentColor"`、`stroke-width="1.7"`、`stroke-linecap="round"`、`stroke-linejoin="round"`。
> 严禁在技术图表中使用彩色系统 Emoji（如 🚀🔥⚡📦）或粗细不一的混杂图标；统一通过外层容器 `color: var(--primary)` / `color: var(--text-secondary)` / `color: var(--accent)` 继承克制色阶，在灰度打印与深色主题下同样清晰锐利。

## 快速复用样式

```css
.icon-box {
  width: 32px; height: 32px; border-radius: 8px;
  display: inline-flex; align-items: center; justify-content: center;
  background: var(--surface-muted); color: var(--text-secondary);
  flex-shrink: 0;
}
.icon-box.primary { background: var(--primary-soft); color: var(--primary); }
.icon-box.accent  { background: var(--accent-soft);  color: var(--accent);  }
```

---

## 1. Software / Cloud / API（软件 · 云原生 · 接口）

| 名称 | 适用场景 | 可直接粘贴的 Inline SVG |
| :--- | :--- | :--- |
| `cloud` | 云端平台 / SaaS | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M17.5 19H7a4.5 4.5 0 0 1-.5-8.97A6 6 0 0 1 18.2 8.5a4 4 0 0 1-.7 10.5Z"/></svg>` |
| `server` | 服务器集群 / 主机节点 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4" width="18" height="7" rx="2"/><rect x="3" y="13" width="18" height="7" rx="2"/><circle cx="7" cy="7.5" r="0.8" fill="currentColor"/><circle cx="7" cy="16.5" r="0.8" fill="currentColor"/><path d="M11 7.5h6M11 16.5h6"/></svg>` |
| `database` | 关系/时序数据库 / 存储 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5.5" rx="7.5" ry="2.8"/><path d="M4.5 5.5v13c0 1.55 3.36 2.8 7.5 2.8s7.5-1.25 7.5-2.8v-13"/><path d="M4.5 12c0 1.55 3.36 2.8 7.5 2.8s7.5-1.25 7.5-2.8"/></svg>` |
| `api-gateway` | API 网关 / 协议路由 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="9" y="5" width="6" height="14" rx="1.5"/><path d="M3 8h6M3 16h6M15 12h6"/><path d="M18.5 9.5 21 12l-2.5 2.5"/></svg>` |
| `container` | 容器 / 微服务模块 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3 4 7.5v9L12 21l8-4.5v-9L12 3Z"/><path d="M4 7.5 12 12l8-4.5M12 12v9"/></svg>` |
| `cache-bolt` | 高速缓存 / 实时消息总线 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M13 2 4.5 13.5H12L11 22l8.5-11.5H12L13 2Z"/></svg>` |
| `globe-net` | 公网接入 / CDN / 跨域通信 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a13.5 13.5 0 0 1 0 18M12 3a13.5 13.5 0 0 0 0 18"/></svg>` |

---

## 2. AI / Data / Model（人工智能 · 数据流 · 算法模型）

| 名称 | 适用场景 | 可直接粘贴的 Inline SVG |
| :--- | :--- | :--- |
| `neural-net` | 神经网络 / 深度模型 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="5" cy="7" r="2"/><circle cx="5" cy="17" r="2"/><circle cx="12" cy="12" r="2.2"/><circle cx="19" cy="7" r="2"/><circle cx="19" cy="17" r="2"/><path d="M6.8 8.2 10.1 10.7M6.8 15.8 10.1 13.3M13.9 10.7 17.2 8.2M13.9 13.3 17.2 15.8"/></svg>` |
| `cpu-ai` | AI 算力芯片 / NPU / 推理加速器 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="6" y="6" width="12" height="12" rx="2"/><rect x="9.5" y="9.5" width="5" height="5" rx="0.8"/><path d="M9 3v3M15 3v3M9 18v3M15 18v3M3 9h3M3 15h3M18 9h3M18 15h3"/></svg>` |
| `data-stream` | 时序信号 / 流式计算 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12h3.5l2.2-6 3.6 12 2.4-6H21"/></svg>` |
| `vector-cube` | 特征向量 / 嵌入索引 / 张量 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="6.5" height="6.5" rx="1.2"/><rect x="13.5" y="4" width="6.5" height="6.5" rx="1.2"/><rect x="4" y="13.5" width="6.5" height="6.5" rx="1.2"/><rect x="13.5" y="13.5" width="6.5" height="6.5" rx="1.2"/></svg>` |
| `chart-trend` | 预测曲线 / 指标评估 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M3.5 19.5h17M4.5 16l4.5-4.5 3.5 3 6.5-7"/><path d="M15.5 7.5H19V11"/></svg>` |
| `filter-pipeline` | 数据清洗 / ETL / 特征筛选 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M3.5 5h17l-6.5 7.5V19l-4-2v-4.5L3.5 5Z"/></svg>` |
| `sparkles-agent` | 智能体 / 决策推理核心 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3 13.8 8.2 19 10l-5.2 1.8L12 17l-1.8-5.2L5 10l5.2-1.8L12 3Z"/><path d="M18.5 15.5 19.3 17.7 21.5 18.5 19.3 19.3 18.5 21.5 17.7 19.3 15.5 18.5 17.7 17.7 18.5 15.5Z"/></svg>` |

---

## 3. IoT / Hardware / Sensors（物联网 · 嵌入式硬件 · 传感）

| 名称 | 适用场景 | 可直接粘贴的 Inline SVG |
| :--- | :--- | :--- |
| `microcontroller` | 单片机 / STM32 / ESP32 板卡 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="6" width="16" height="12" rx="2"/><path d="M8 10h4v4H8zM15 10h2M15 14h2M7 6V3.5M12 6V3.5M17 6V3.5M7 20.5V18M12 20.5V18M17 20.5V18"/></svg>` |
| `antenna-rf` | LoRa / NB-IoT / 5G 无线通信 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="11" r="1.8"/><path d="M12 12.8V20M9 20h6"/><path d="M8.5 14.5a5 5 0 0 1 0-7M15.5 7.5a5 5 0 0 1 0 7M5.7 17.3a9 9 0 0 1 0-12.6M18.3 4.7a9 9 0 0 1 0 12.6"/></svg>` |
| `sensor-wave` | 传感节点 / 探测探头 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="2.5"/><path d="M7.5 16.5a6.4 6.4 0 0 1 0-9M16.5 7.5a6.4 6.4 0 0 1 0 9M4.5 19.5a10.6 10.6 0 0 1 0-15M19.5 4.5a10.6 10.6 0 0 1 0 15"/></svg>` |
| `edge-gateway` | 边缘计算网关 / 协议汇聚盒 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="11" width="18" height="8" rx="2"/><path d="M7 11V6.5M17 11V6.5M7 15h3M14 15h3"/><circle cx="7" cy="5.5" r="1" fill="currentColor"/><circle cx="17" cy="5.5" r="1" fill="currentColor"/></svg>` |
| `battery-power` | 电源管理 / 低功耗休眠 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="7" width="16" height="10" rx="2"/><path d="M21 10v4M7 10v4M11 10v4"/></svg>` |
| `bus-serial` | CAN-FD / RS485 / 工业现场总线 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12h18"/><circle cx="7" cy="6" r="2"/><circle cx="17" cy="6" r="2"/><circle cx="12" cy="18" r="2"/><path d="M7 8v4M17 8v4M12 12v4"/></svg>` |
| `camera-vision` | 工业视觉 / 图像采集终端 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M4 8.5A2 2 0 0 1 6 6.5h2l1.4-2h5.2l1.4 2h2a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H6a2 2 0 0 1-2-2v-9Z"/><circle cx="12" cy="13" r="3.2"/></svg>` |

---

## 4. Cold-Chain / Industrial / Medical（冷链 · 工业控制 · 生物医疗）

| 名称 | 适用场景 | 可直接粘贴的 Inline SVG |
| :--- | :--- | :--- |
| `thermometer` | 温度传感 / 2–8°C 恒温监测 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M14 14.3V5.5a2.5 2.5 0 0 0-5 0v8.8a4 4 0 1 0 5 0Z"/><path d="M11.5 11v5.5"/><circle cx="11.5" cy="17.5" r="1.3" fill="currentColor"/><path d="M16.5 7h2.5M16.5 10.5h2"/></svg>` |
| `snowflake-cold` | 冷链制冷 / 蓄冷相变材料 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v18M3 12h18M5.6 5.6l12.8 12.8M18.4 5.6 5.6 18.4"/><path d="M9.5 4.8 12 7l2.5-2.2M9.5 19.2 12 17l2.5 2.2"/></svg>` |
| `truck-logistics` | 冷链冷藏车 / 在途运输 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="2.5" y="6" width="12.5" height="10" rx="1.5"/><path d="M15 9.5h4.2l2.3 3V16H15"/><circle cx="6.8" cy="17.5" r="1.8"/><circle cx="17.8" cy="17.5" r="1.8"/></svg>` |
| `factory-plc` | 智能制造 / 工业产线 / PLC | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M3 20V9l6 3.5V9l6 3.5V5h6v15H3Z"/><path d="M7 16h2M11.5 16h2M16 16h2"/></svg>` |
| `warehouse-rack` | 智能冷库 / 立体仓储 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M3 9.5 12 4l9 5.5V20H3V9.5Z"/><path d="M7 20v-7h10v7M7 16.5h10"/></svg>` |
| `medical-pulse` | 临床监护 / 生命体征采集 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4.5" width="18" height="15" rx="2.2"/><path d="M6 12h3l1.8-3.8 2.4 7.6 1.8-3.8H18"/></svg>` |
| `vial-pharma` | 生物制剂 / 疫苗 / 药品追溯 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M9 3h6M10 3v3l-2 2.5V19a2 2 0 0 0 2 2h4a2 2 0 0 0 2-2V8.5L14 6V3"/><path d="M8 13.5h8"/></svg>` |

---

## 5. Security / Monitoring / Alerts（安全 · 观测 · 告警闭环）

| 名称 | 适用场景 | 可直接粘贴的 Inline SVG |
| :--- | :--- | :--- |
| `shield-lock` | 零信任防护 / 纵深安全 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3 5 6v5.5c0 4.6 3 8.4 7 9.5 4-1.1 7-4.9 7-9.5V6l-7-3Z"/><path d="M9.5 12l1.8 1.8 3.5-3.8"/></svg>` |
| `key-encrypt` | 国密/TLS 加密 / 密钥认证 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="8" cy="12" r="3.8"/><path d="M11.8 12H21M17.5 12v3M20 12v2.2"/></svg>` |
| `bell-alert` | 阈值越界告警 / 故障通知 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M6.5 16.5h11l-1.4-2.2V10a4.1 4.1 0 0 0-8.2 0v4.3l-1.4 2.2Z"/><path d="M10 19a2.2 2.2 0 0 0 4 0"/></svg>` |
| `eye-audit` | 全链路可观测 / 行为审计 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M2.5 12s3.5-6 9.5-6 9.5 6 9.5 6-3.5 6-9.5 6-9.5-6-9.5-6Z"/><circle cx="12" cy="12" r="2.6"/></svg>` |
| `heartbeat-monitor` | 服务探针 / 存活心跳监控 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M6.5 12h2.3l1.6-3.2 2.6 6.4 1.6-3.2h2.9"/></svg>` |
| `firewall-wall` | 边界防火墙 / 隔离网闸 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 9.7h18M3 14.3h18M9 5v4.7M15 9.7v4.6M9 14.3V19"/></svg>` |
| `check-verify` | 合规验收 / 校验闭环 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M8.5 12.2 11 14.7l4.8-5.2"/></svg>` |

---

## 6. Workflow / Documents / Users（流程编排 · 文档 · 角色）

| 名称 | 适用场景 | 可直接粘贴的 Inline SVG |
| :--- | :--- | :--- |
| `user-operator` | 终端用户 / 现场操作员 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="3.5"/><path d="M5 19.5a7 7 0 0 1 14 0"/></svg>` |
| `users-team` | 多角色协同 / 监管方 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="9" cy="8.5" r="3"/><path d="M3.5 19a5.5 5.5 0 0 1 11 0"/><circle cx="16.5" cy="9.5" r="2.3"/><path d="M16.5 14a4.5 4.5 0 0 1 4 5"/></svg>` |
| `doc-report` | 合规报告 / 电子台账 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><path d="M6 3.5h8.5L19 8v12.5H6v-17Z"/><path d="M14.5 3.5V8H19M9 12h6M9 15.8h4.5"/></svg>` |
| `clipboard-task` | 工单调度 / 审批流 / SOP | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="5" y="5" width="14" height="16" rx="2"/><path d="M9 3.5h6v3H9zM8.5 11.5h7M8.5 15.5h5"/></svg>` |
| `git-branch` | 状态跃迁 / 流程分支 / 版本 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="7" cy="6" r="2"/><circle cx="7" cy="18" r="2"/><circle cx="17" cy="9" r="2"/><path d="M7 8v8M17 11a5 5 0 0 1-5 5H9"/></svg>` |
| `clock-schedule` | 定时采集 / SLA 时效约束 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="9"/><path d="M12 7.5v4.8l3.2 1.9"/></svg>` |
| `terminal-cli` | 运维控制台 / 调试终端 | `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="4.5" width="18" height="15" rx="2"/><path d="M7.5 9.5 10.5 12l-3 2.5M12.5 14.5h4"/></svg>` |
